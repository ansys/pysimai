# Copyright (C) 2023 - 2026 Synopsys, Inc. and ANSYS, Inc. All rights reserved.
# SPDX-License-Identifier: MIT
#
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import json
import logging
import socket
import threading
import weakref
from threading import Event, Lock, Thread
from typing import Optional

import httpx
from httpx_sse import ServerSentEvent, connect_sse

from ansys.simai.core.api.mixin import ApiClientMixin, _close_session
from ansys.simai.core.errors import ApiClientError, ConnectionError
from ansys.simai.core.utils.configuration import ClientConfig

logger = logging.getLogger(__name__)

SSE_ENDPOINT = "sessions/events"


class _SSEWorker:
    """Runs the SSE listener loop without holding a strong reference to the client.

    Because live Python threads pin their target object, keeping the loop on this
    standalone worker allows an abandoned :class:`SimAIClient` / :class:`ApiClient`
    to be garbage-collected and its SSE stream closed automatically via
    :func:`weakref.finalize`.
    """

    def __init__(
        self,
        session: httpx.Client,
        sse_url: str,
        api_ref: "weakref.ref[SSEMixin]",
        stop_after_first_event: bool = False,
    ) -> None:
        self._session = session
        self._sse_url = sse_url
        self._api_ref = api_ref
        self._stop_after_first_event = stop_after_first_event
        self._stop_event = Event()
        self._started_event = Event()
        self._lock = Lock()
        self._active_response: Optional[httpx.Response] = None
        self._error: Optional[tuple[type[Exception], str]] = None
        self.thread = Thread(target=self._run, daemon=True, name="SSEListener")

    def start(self) -> None:
        self.thread.start()

    def wait_started(self, timeout: float = 2.0) -> bool:
        return self._started_event.wait(timeout=timeout)

    def check_for_error(self) -> None:
        if self._error is not None:
            error_type, message = self._error
            raise error_type(message)

    def stop(self, timeout: float = 2.0) -> None:
        """Interrupt a streaming read and wait for the listener to exit."""
        self._stop_event.set()
        self._started_event.set()
        with self._lock:
            response = self._active_response
        if response is not None and not response.is_closed:
            # Closing a socket from another thread need not wake a blocked recv().
            # Shut down the SSE connection first; the listener owns response cleanup.
            stream = response.extensions.get("network_stream")
            sock = stream.get_extra_info("socket") if stream is not None else None
            try:
                if sock is not None:
                    sock.shutdown(socket.SHUT_RDWR)
                else:
                    response.close()  # Transports without a network socket.
            except OSError:
                pass  # The connection was already closed.
        if self.thread.is_alive() and threading.current_thread() is not self.thread:
            self.thread.join(timeout=timeout)
            if self.thread.is_alive():
                # E.g. auth or connection setup is blocked before we have a response.
                raise TimeoutError("The SSE listener did not stop in time.")

    def _dispatch(self, sse: ServerSentEvent) -> bool:
        """Forward an SSE event to the client if it is still alive.

        Scoped in a helper so the strong reference to ``api`` is dropped before
        blocking on the next SSE read.
        """
        api = self._api_ref()
        if api is None:
            self._stop_event.set()
            return False
        api._handle_sse_event(sse)
        return True

    def _run(self) -> None:
        try:
            last_event_id = ""
            reconnection_delay = 0.0

            while not self._stop_event.is_set():
                try:
                    if reconnection_delay and self._stop_event.wait(reconnection_delay):
                        return
                    headers = {"Accept": "text/event-stream"}
                    if last_event_id:
                        headers["Last-Event-ID"] = last_event_id

                    with connect_sse(
                        self._session, "GET", self._sse_url, headers=headers, timeout=15
                    ) as event_source:
                        with self._lock:
                            if self._stop_event.is_set():
                                return
                            self._active_response = event_source.response
                        try:
                            _raise_for_status(event_source.response)
                            event_source._check_content_type()
                            self._started_event.set()

                            for sse in event_source.iter_sse():
                                if self._stop_event.is_set():
                                    return
                                last_event_id = sse.id
                                reconnection_delay = (sse.retry or 1000) / 1000
                                if not self._dispatch(sse):
                                    return
                                if self._stop_after_first_event:
                                    return
                        finally:
                            with self._lock:
                                self._active_response = None
                except httpx.ReadError as e:
                    if self._stop_event.is_set():
                        return
                    logger.info(f"SSE disconnection: {e}")
                except httpx.RemoteProtocolError as e:
                    if self._stop_event.is_set():
                        return
                    logger.info(f"SSE connection lost (incomplete response): {e}")
                except httpx.HTTPError as e:
                    if self._stop_event.is_set():
                        return
                    if isinstance(e, httpx.HTTPStatusError) and e.response.status_code == 403:
                        raise ConnectionError(e.response.text) from e
                    raise ConnectionError("Impossible to connect to event's endpoint.") from e
                except Exception as e:
                    if self._stop_event.is_set():
                        return
                    raise ApiClientError("Unhandled exception in SSE thread") from e
                if self._stop_after_first_event:
                    return
        except Exception as exc:
            if not self._stop_event.is_set():
                # Keep diagnostics, but never pin client frames via a stored traceback.
                logger.debug("SSE listener failed.", exc_info=True)
                self._error = (type(exc), str(exc))
        finally:
            self._started_event.set()


