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
from io import BytesIO
from typing import TYPE_CHECKING
from urllib.parse import urlencode

import pytest

from ansys.simai.core.data.geomai.models import GeomAIModelConfiguration
from ansys.simai.core.errors import InvalidArguments, NotFoundError

if TYPE_CHECKING:
    from ansys.simai.core.data.geomai.workspaces import GeomAIWorkspace


NB_EPOCHS = 50
NB_LATENT_PARAMS = 10

MODEL_CONF_RAW = {"nb_epochs": NB_EPOCHS, "nb_latent_param": NB_LATENT_PARAMS, "build_preset": None}


def test_geomai_workspace_download_mer(simai_client, httpx2_mock):
    """WHEN downloading mer zip file
    THEN the content of the file matches the content of the response.
    """

    workspace: GeomAIWorkspace = simai_client.geomai._workspace_directory._model_from(
        {"id": "abc123", "name": "HL3"}
    )
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/geomai/workspaces/{workspace.id}/model-evaluation-report",
        text="mer-geomai",
        status_code=200,
    )

    in_memory = workspace.download_model_evaluation_report()
    data_in_file = in_memory.readline()
    assert data_in_file.decode("ascii") == "mer-geomai"


def test_geomai_workspace_rename(simai_client, httpx2_mock):
    workspace: GeomAIWorkspace = simai_client.geomai._workspace_directory._model_from(
        {"id": "0011", "name": "riri"}
    )

    httpx2_mock.add_response(
        method="PATCH",
        url="https://test.test/geomai/workspaces/0011",
        status_code=204,
    )
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/geomai/workspaces/0011",
        json={"id": "0011", "name": "fifi"},
        status_code=200,
    )

    workspace.rename("fifi")
    assert workspace.name == "fifi"


def test_geomai_workspace_get_latent_parameters(simai_client, httpx2_mock):
    workspace: GeomAIWorkspace = simai_client.geomai._workspace_directory._model_from(
        {"id": "abc123", "name": "HL3"}
    )
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/geomai/workspaces/{workspace.id}/model/latent-parameters-json",
        text='{"geometry1": [1,2,3]}',
        status_code=200,
    )

    latent_parameters = workspace.get_latent_parameters()
    assert isinstance(latent_parameters, dict)
    assert latent_parameters == {"geometry1": [1, 2, 3]}


def test_geomai_workspace_get_latent_parameters_returns_binary_file_when_file_set(
    simai_client, httpx2_mock
):
    workspace: GeomAIWorkspace = simai_client.geomai._workspace_directory._model_from(
        {"id": "abc123", "name": "HL3"}
    )

    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/geomai/workspaces/{workspace.id}/model/latent-parameters-json",
        text='{"geometry1": [1,2,3]}',
        status_code=200,
    )
    target_file = BytesIO()
    returned_file = BytesIO(b'{"geometry1": [1, 2, 3]}')

    latent_parameters = workspace.get_latent_parameters(target_file)

    assert isinstance(latent_parameters, BytesIO)
    assert latent_parameters.getvalue() == returned_file.getvalue()


def test_geomai_workspace_get_latent_parameters_with_n(simai_client, httpx2_mock):
    workspace: GeomAIWorkspace = simai_client.geomai._workspace_directory._model_from(
        {"id": "abc123", "name": "HL3"}
    )
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/geomai/workspaces/{workspace.id}/model/latent-parameters-json",
        text='{"geometry1": [1,2,3,4,5], "geometry2": [5,4,3,2,1]}',
        status_code=200,
    )

    latent_parameters = workspace.get_latent_parameters(n=3)
    assert latent_parameters == {"geometry1": [1, 2, 3], "geometry2": [5, 4, 3]}


def test_geomai_workspace_get_latent_parameters_n_exceeds_length(simai_client, httpx2_mock):
    workspace: GeomAIWorkspace = simai_client.geomai._workspace_directory._model_from(
        {"id": "abc123", "name": "HL3"}
    )
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/geomai/workspaces/{workspace.id}/model/latent-parameters-json",
        text='{"geometry1": [1,2,3]}',
        status_code=200,
    )

    with pytest.raises(InvalidArguments, match="n .* exceeds"):
        workspace.get_latent_parameters(n=10)


def test_geomai_workspace_get_latent_parameters_n_none_returns_all(simai_client, httpx2_mock):
    workspace: GeomAIWorkspace = simai_client.geomai._workspace_directory._model_from(
        {"id": "abc123", "name": "HL3"}
    )
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/geomai/workspaces/{workspace.id}/model/latent-parameters-json",
        text='{"geometry1": [1,2,3,4,5]}',
        status_code=200,
    )

    latent_parameters = workspace.get_latent_parameters(n=None)
    assert latent_parameters == {"geometry1": [1, 2, 3, 4, 5]}


def test_geomai_workspace_get_latent_parameters_with_n_and_file(simai_client, httpx2_mock):
    workspace: GeomAIWorkspace = simai_client.geomai._workspace_directory._model_from(
        {"id": "abc123", "name": "HL3"}
    )
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/geomai/workspaces/{workspace.id}/model/latent-parameters-json",
        text='{"geometry1": [1,2,3,4,5]}',
        status_code=200,
    )

    target_file = BytesIO()
    result = workspace.get_latent_parameters(file=target_file, n=3)

    assert result is target_file
    assert json.loads(target_file.read().decode("utf-8")) == {"geometry1": [1, 2, 3]}


