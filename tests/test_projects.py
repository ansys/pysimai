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
from functools import partial
from typing import TYPE_CHECKING
from urllib.parse import urlencode

import pytest

from ansys.simai.core.data.models import ModelConfiguration
from ansys.simai.core.data.training_data import TrainingData
from ansys.simai.core.errors import ApiClientError, ProcessingError

if TYPE_CHECKING:
    from ansys.simai.core.data.projects import Project


def test_project_rename(simai_client, httpx2_mock):
    project: Project = simai_client._project_directory._model_from({"id": "0011", "name": "riri"})

    httpx2_mock.add_response(
        method="PATCH",
        url="https://test.test/projects/0011",
        status_code=204,
    )
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/projects/0011",
        json={"id": "0011", "name": "fifi"},
        status_code=200,
    )

    project.rename("fifi")
    assert project.name == "fifi"


def test_project_list_training_data(simai_client, httpx2_mock):
    project: Project = simai_client._project_directory._model_from({"id": "0011", "name": "riri"})

    httpx2_mock.add_response(
        is_reusable=True,
        method="GET",
        url="https://test.test/projects/0011/data",
        headers={"Link": '<https://test.test/projects/0011/data?last_id=first>; rel="next"'},
        json=[{"id": "first"}],
        status_code=200,
    )

    httpx2_mock.add_response(
        is_reusable=True,
        method="GET",
        url="https://test.test/projects/0011/data?last_id=first",
        json=[{"id": "second"}],
        status_code=200,
    )

    tds = project.list_training_data()

    # deprecated
    assert [data.id for data in project.data] == ["first", "second"]

    assert [data.id for data in tds] == ["first", "second"]


def test_project_iter(simai_client, httpx2_mock):
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/projects",
        headers={"X-Pagination": json.dumps({"total": 999})},
        json=[{"id": "one", "name": "Project One"}],
        status_code=200,
    )

    project_iter = simai_client.projects.iter()

    assert len(project_iter) == 999
    assert next(project_iter).id == "one"
    assert len(project_iter) == 998
    assert next(project_iter, None) is None
    assert len(project_iter) == 998


def test_project_list(simai_client, httpx2_mock):
    httpx2_mock.add_response(
        is_reusable=True,
        method="GET",
        url="https://test.test/projects",
        headers={"Link": '<https://test.test/projects?last_id=one>; rel="next"'},
        json=[{"id": "one", "name": "Project One"}],
        status_code=200,
    )
    httpx2_mock.add_response(
        is_reusable=True,
        method="GET",
        url="https://test.test/projects?last_id=one",
        json=[{"id": "two", "name": "Project Two"}],
        status_code=200,
    )

    projects = simai_client.projects.list()

    assert len(projects) == 2
    assert [project.id for project in projects] == ["one", "two"]


def test_project_sample(simai_client, httpx2_mock):
    raw_td = {"id": "28-06-1712", "name": "jean-jacques rousseau"}
    raw_project = {"id": "xX007Xx", "name": "fifi", "sample": None}

    project: Project = simai_client._project_directory._model_from(raw_project)

    httpx2_mock.add_response(
        method="PUT",
        url=f"https://test.test/projects/{project.id}/sample",
        status_code=200,
    )
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/projects/{project.id}",
        json={**raw_project, "sample": raw_td},
        status_code=200,
    )
    assert project.sample is None
    project.sample = raw_td["id"]
    assert isinstance(project.sample, TrainingData)
    assert project.sample.id == raw_td["id"]


@pytest.mark.parametrize(
    "status_code,response_body,error_type",
    [
        (200, {"is_trainable": True}, None),
        (200, {"is_trainable": False, "reason": "a reason why it fails"}, None),
        (400, None, ApiClientError),
    ],
)
def test_is_trainable(simai_client, status_code, response_body, error_type, httpx2_mock):
    """Test is_trainable method according to is_trainable parameter and the response status code."""
    raw_project = {"id": "xX007Xx", "name": "fifi", "sample": None}

    project: Project = simai_client._project_directory._model_from(raw_project)

    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/projects/{project.id}/trainable",
        status_code=status_code,
        json=response_body,
    )

    if status_code == 200:
        pt = project.is_trainable()

        assert bool(pt) is response_body.get("is_trainable")
        assert pt.reason == response_body.get("reason")
    else:
        with pytest.raises(error_type):
            project.is_trainable()


