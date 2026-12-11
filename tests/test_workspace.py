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
from typing import TYPE_CHECKING
from urllib.parse import urlencode

from ansys.simai.core.data.model_configuration import ModelConfiguration

if TYPE_CHECKING:
    from ansys.simai.core.data.projects import Project
    from ansys.simai.core.data.workspaces import Workspace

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
            {
                "format": "value",
                "keys": None,
                "location": "cell",
                "name": "WallShearStress_0",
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
            },
            {
                "format": "value",
                "keys": None,
                "location": "cell",
                "name": "Velocity_0",
                "unit": None,
            },
            {
                "format": "value",
                "keys": None,
                "location": "cell",
                "name": "Velocity_1",
                "unit": None,
            },
            {
                "format": "value",
                "keys": None,
                "location": "cell",
                "name": "VolumeFractionWater",
                "unit": None,
            },
        ]
    },
}

MODEL_CONF_RAW = {
    "boundary_conditions": {"Vx": {}},
    "build_preset": "debug",
    "continuous": False,
    "fields": {
        "surface": [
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
                "name": "WallShearStress_0",
                "unit": None,
            },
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
            },
            {
                "format": "value",
                "keys": None,
                "location": "cell",
                "name": "Velocity_0",
                "unit": None,
            },
        ],
    },
    "global_coefficients": [
        {"formula": "max(Pressure)", "name": "maxpress", "gc_location": "cells"}
    ],
    "scalars_to_predict": [],
    "simulation_volume": {
        "X": {"length": 300.0, "type": "relative_to_min", "value": 15.0},
        "Y": {"length": 80.0, "type": "absolute", "value": -80},
        "Z": {"length": 40.0, "type": "absolute", "value": -20.0},
    },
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


def test_workspace_download_mer_data(simai_client, httpx2_mock):
    """WHEN downloading mer csv file
    THEN the content of the file matches the content of the response.
    """

    workspace: Workspace = simai_client._workspace_directory._model_from(
        {"id": "0011", "name": "riri"}
    )
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/workspaces/{workspace.id}/mer-data",
        content=b"mer-data-geometries",
        status_code=200,
    )

    in_memory = workspace.download_mer_data()
    data_in_file = in_memory.readline()
    assert data_in_file.decode("ascii") == "mer-data-geometries"


def test_workspace_rename(simai_client, httpx2_mock):
    workspace: Workspace = simai_client._workspace_directory._model_from(
        {"id": "0011", "name": "riri"}
    )

    httpx2_mock.add_response(
        method="PATCH",
        url="https://test.test/workspaces/0011",
        status_code=204,
    )
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/workspaces/0011",
        json={"id": "0011", "name": "fifi"},
        status_code=200,
    )

    workspace.rename("fifi")
    assert workspace.name == "fifi"


def test_get_workspace_model_configuration(
    mocker, simai_client, httpx2_mock, training_data_factory
):
    workspace: Workspace = simai_client._workspace_directory._model_from(
        {"id": "0011", "name": "riri", "project": "project101"}
    )

    raw_project = {
        "id": "project101",
        "name": "fifi",
        "sample": SAMPLE_RAW,
    }
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/projects/project101",
        json=raw_project,
        status_code=200,
    )
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/workspaces/0011/model/configuration",
        json=MODEL_CONF_RAW,
        status_code=200,
    )

    project: Project = simai_client._project_directory._model_from(raw_project)
    mocker.patch.object(project, "process_gc_formula", autospec=True)
    assert isinstance(workspace.model_configuration, ModelConfiguration)
    assert workspace.model_configuration.project == project
    assert workspace.model_configuration._to_payload() == MODEL_CONF_RAW


def test_workspace_list_predictions(simai_client, httpx2_mock):
    workspace: Workspace = simai_client._workspace_directory._model_from(
        {"id": "0011", "name": "riri"}
    )

    raw_predictions = [
        {"id": "pred1"},
        {"id": "pred2"},
    ]
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/predictions/?workspace=0011",
        json=raw_predictions,
        status_code=200,
    )

    predictions = workspace.list_predictions()
    assert len(predictions) == 2
    assert predictions[0].id == "pred1"
    assert predictions[1].id == "pred2"


