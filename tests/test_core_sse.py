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

import gc
import http.server
import json
import threading
import time
import weakref
from threading import Event
from typing import NamedTuple
from unittest.mock import Mock

import httpx
import pytest
from pytest_httpx import IteratorStream

from ansys.simai.core import SimAIClient
from ansys.simai.core.api.client import ApiClient
from ansys.simai.core.data.post_processings import GlobalCoefficients, VolumeVTU
from ansys.simai.core.errors import ConnectionError, InvalidConfigurationError, ProcessingError
from ansys.simai.core.utils.auth import TOKEN_REFRESH_BUFFER, _AuthTokensRetriever
from ansys.simai.core.utils.configuration import ClientConfig


@pytest.mark.parametrize("sse_disabled", [True, False])
def test_api_client_connects_to_sse_if_flag(httpx_mock, sse_disabled):
    """WHEN ApiClient is created
    THEN it connects to the SSE URL if and only if no_sse_connection is not False
    """
    did_connect_to_sse_url = Event()
    should_connect = not sse_disabled

    if should_connect:

        def sse_connection(request):
            did_connect_to_sse_url.set()
            return httpx.Response(200, headers={"Content-Type": "text/event-stream"}, text="{}")

        httpx_mock.add_callback(
            sse_connection,
            method="GET",
            url="https://test.test/sessions/events",
            match_headers={"Accept": "text/event-stream"},
        )
    api = ApiClient(
        ClientConfig(
            organization="toto",
            url="https://test.test",
            _disable_authentication=True,
            # We need this flag as unit tests will otherwise be stuck
            # waiting for a second event (if we set the flag after start).
            # Also __del__ cannot be trusted to be called.
            _stop_sse_threads=True,
            no_sse_connection=sse_disabled,
        )
    )
    # wait 1 sec max if a connection has been made
    did_connect = did_connect_to_sse_url.wait(1)
    assert did_connect == should_connect
    api.check_for_sse_error()


def test_api_client_sse_endpoint_unreachable(httpx_mock):
    """WHEN ApiClient is created, if SSE endpoint is not reachable
    THEN a ConnectionError is raised
    """
    httpx_mock.add_response(
        method="GET",
        url="https://test.test/sessions/events",
        text="Not found",
        status_code=404,
    )
    with pytest.raises(ConnectionError):
        ApiClient(
            ClientConfig(
                organization="toto",
                url="https://test.test",
                _disable_authentication=True,
            )
        )


def test_api_client_sse_endpoint_wrong_organization(httpx_mock):
    """WHEN ApiClient is created, if SSE endpoint returns 403
    THEN a ConnectionError is raised with correct error message
    """
    httpx_mock.add_response(
        method="GET",
        url="https://test.test/sessions/events",
        text="User does not belong to the organization not_extrality or the organization does not exist.",
        status_code=403,
    )
    with pytest.raises(
        ConnectionError,
        match="User does not belong to the organization not_extrality or the organization does not exist.",
    ):
        ApiClient(
            ClientConfig(
                organization="not_extrality",
                url="https://test.test",
                _disable_authentication=True,
            )
        )


def test_wait_non_blocking_for_non_loading_items(simai_client, httpx_mock):
    """WHEN Creating Mesh, prediction, post-processing objects that are finished
    THEN wait can be called and are not blocking
    """
    httpx_mock.add_response(
        method="POST",
        url="https://test.test/geometries/7412/predictions",
        json={"id": "2222", "state": "successful"},
        status_code=200,
    )

    httpx_mock.add_response(
        method="POST",
        url="https://test.test/predictions/2222/post-processings/GlobalCoefficients",
        json={"id": "3333", "state": "successful"},
        status_code=200,
    )
    geometry = simai_client.geometries._model_from(
        {"id": "7412", "state": "successful", "predictions": []}
    )
    pred = geometry.run_prediction(Vx=10)
    assert pred.id == "2222"
    global_coefficients = pred.post.global_coefficients()
    assert global_coefficients.id == "3333"
    assert not geometry.is_pending
    assert not pred.is_pending
    assert not global_coefficients.is_pending
    assert geometry.wait() is True
    assert pred.wait() is True
    assert global_coefficients.wait() is True