########## Variables for testing get_variables ##########
METADATA_RAW = {
    "boundary_conditions": {
        "fields": [
            {
                "format": "value",
                "keys": None,
                "name": "Vx",
                "unit": None,
                "value": -5.569587230682373,
            }
        ]
    },
    "surface": {
        "fields": [
            {
                "format": "value",
                "keys": None,
                "location": "cell",
                "name": "Pressure",
                "unit": None,
            },
            {
                "format": "value",
                "keys": None,
                "location": "cell",
                "name": "TurbulentViscosity",
                "unit": None,
            },
        ]
    },
    "volume": {
        "fields": [
            {
                "format": "value",
                "keys": None,
                "location": "cell",
                "name": "Pressure",
                "unit": None,
            }
        ]
    },
}

VARS_OUT = {
    "boundary_conditions": ["Vx"],
    "surface": ["Pressure", "TurbulentViscosity"],
    "volume": ["Pressure"],
}

SAMPLE_RAW = {
    "extracted_metadata": METADATA_RAW,
    "id": "DarkKnight",
    "is_complete": True,
    "is_deletable": True,
    "is_in_a_project_being_trained": False,
    "is_sample_of_a_project": True,
    "luggage_version": "52.2.2",
}


@pytest.mark.parametrize(
    "in_sample,vars_out",
    [
        (None, None),
        (SAMPLE_RAW, VARS_OUT),
    ],
)
def test_get_variables(simai_client, in_sample, vars_out):
    """WHEN sample exists
    THEN the output is the names of the available variables"""
    raw_project = {"id": "xX007Xx", "name": "fifi", "sample": in_sample}

    project: Project = simai_client._project_directory._model_from(raw_project)

    var_pool = project.get_variables()
    assert var_pool == vars_out


def test_last_model_configuration(simai_client):
    """Test last_configuration property."""

    last_conf = {
        "boundary_conditions": {"Vx": {}},
        "build_preset": "debug",
        "continuous": False,
        "fields": {
            "surface": [
                {
                    "format": "value",
                    "keys": None,
                    "location": "cell",
                    "name": "TurbulentViscosity",
                    "unit": None,
                }
            ],
            "surface_input": [],
            "surface_pp_input": [],
            "volume": [
                {
                    "format": "value",
                    "keys": None,
                    "location": "cell",
                    "name": "Pressure",
                    "unit": None,
                }
            ],
        },
        "global_coefficients": [],
        "simulation_volume": {
            "X": {"length": 300.0, "type": "relative_to_min", "value": 15.0},
            "Y": {"length": 80.0, "type": "absolute", "value": -80},
            "Z": {"length": 40.0, "type": "absolute", "value": -20.0},
        },
        "scalars_to_predict": [],
    }

    raw_project = {
        "id": "xX007Xx",
        "name": "fifi",
        "sample": SAMPLE_RAW,
        "last_model_configuration": last_conf,
    }

    project: Project = simai_client._project_directory._model_from(raw_project)

    project_last_conf = project.last_model_configuration

    assert isinstance(project_last_conf, ModelConfiguration)
    assert project_last_conf._to_payload() == last_conf


def test_process_gc_formula_with_no_sample(simai_client):
    """WHEN no sample is defined in the project
    THEN an exception is raised in process_gc_formula."""
    raw_project = {"id": "xX007Xx", "name": "fifi", "sample": None}
    project: Project = simai_client._project_directory._model_from(raw_project)

    with pytest.raises(ProcessingError):
        project.process_gc_formula("max(Pressure)")