def _close_sse_and_session(worker: _SSEWorker, session: httpx.Client) -> None:
    """Stop the SSE worker before closing the shared HTTP session."""
    try:
        worker.stop()
    finally:
        _close_session(session)


class SSEMixin(ApiClientMixin):
    """Provides the client for the server-sent-events ("/sessions/events")."""

    def __init__(self, config: ClientConfig, simai_client=None):
        super().__init__(config=config)

        if simai_client is not None:
            self._simai_client_ref = weakref.ref(simai_client)
        else:
            self._simai_client_ref = None
            logger.warning("SSEMixin has no SimAI client.")

        # Disable sse thread in unit tests
        if config.no_sse_connection:
            logger.debug("Disabling SSE connection.")
            self._sse_worker: Optional[_SSEWorker] = None
            return

        stop_after_first_event = getattr(config, "_stop_sse_threads", False)
        logger.debug("Starting SSE listener thread.")
        self._sse_worker = _SSEWorker(
            session=self._session,
            sse_url=self._get_sse_url(),
            api_ref=weakref.ref(self),
            stop_after_first_event=stop_after_first_event,
        )
        # Replace the base session finalizer so SSE always stops before closing the session.
        self._finalizer.detach()
        self._finalizer = weakref.finalize(
            self, _close_sse_and_session, self._sse_worker, self._session
        )
        self._finalizer.atexit = False

        self._sse_worker.start()
        logger.debug("Started listener thread.")
        self._sse_worker.wait_started(timeout=2)
        try:
            self.check_for_sse_error()
        except BaseException:
            self.close()
            raise

    @property
    def simai_client(self):
        return self._simai_client_ref() if self._simai_client_ref is not None else None

    @property
    def _sse_listener(self) -> Optional[Thread]:
        return self._sse_worker.thread if self._sse_worker is not None else None

    def check_for_sse_error(self) -> None:
        """Check if the SSE thread has raised an exception.
        Raises the exception if one occurred.
        """
        if self._sse_worker is None:
            return
        self._sse_worker.check_for_error()

    def _handle_sse_event(self, event: ServerSentEvent):
        try:
            if not event.data:
                # often a message has an empty data: ignore it
                return
            data = json.loads(event.data)
            logger.debug(f"received {data}")

            if "type" not in data:
                raise ValueError("No type is given for SSE event.")
            msg_type = data["type"]
            if msg_type == "session":
                self._handle_session_event(data)
            elif msg_type in ["job", "resource"]:
                self._handle_data_model_event(data)
        except Exception as e:
            msg = f"Error handling SSE event: {e}."
            logger.exception(msg)

    def _handle_data_model_event(self, data):
        simai_client = self.simai_client
        if simai_client is None:
            logger.debug("Ignoring SSE event because SimAIClient is no longer available.")
            return
        target = data["target"]
        if target["type"] == "geometry":
            simai_client.geometries._handle_sse_event(data)
        elif target["type"] == "prediction":
            simai_client.predictions._handle_sse_event(data)
        elif target["type"] == "post_processing":
            simai_client.post_processings._handle_sse_event(data)
        elif target["type"] == "training_data":
            simai_client.training_data._handle_sse_event(data)
        elif target["type"] == "training_data_part":
            simai_client.training_data_parts._handle_sse_event(data)
        elif target["type"] == "optimization":
            simai_client.legacy_optimizations._handle_sse_event(data)
        elif target["type"] == "server_side_optimization":
            simai_client.optimizations._handle_sse_event(data)
        elif target["type"] == "optimization_trial_run":
            simai_client._optimization_trial_run_directory._handle_sse_event(data)
        elif target["type"] == "model":
            simai_client._model_directory._handle_sse_event(data)
        elif target["type"] == "project":
            if "action" in target:
                if target["action"] in ["check", "compute"]:
                    simai_client._process_gc_formula_directory._handle_sse_event(data)
                else:
                    logger.debug(
                        f"Unknown action {target['action']} of type {target['type']} received for job or resource event. Ignoring."
                    )
        elif target["type"] == "geomai_model":
            simai_client.geomai.models._handle_sse_event(data)
        elif target["type"] == "geomai_prediction":
            simai_client.geomai.predictions._handle_sse_event(data)
        elif target["type"] == "geomai_training_data":
            simai_client.geomai.training_data._handle_sse_event(data)
        elif target["type"] == "geomai_geometry":
            simai_client.geomai.geometries._handle_sse_event(data)
        elif target["type"] == "geomai_projection":
            simai_client.geomai.projections._handle_sse_event(data)

        else:
            logger.debug(
                f"Unknown type {target['type']} received for job or resource event. Ignoring."
            )

    def _handle_session_event(self, data):
        # for now we don't handle session status
        service = data.get("service", "unknown")
        status = data.get("status", "unknown")
        logger.info(f"A session for {service} is now {status}")

    def _get_sse_url(self):
        return self.build_full_url_for_endpoint(SSE_ENDPOINT)


def _raise_for_status(resp: httpx.Response):
    """Wrapper for Response.raise_for_status().

    Reads the stream on error so err.response.text is loaded.
    """
    try:
        resp.raise_for_status()
    except httpx.HTTPStatusError:
        resp.read()
        raise