create_sse_event = NamedTuple("SSEEvent", [("data", dict)])


def test_sse_event_prediction_success(sse_mixin, prediction_factory):
    """WHEN SSEMixin receives an SSE message updating a prediction to success
    THEN the appropriate prediction is updated and changes state to successful
    """
    pred = prediction_factory(state="processing")
    assert pred.is_pending
    # Mock an SSE success event
    updated_record = pred.fields.copy()
    updated_record.update({"state": "successful", "confidence_score": "high"})
    sse_mixin._handle_sse_event(
        create_sse_event(
            f'{{"target": {{"id": "{pred.id}", "type": "prediction"}}, "status": "successful", "type": "job", "record": {json.dumps(updated_record)}}}'
        )
    )
    assert not pred.is_pending
    assert pred.is_ready
    assert pred.confidence_score == "high"


@pytest.mark.parametrize(
    "start_status, status, record",
    [
        ("processing", "successful", {"confidence_score": "yolo"}),
        ("successful", "processing", {}),
    ],
)
def test_prediction_fields_updated_on_sse_event(
    sse_mixin, prediction_factory, start_status, status, record
):
    prediction = prediction_factory(state=start_status)
    updated_record = prediction.fields.copy()
    updated_record.update(record)
    sse_event = {
        "target": {"id": prediction.id, "type": "prediction"},
        "status": status,
        "type": "job",
    }
    if record:
        sse_event["record"] = updated_record

    sse_mixin._handle_sse_event(create_sse_event(json.dumps(sse_event)))

    assert prediction.fields.get("confidence_score") == record.get("confidence_score")


def test_sse_event_update_prediction_failure(sse_mixin, prediction_factory):
    """WHEN SSEMixin receives a SSE message updating a prediction as failed
    THEN the appropriate prediction object is set to failed and failure_reason field is as expected
    """
    pred = prediction_factory(state="processing")
    assert pred.is_pending
    # Mock a SSE failure event
    updated_record = pred.fields.copy()
    updated_record.update({"state": "failure", "error": "something went wrong"})
    sse_mixin._handle_sse_event(
        create_sse_event(
            f'{{"target": {{"id": "{pred.id}", "type": "prediction"}}, "status": "failure", "type": "job", "record": {json.dumps(updated_record)}}}'
        )
    )
    assert not pred.is_pending
    assert pred.has_failed
    assert pred.failure_reason == "something went wrong"
    with pytest.raises(ProcessingError):
        pred.wait()


def test_wait_timeout_false(simai_client, httpx_mock):
    """WHEN wait timed out
    THEN the return value reflects that to the user (is False)
    """
    httpx_mock.add_response(
        method="POST",
        url="https://test.test/geometries/7412/predictions",
        json={"id": "2222", "state": "pending"},
        status_code=200,
    )
    geometry = simai_client.geometries._model_from(
        {"id": "7412", "state": "successful", "predictions": []}
    )
    pred = geometry.run_prediction(Vx=10)
    assert pred.id == "2222"
    assert pred.wait(0.001) is False


def test_global_wait(simai_client):
    """WHEN simai_client's wait() method is called,
    THEN the wait() method is called once for each registered object.
    """
    pred1 = simai_client._prediction_directory._model_from(
        {"id": "m7541d9", "is_complete": False, "state": "processing"}
    )
    pred2 = simai_client._prediction_directory._model_from(
        {"id": "u87e14", "is_complete": True, "state": "successful"}
    )
    pred3 = simai_client._prediction_directory._model_from(
        {"id": "c963f778", "is_complete": True, "state": "failure"}
    )
    pp1 = simai_client._post_processing_directory._model_from(
        pp_class=GlobalCoefficients,
        data={"id": "ch4687x", "is_complete": False, "state": "processing"},
        prediction=pred2,
    )
    pp2 = simai_client._post_processing_directory._model_from(
        pp_class=VolumeVTU,
        data={"id": "pmx37354", "is_complete": True, "state": "successful"},
        prediction=pred2,
    )

    all_models = [pred1, pred2, pred3, pp1, pp2]
    for model in all_models:
        model.wait = Mock()
    simai_client.wait()
    for model in all_models:
        model.wait.assert_called_once()