def test_get_workspace_model_configuration(
    mocker, simai_client, httpx2_mock, training_data_factory
):
    workspace: GeomAIWorkspace = simai_client.geomai._workspace_directory._model_from(
        {"id": "0011", "name": "riri"}
    )

    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/geomai/workspaces/0011/model/configuration",
        json=MODEL_CONF_RAW,
        status_code=200,
    )

    assert workspace.model_configuration.model_dump() == MODEL_CONF_RAW
    assert isinstance(workspace.model_configuration, GeomAIModelConfiguration)


def test_get_workspace_model_manifest(simai_client, httpx2_mock):
    workspace: GeomAIWorkspace = simai_client.geomai._workspace_directory._model_from(
        {"id": "0011", "name": "riri"}
    )

    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/geomai/workspaces/0011/model/manifest/public",
        json={
            "model_name": "my-model",
            "coreml_version": "1.2.3",
            "nb_latent_param": 512,
            "build_preset": None,
            "nb_epochs": 42,
            "requested_nb_epochs": 50,
        },
        status_code=200,
    )

    manifest = workspace.model_manifest
    assert manifest.name == "my-model"
    assert manifest.nb_latent_parameters == 512
    assert manifest.build_preset is None
    assert manifest.nb_epochs == 42
    assert manifest.requested_nb_epochs == 50
    assert workspace.model_manifest is manifest


def test_get_workspace_model_manifest_missing(simai_client, httpx2_mock):
    workspace: GeomAIWorkspace = simai_client.geomai._workspace_directory._model_from(
        {"id": "0011", "name": "riri"}
    )

    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/geomai/workspaces/0011/model/manifest/public",
        status_code=404,
    )

    with pytest.raises(NotFoundError):
        _ = workspace.model_manifest


def test_geomai_workspace_list_predictions(simai_client, httpx2_mock):
    workspace: GeomAIWorkspace = simai_client.geomai._workspace_directory._model_from(
        {"id": "abc123", "name": "HL3"}
    )
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/geomai/workspaces/{workspace.id}/predictions",
        json=[
            {"id": "pred1", "name": "Prediction 1"},
            {"id": "pred2", "name": "Prediction 2"},
        ],
        status_code=200,
    )

    predictions = workspace.list_predictions()
    assert len(predictions) == 2
    assert predictions[0].id == "pred1"
    assert predictions[1].id == "pred2"


def test_geomai_workspace_iter(simai_client, httpx2_mock):
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/geomai/workspaces/?",
        headers={"X-Pagination": json.dumps({"total": 999})},
        json=[{"id": "one", "name": "Workspace One"}],
        status_code=200,
    )

    workspace_iter = simai_client.geomai.workspaces.iter()

    assert len(workspace_iter) == 999
    assert next(workspace_iter).id == "one"
    assert len(workspace_iter) == 998
    assert next(workspace_iter, None) is None
    assert len(workspace_iter) == 998


def test_geomai_workspace_list(simai_client, httpx2_mock):
    httpx2_mock.add_response(
        is_reusable=True,
        method="GET",
        url="https://test.test/geomai/workspaces/?",
        headers={"Link": '<https://test.test/geomai/workspaces/?last_id=one>; rel="next"'},
        json=[{"id": "one", "name": "Workspace One"}],
        status_code=200,
    )
    httpx2_mock.add_response(
        is_reusable=True,
        method="GET",
        url="https://test.test/geomai/workspaces/?last_id=one",
        json=[{"id": "two", "name": "Workspace Two"}],
        status_code=200,
    )

    workspaces = simai_client.geomai.workspaces.list()

    assert len(workspaces) == 2
    assert [workspace.id for workspace in workspaces] == ["one", "two"]


def test_geomai_workspace_list_created_by_me(simai_client, httpx2_mock):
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
        url=f"https://test.test/geomai/workspaces/?{query}",
        json=raw_workspaces,
        status_code=200,
    )

    workspaces = simai_client.geomai.workspaces.list(created_by_me=True)
    assert [workspace.id for workspace in workspaces] == ["ws-1", "ws-2"]


def test_geomai_workspace_description_get(simai_client):
    """WHEN a GeomAI workspace has a description
    THEN it can be retrieved via the description property."""
    workspace = simai_client.geomai.workspaces._model_from(
        {"id": "ws01", "name": "riri", "description": "My description"}
    )

    assert workspace.description == "My description"


def test_geomai_workspace_description_get_none(simai_client):
    """WHEN a GeomAI workspace has no description
    THEN the description property returns None."""
    workspace = simai_client.geomai.workspaces._model_from({"id": "ws01", "name": "riri"})

    assert workspace.description is None


def test_geomai_workspace_description_set(simai_client, httpx2_mock):
    """WHEN setting a GeomAI workspace description
    THEN a PATCH request is made with the description."""
    workspace = simai_client.geomai.workspaces._model_from(
        {"id": "ws01", "name": "riri", "description": None}
    )

    httpx2_mock.add_response(
        method="PATCH",
        url="https://test.test/geomai/workspaces/ws01",
        status_code=204,
    )
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/geomai/workspaces/ws01",
        json={"id": "ws01", "name": "riri", "description": "New description"},
        status_code=200,
    )

    workspace.set_description("New description")
    assert workspace.description == "New description"


def test_geomai_workspace_create_with_description(simai_client, httpx2_mock):
    """WHEN creating a GeomAI workspace with a description
    THEN the description is sent in the request."""
    httpx2_mock.add_response(
        method="POST",
        url="https://test.test/geomai/projects/proj01/workspaces",
        json={"id": "ws01", "name": "my_workspace", "description": "My workspace description"},
        status_code=200,
    )

    workspace = simai_client.geomai.workspaces.create(
        name="my_workspace", project="proj01", description="My workspace description"
    )

    assert workspace.name == "my_workspace"
    assert workspace.description == "My workspace description"