def test_process_gc_formula_without_cache(simai_client, delayed_events, httpx2_mock):
    gc_formula = "max(Pressure)"
    compute_result = 0.25478328
    raw_project = {"id": "xX007Xx", "name": "fifi", "sample": SAMPLE_RAW}
    project: Project = simai_client._project_directory._model_from(raw_project)
    httpx2_mock.add_response(
        method="POST",
        url=f"https://test.test/projects/{project.id}/process-formula",
        status_code=204,
    )
    check_sse_event = {
        "status": "successful",
        "target": {
            "id": "xX007Xx",
            "action": "check",
            "formula": gc_formula,
            "gc_location": "cells",
        },
    }
    compute_sse_event = {
        "status": "successful",
        "target": {
            "id": "xX007Xx",
            "action": "compute",
            "formula": gc_formula,
            "location": "cells",
            "gc_location": "cells",
        },
        "result": {"value": compute_result},
    }
    sse_callback = simai_client._process_gc_formula_directory._handle_sse_event
    # Schedule events with proper sequencing - check event first, then compute event
    delayed_events.add(partial(sse_callback, data=check_sse_event))
    delayed_events.add(partial(sse_callback, data=compute_sse_event))
    delayed_events.start()

    result = project.process_gc_formula(gc_formula)

    assert result == compute_result


def test_process_gc_formula_with_cache(simai_client, httpx2_mock):
    raw_project = {"id": "xX007Xx", "name": "fifi", "sample": SAMPLE_RAW}
    project: Project = simai_client._project_directory._model_from(raw_project)
    httpx2_mock.add_response(
        method="POST",
        url=f"https://test.test/projects/{project.id}/process-formula",
        status_code=200,
        json={
            "formula": "max(Pressure)",
            "result": 0.25478328,
        },
    )

    # No need to wait for the SSE event, the cache value is returned by the API
    result = project.process_gc_formula("max(Pressure)")

    assert result == 0.25478328


def test_cancel_build_for_specified_project_id(simai_client, httpx2_mock):
    """WHEN I call projects.cancel_build() for a specified project id
    THEN it returns None if there is an build in progress
    AND raises a ProcessingError otherwise
    """

    project = simai_client.projects._model_from({"id": "e45y123", "name": "proj"})

    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/projects/{project.id}",
        json={"id": "e45y123", "is_being_trained": True},
        status_code=200,
    )

    httpx2_mock.add_response(
        method="POST",
        url=f"https://test.test/projects/{project.id}/cancel-training",
        json={"id": "e45y123", "is_being_trained": False},
        status_code=200,
    )

    simai_client.projects.cancel_build(project.id)

    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/projects/{project.id}",
        json={"id": "e45y123", "is_being_trained": False},
        status_code=200,
    )

    with pytest.raises(ProcessingError) as excinfo:
        simai_client.projects.cancel_build(project.id)
        assert "No build pending for this project" in excinfo.value


def test_cancel_active_build_from_project(simai_client, httpx2_mock):
    """WHEN I call cancel_build() from a project with an active build
    THEN returns None
    """

    project = simai_client.projects._model_from({"id": "e45y123", "name": "proj"})

    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/projects/{project.id}",
        json={"id": "e45y123", "is_being_trained": True},
        status_code=200,
    )

    httpx2_mock.add_response(
        method="POST",
        url=f"https://test.test/projects/{project.id}/cancel-training",
        json={"id": "e45y123"},
        status_code=200,
    )

    project.cancel_build()
    assert len(httpx2_mock.get_requests()) == 2


def test_cancel_inactive_build_from_project(simai_client, httpx2_mock):
    """WHEN I call cancel_build() from a project with an inactive build
    THEN it raises a ProcessingError
    """

    project = simai_client.projects._model_from({"id": "e45y123", "name": "proj"})

    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/projects/{project.id}",
        json={"id": "e45y123", "is_being_trained": False},
        status_code=200,
    )

    with pytest.raises(ProcessingError) as excinfo:
        project.cancel_build()
        assert "No build pending for this project" in excinfo.value
    assert len(httpx2_mock.get_requests()) == 1


def test_project_list_workspaces(simai_client, httpx2_mock):
    project = simai_client.projects._model_from({"id": "0011", "name": "riri"})

    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/projects/{project.id}/workspaces",
        json=[{"id": "ws01", "name": "Workspace01"}, {"id": "ws02", "name": "Workspace02"}],
        status_code=200,
    )

    workspaces = project.list_workspaces()

    assert len(workspaces) == 2
    assert workspaces[0].id == "ws01"
    assert workspaces[1].id == "ws02"