def test_workspace_list_geometries(simai_client, httpx2_mock):
    workspace: Workspace = simai_client._workspace_directory._model_from(
        {"id": "0011", "name": "riri"}
    )

    raw_geometries = [
        {"id": "geom1"},
        {"id": "geom2"},
    ]
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/geometries/?workspace=0011",
        json=raw_geometries,
        status_code=200,
    )

    geometries = workspace.list_geometries()
    assert len(geometries) == 2
    assert geometries[0].id == "geom1"
    assert geometries[1].id == "geom2"


def test_workspace_iter(simai_client, httpx2_mock):
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/workspaces/?",
        headers={"X-Pagination": json.dumps({"total": 999})},
        json=[{"id": "one", "name": "Workspace One"}],
        status_code=200,
    )

    workspace_iter = simai_client.workspaces.iter()

    assert len(workspace_iter) == 999
    assert next(workspace_iter).id == "one"
    assert len(workspace_iter) == 998
    assert next(workspace_iter, None) is None
    assert len(workspace_iter) == 998


def test_workspace_list(simai_client, httpx2_mock):
    httpx2_mock.add_response(
        is_reusable=True,
        method="GET",
        url="https://test.test/workspaces/?",
        headers={"Link": '<https://test.test/workspaces/?last_id=one>; rel="next"'},
        json=[{"id": "one", "name": "Workspace One"}],
        status_code=200,
    )
    httpx2_mock.add_response(
        is_reusable=True,
        method="GET",
        url="https://test.test/workspaces/?last_id=one",
        json=[{"id": "two", "name": "Workspace Two"}],
        status_code=200,
    )

    workspaces = simai_client.workspaces.list()

    assert len(workspaces) == 2
    assert [workspace.id for workspace in workspaces] == ["one", "two"]


def test_workspace_list_created_by_me(simai_client, httpx2_mock):
    user_uuid = "user-456"
    simai_client._api._session.auth._user_uuid = user_uuid

    raw_workspaces = [
        {"id": "ws-1", "name": "alpha"},
        {"id": "ws-2", "name": "beta"},
    ]

    raw_filters = [{"field": "created_by", "operator": "EQ", "value": user_uuid}]
    query = urlencode([("filter[]", json.dumps(f, separators=(",", ":"))) for f in raw_filters])
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/workspaces/?{query}",
        json=raw_workspaces,
        status_code=200,
    )

    workspaces = simai_client.workspaces.list(created_by_me=True)
    assert [workspace.id for workspace in workspaces] == ["ws-1", "ws-2"]


def test_workspace_description_get(simai_client):
    """WHEN a workspace has a description
    THEN it can be retrieved via the description property."""
    workspace = simai_client.workspaces._model_from(
        {"id": "ws01", "name": "riri", "description": "My description"}
    )

    assert workspace.description == "My description"


def test_workspace_description_get_none(simai_client):
    """WHEN a workspace has no description
    THEN the description property returns None."""
    workspace = simai_client.workspaces._model_from({"id": "ws01", "name": "riri"})

    assert workspace.description is None


def test_workspace_description_set(simai_client, httpx2_mock):
    """WHEN setting a workspace description
    THEN a PATCH request is made with the description."""
    workspace = simai_client.workspaces._model_from(
        {"id": "ws01", "name": "riri", "description": None}
    )

    httpx2_mock.add_response(
        method="PATCH",
        url="https://test.test/workspaces/ws01",
        status_code=204,
    )
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/workspaces/ws01",
        json={"id": "ws01", "name": "riri", "description": "New description"},
        status_code=200,
    )

    workspace.set_description("New description")
    assert workspace.description == "New description"


def test_workspace_create_with_description(simai_client, httpx2_mock):
    """WHEN creating a workspace with a description
    THEN the description is sent in the request."""
    httpx2_mock.add_response(
        method="POST",
        url="https://test.test/workspaces/",
        json={"id": "ws01", "name": "my_workspace", "description": "My workspace description"},
        status_code=200,
    )

    workspace = simai_client.workspaces.create(
        name="my_workspace", model_id="mdl01", description="My workspace description"
    )

    assert workspace.name == "my_workspace"
    assert workspace.description == "My workspace description"