def test_prediction_data_update(simai_client, prediction_factory):
    """WHEN simai_client's wait() method is called,
    THEN the wait() method is called once for each registered object.
    """
    pred = prediction_factory(state="processing")
    updated_record = pred.fields.copy()
    updated_record.update({"state": "successful", "confidence_score": "low"})
    simai_client._prediction_directory._handle_sse_event(
        {
            "reason": "",
            "status": "successful",
            "result": {"data": {"values": {"confidence_score": "low"}}, "dim": 1},
            "target": {"id": pred.id, "type": "prediction"},
            "type": "job",
            "record": updated_record,
        }
    )
    assert pred.is_ready
    assert pred.confidence_score == "low"


@pytest.fixture
def live_sse_server():
    """Keep the SSE response open without sending heartbeats to wake the client."""
    connected = Event()
    disconnected = Event()
    send_dummy_event = Event()

    class SSEHandler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/sessions/events":
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                connected.set()
                try:
                    if send_dummy_event.is_set():
                        payload = json.dumps({"type": "session", "service": "test", "status": "ok"})
                        self.wfile.write(f"id: 1\nevent: message\ndata: {payload}\n\n".encode())
                        self.wfile.flush()
                    self.connection.settimeout(10)
                    if not self.connection.recv(1):
                        disconnected.set()
                except (BrokenPipeError, ConnectionResetError):
                    disconnected.set()
            elif self.path.startswith("/workspaces/?") or self.path == "/workspaces/":
                body = b"[]"
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif self.path.startswith("/workspaces"):
                body = b'{"message": "not found"}'
                self.send_response(404)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                self.send_response(404)
                self.end_headers()

        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), SSEHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield {
            "url": f"http://127.0.0.1:{port}",
            "connected": connected,
            "disconnected": disconnected,
            "send_dummy_event": send_dummy_event,
        }
    finally:
        server.shutdown()
        server.server_close()


def test_client_close_stops_idle_sse_stream_immediately(live_sse_server):
    """WHEN close() is called on a SimAIClient with an idle SSE stream
    THEN the SSE thread stops promptly, the server sees the disconnect, and close() is idempotent.
    """
    client = SimAIClient(
        url=live_sse_server["url"],
        organization="toto",
        _disable_authentication=True,
        skip_version_check=True,
    )
    sse_thread = client._api._sse_listener
    assert sse_thread is not None
    assert live_sse_server["connected"].wait(2)
    assert sse_thread.is_alive()

    client.close()
    client.close()  # Idempotent

    assert not sse_thread.is_alive()
    assert client._api._session.is_closed
    assert live_sse_server["disconnected"].wait(2)


def test_client_context_manager_closes_sse_and_session(live_sse_server):
    """WHEN SimAIClient is used as a context manager
    THEN exiting the block stops the SSE listener and closes the HTTP session.
    """
    with SimAIClient(
        url=live_sse_server["url"],
        organization="toto",
        _disable_authentication=True,
        skip_version_check=True,
    ) as client:
        sse_thread = client._api._sse_listener
        assert sse_thread is not None
        assert live_sse_server["connected"].wait(2)
        assert sse_thread.is_alive()

    assert not sse_thread.is_alive()
    assert client._api._session.is_closed
    assert live_sse_server["disconnected"].wait(2)