def test_project_list_models(simai_client, httpx2_mock):
    project = simai_client.projects._model_from({"id": "0011", "name": "riri"})

    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/projects/{project.id}/models",
        json=[{"id": "model01", "name": "Model01"}, {"id": "model02", "name": "Model02"}],
        status_code=200,
    )

    models = project.list_models()

    assert len(models) == 2
    assert models[0].id == "model01"
    assert models[1].id == "model02"


def test_project_list_created_by_me(simai_client, httpx2_mock):
    user_uuid = "user123-abc"
    simai_client._api._session.auth._user_uuid = user_uuid

    raw_projects = [
        {"id": "abc123", "name": "This is my name"},
        {"id": "123abc", "name": "This is also my name"},
    ]

    raw_filters = [{"field": "created_by", "operator": "EQ", "value": user_uuid}]
    query = urlencode([("filter[]", json.dumps(f, separators=(",", ":"))) for f in raw_filters])
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/projects?{query}",
        json=raw_projects,
        status_code=200,
    )

    projects = simai_client.projects.list(created_by_me=True)
    assert [project.id for project in projects] == ["abc123", "123abc"]


def test_project_get_last_workspace(simai_client, httpx2_mock):
    project = simai_client.projects._model_from({"id": "0011", "name": "riri"})
    expected_query = urlencode(
        [
            (
                "filter[]",
                json.dumps(
                    {"field": "project", "operator": "EQ", "value": project.id},
                    separators=(",", ":"),
                ),
            ),
            (
                "sort[]",
                json.dumps(
                    {"field": "id", "order": "desc"},
                    separators=(",", ":"),
                ),
            ),
            ("page_size", 1),
        ]
    )
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/workspaces/?{expected_query}",
        json=[{"id": "ws01", "name": "Workspace01"}],
        status_code=200,
    )

    workspace = project.get_last_workspace()

    assert workspace is not None
    assert workspace.id == "ws01"


def test_project_get_last_workspace_empty_returns_none(simai_client, httpx2_mock):
    project = simai_client.projects._model_from({"id": "0011", "name": "riri"})
    expected_query = urlencode(
        [
            (
                "filter[]",
                json.dumps(
                    {"field": "project", "operator": "EQ", "value": project.id},
                    separators=(",", ":"),
                ),
            ),
            (
                "sort[]",
                json.dumps(
                    {"field": "id", "order": "desc"},
                    separators=(",", ":"),
                ),
            ),
            ("page_size", 1),
        ]
    )
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/workspaces/?{expected_query}",
        json=[],
        status_code=200,
    )

    workspace = project.get_last_workspace()

    assert workspace is None


def test_project_last_model(simai_client):
    project = simai_client.projects._model_from(
        {"id": "0011", "name": "riri", "last_model": {"id": "mdl01", "project_id": "0011"}}
    )

    model = project.last_model

    assert model is not None
    assert model.id == "mdl01"
    assert model.project_id == project.id


def test_project_last_model_none(simai_client):
    project = simai_client.projects._model_from({"id": "0011", "name": "riri"})

    model = project.last_model

    assert model is None


def test_project_description_get(simai_client):
    """WHEN a project has a description
    THEN it can be retrieved via the description property."""
    project = simai_client.projects._model_from(
        {"id": "0011", "name": "riri", "description": "My description"}
    )

    assert project.description == "My description"


def test_project_description_get_none(simai_client):
    """WHEN a project has no description
    THEN the description property returns None."""
    project = simai_client.projects._model_from({"id": "0011", "name": "riri"})

    assert project.description is None


def test_project_description_set(simai_client, httpx2_mock):
    """WHEN setting a project description
    THEN a PATCH request is made with the description."""
    project = simai_client.projects._model_from({"id": "0011", "name": "riri", "description": None})

    httpx2_mock.add_response(
        method="PATCH",
        url="https://test.test/projects/0011",
        status_code=204,
    )
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/projects/0011",
        json={"id": "0011", "name": "riri", "description": "New description"},
        status_code=200,
    )

    project.set_description("New description")
    assert project.description == "New description"


def test_project_create_with_description(simai_client, httpx2_mock):
    """WHEN creating a project with a description
    THEN the description is sent in the request."""
    httpx2_mock.add_response(
        method="POST",
        url="https://test.test/projects",
        json={"id": "0011", "name": "my_project", "description": "My project description"},
        status_code=200,
    )

    project = simai_client.projects.create(name="my_project", description="My project description")

    assert project.name == "my_project"
    assert project.description == "My project description"


def test_process_gc_formula_sends_latest_variables(simai_client, httpx2_mock):
    """WHEN the same formula is processed twice with different variables
    THEN the second request is built from the second set of variables."""
    raw_project = {"id": "xX007Xx", "name": "fifi", "sample": SAMPLE_RAW}
    project: Project = simai_client._project_directory._model_from(raw_project)
    for _ in range(2):
        httpx2_mock.add_response(
            method="POST",
            url=f"https://test.test/projects/{project.id}/process-formula",
            status_code=200,
            json={"formula": "max(Pressure)", "result": 0.25478328},
        )

    project.process_gc_formula("max(Pressure)", ["Vx"], ["Pressure"])
    project.process_gc_formula("max(Pressure)", [], ["TurbulentViscosity"])

    payload = json.loads(httpx2_mock.get_requests()[-1].content)
    assert payload["bc_list"] == []
    assert [fd["name"] for fd in payload["surface_field_list"]] == ["TurbulentViscosity"]


def test_project_starred_property(simai_client):
    project = simai_client.projects._model_from({"id": "0011", "name": "riri", "starred": True})

    assert project.starred is True


def test_project_list_starred(simai_client, httpx2_mock):
    raw_projects = [
        {"id": "abc123", "name": "Starred one", "starred": True},
        {"id": "123abc", "name": "Starred two", "starred": True},
    ]
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/projects/starred?",
        json=raw_projects,
        status_code=200,
    )

    projects = simai_client.projects.list(starred=True)

    assert [project.id for project in projects] == ["abc123", "123abc"]
    assert all(project.starred for project in projects)


def test_project_list_starred_with_filters(simai_client, httpx2_mock):
    raw_filters = [{"field": "name", "operator": "EQ", "value": "Starred one"}]
    query = urlencode([("filter[]", json.dumps(f, separators=(",", ":"))) for f in raw_filters])
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/projects/starred?{query}",
        json=[{"id": "abc123", "name": "Starred one", "starred": True}],
        status_code=200,
    )

    projects = simai_client.projects.list(filters={"name": "Starred one"}, starred=True)

    assert [project.id for project in projects] == ["abc123"]


def test_project_list_starred_created_by_me(simai_client, httpx2_mock):
    user_uuid = "user123-abc"
    simai_client._api._session.auth._user_uuid = user_uuid

    raw_filters = [{"field": "created_by", "operator": "EQ", "value": user_uuid}]
    query = urlencode([("filter[]", json.dumps(f, separators=(",", ":"))) for f in raw_filters])
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/projects/starred?{query}",
        json=[{"id": "abc123", "name": "Starred mine", "starred": True}],
        status_code=200,
    )

    projects = simai_client.projects.list(created_by_me=True, starred=True)

    assert [project.id for project in projects] == ["abc123"]


def test_project_iter_starred(simai_client, httpx2_mock):
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/projects/starred?",
        headers={"X-Pagination": json.dumps({"total": 999})},
        json=[{"id": "one", "name": "Project One", "starred": True}],
        status_code=200,
    )

    project_iter = simai_client.projects.iter(starred=True)

    assert len(project_iter) == 999
    assert next(project_iter).id == "one"
    assert len(project_iter) == 998


def test_project_star(simai_client, httpx2_mock):
    httpx2_mock.add_response(
        method="PUT", url="https://test.test/projects/0011/starred", status_code=204
    )
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/projects/0011",
        json={"id": "0011", "name": "riri", "starred": True},
        status_code=200,
    )
    project = simai_client.projects._model_from({"id": "0011", "name": "riri"})

    project.star()

    assert project.starred is True


def test_project_unstar(simai_client, httpx2_mock):
    httpx2_mock.add_response(
        method="DELETE", url="https://test.test/projects/0011/starred", status_code=204
    )
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/projects/0011",
        json={"id": "0011", "name": "riri", "starred": False},
        status_code=200,
    )
    project = simai_client.projects._model_from({"id": "0011", "name": "riri", "starred": True})

    project.unstar()

    assert project.starred is False