@pytest.mark.parametrize("receive_event_first", [False, True])
def test_dropped_client_is_garbage_collected_and_closes_sse(live_sse_server, receive_event_first):
    """WHEN a SimAIClient is dropped without calling close()
    THEN the SSE listener thread does not pin it in memory and GC closes the SSE connection.
    """
    if receive_event_first:
        live_sse_server["send_dummy_event"].set()

    client = SimAIClient(
        url=live_sse_server["url"],
        organization="toto",
        _disable_authentication=True,
        skip_version_check=True,
    )
    client_ref = weakref.ref(client)
    sse_thread = client._api._sse_listener
    assert sse_thread is not None
    assert live_sse_server["connected"].wait(2)
    if receive_event_first:
        time.sleep(0.1)

    del client
    gc.collect()

    assert client_ref() is None
    assert not sse_thread.is_alive()
    assert live_sse_server["disconnected"].wait(2)


def test_reported_sse_error_does_not_pin_client(httpx_mock):
    reconnect = Event()

    def first_stream():
        assert reconnect.wait(5)
        yield b":end\n\n"

    url = "https://test.test/sessions/events"
    httpx_mock.add_response(
        url=url,
        headers={"Content-Type": "text/event-stream"},
        stream=IteratorStream(first_stream()),
    )
    httpx_mock.add_response(url=url, status_code=403, text="Organization unavailable")
    api = ApiClient(
        ClientConfig.model_validate(
            {
                "url": "https://test.test",
                "organization": "toto",
                "_disable_authentication": True,
            }
        )
    )
    session = api._session
    api_ref = weakref.ref(api)
    listener = api._sse_listener
    assert listener is not None
    reconnect.set()
    listener.join(timeout=3)
    for _ in range(2):
        with pytest.raises(ConnectionError, match="Organization unavailable"):
            api.check_for_sse_error()

    del api
    gc.collect()
    assert api_ref() is None
    assert session.is_closed


def test_failed_client_init_closes_sse_connection(live_sse_server):
    """WHEN SimAIClient.__init__ fails after starting SSE (e.g. unknown workspace)
    THEN the SSE connection is immediately closed instead of leaking.
    """
    with pytest.raises(InvalidConfigurationError):
        SimAIClient(
            url=live_sse_server["url"],
            organization="toto",
            workspace="does-not-exist",
            _disable_authentication=True,
            skip_version_check=True,
        )

    assert live_sse_server["connected"].wait(2)
    assert live_sse_server["disconnected"].wait(2)


def test_auth_refresh_timer_is_cancelled_on_close(tmp_path, monkeypatch):
    """WHEN _AuthTokensRetriever.close() is called
    THEN any scheduled refresh timer is cancelled.
    """
    monkeypatch.setattr("ansys.simai.core.utils.auth.get_cache_dir", lambda: tmp_path)
    retriever = _AuthTokensRetriever(
        credentials=None,
        session=httpx.Client(),
        auth_cache_hash="test-hash",
        realm_url="https://test.test/auth/realms/simai",
    )
    try:
        retriever._schedule_auth_refresh(3600)
        assert retriever.refresh_timer.is_alive()
        retriever.close()
        retriever.refresh_timer.join(timeout=1)
        assert not retriever.refresh_timer.is_alive()
    finally:
        retriever.session.close()


def test_in_flight_auth_refresh_cannot_rearm_timer_after_close(tmp_path, monkeypatch):
    monkeypatch.setattr("ansys.simai.core.utils.auth.get_cache_dir", lambda: tmp_path)
    refreshing = Event()
    resume = Event()
    with httpx.Client() as session:
        retriever = _AuthTokensRetriever(None, session, "test-hash", "https://test.test")

        def refresh(*, force_refresh):
            refreshing.set()
            assert resume.wait(5)
            retriever._schedule_auth_refresh(3600)

        monkeypatch.setattr(retriever, "get_tokens", refresh)
        retriever._schedule_auth_refresh(TOKEN_REFRESH_BUFFER + 0.01)
        timer = retriever.refresh_timer
        try:
            assert refreshing.wait(2)
            retriever.close()
            resume.set()
            timer.join(timeout=2)
            assert not timer.is_alive()
            assert retriever.refresh_timer is timer
        finally:
            resume.set()
            retriever.close()
