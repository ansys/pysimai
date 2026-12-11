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

import pytest

from ansys.simai.core.data.geomai.models import GeomAIModelConfiguration
from ansys.simai.core.errors import ProcessingError

if TYPE_CHECKING:
    from ansys.simai.core.data.geomai.projects import GeomAIProject


def test_project_rename(simai_client, httpx2_mock):
    project: GeomAIProject = simai_client.geomai._project_directory._model_from(
        {"id": "0011", "name": "riri"}
    )

    httpx2_mock.add_response(
        method="PATCH",
        url="https://test.test/geomai/projects/0011",
        status_code=204,
    )
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/geomai/projects/0011",
        json={"id": "0011", "name": "fifi"},
        status_code=200,
    )

    project.rename("fifi")
    assert project.name == "fifi"


def test_project_list_training_data(simai_client, httpx2_mock):
    project: GeomAIProject = simai_client.geomai._project_directory._model_from(
        {"id": "0011", "name": "riri"}
    )

    httpx2_mock.add_response(
        is_reusable=True,
        method="GET",
        url="https://test.test/geomai/projects/0011/training-data",
        headers={
            "Link": '<https://test.test/geomai/projects/0011/training-data?last_id=first>; rel="next"'
        },
        json=[{"id": "first"}],
        status_code=200,
    )

    httpx2_mock.add_response(
        is_reusable=True,
        method="GET",
        url="https://test.test/geomai/projects/0011/training-data?last_id=first",
        json=[{"id": "second"}],
        status_code=200,
    )
    workspaces = project.list_training_data()

    # deprecated
    assert [data.id for data in project.data()] == ["first", "second"]

    assert [data.id for data in workspaces] == ["first", "second"]


def test_geomai_project_iter(simai_client, httpx2_mock):
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/geomai/projects?",
        headers={"X-Pagination": json.dumps({"total": 999})},
        json=[{"id": "one", "name": "Project One"}],
        status_code=200,
    )

    project_iter = simai_client.geomai.projects.iter()

    assert len(project_iter) == 999
    assert next(project_iter).id == "one"
    assert len(project_iter) == 998
    assert next(project_iter, None) is None
    assert len(project_iter) == 998


def test_geomai_project_list(simai_client, httpx2_mock):
    httpx2_mock.add_response(
        is_reusable=True,
        method="GET",
        url="https://test.test/geomai/projects?",
        headers={"Link": '<https://test.test/geomai/projects?last_id=one>; rel="next"'},
        json=[{"id": "one", "name": "Project One"}],
        status_code=200,
    )
    httpx2_mock.add_response(
        is_reusable=True,
        method="GET",
        url="https://test.test/geomai/projects?last_id=one",
        json=[{"id": "two", "name": "Project Two"}],
        status_code=200,
    )

    projects = simai_client.geomai.projects.list()

    assert len(projects) == 2
    assert [project.id for project in projects] == ["one", "two"]


def test_last_model_configuration(simai_client):
    """Test last_configuration property."""

    last_conf = {"nb_latent_param": 3, "build_preset": "short", "nb_epochs": None}

    raw_project = {
        "id": "xX007Xx",
        "name": "fifi",
        "last_model_configuration": last_conf,
    }

    project: GeomAIProject = simai_client.geomai._project_directory._model_from(raw_project)

    project_last_conf = project.last_model_configuration

    assert isinstance(project_last_conf, GeomAIModelConfiguration)
    assert project_last_conf.model_dump() == last_conf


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


def test_geomai_project_list_workspaces(simai_client, httpx2_mock):
    project = simai_client.geomai.projects._model_from({"id": "0011", "name": "riri"})

    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/geomai/projects/{project.id}/workspaces",
        json=[{"id": "ws01", "name": "Workspace01"}, {"id": "ws02", "name": "Workspace02"}],
        status_code=200,
    )

    workspaces = project.list_workspaces()

    assert len(workspaces) == 2
    assert workspaces[0].id == "ws01"
    assert workspaces[1].id == "ws02"


def test_geomai_project_list_models(simai_client, httpx2_mock):
    project = simai_client.geomai.projects._model_from({"id": "0011", "name": "riri"})

    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/geomai/projects/{project.id}/models",
        json=[{"id": "model01"}, {"id": "model02"}],
        status_code=200,
    )

    models = project.list_models()

    assert len(models) == 2
    assert models[0].id == "model01"
    assert models[1].id == "model02"


def test_geomai_project_list_created_by_me(simai_client, httpx2_mock):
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
        url=f"https://test.test/geomai/projects?{query}",
        json=raw_projects,
        status_code=200,
    )

    projects = simai_client.geomai.projects.list(created_by_me=True)
    assert [project.id for project in projects] == ["abc123", "123abc"]


def test_geomai_project_get_last_workspace(simai_client, httpx2_mock):
    project = simai_client.geomai.projects._model_from({"id": "0011", "name": "riri"})
    expected_query = urlencode(
        [
            (
                "filter[]",
                json.dumps(
                    {"field": "project_id", "operator": "EQ", "value": project.id},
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
        url=f"https://test.test/geomai/workspaces/?{expected_query}",
        json=[{"id": "ws01", "name": "Workspace01"}],
        status_code=200,
    )

    workspace = project.get_last_workspace()

    assert workspace is not None
    assert workspace.id == "ws01"


def test_geomai_project_get_last_workspace_empty_returns_none(simai_client, httpx2_mock):
    project = simai_client.geomai.projects._model_from({"id": "0011", "name": "riri"})
    expected_query = urlencode(
        [
            (
                "filter[]",
                json.dumps(
                    {"field": "project_id", "operator": "EQ", "value": project.id},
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
        url=f"https://test.test/geomai/workspaces/?{expected_query}",
        json=[],
        status_code=200,
    )

    workspace = project.get_last_workspace()

    assert workspace is None


def test_geomai_project_last_model(simai_client):
    project = simai_client.geomai.projects._model_from(
        {"id": "0011", "name": "riri", "latest_model": {"id": "mdl01", "project_id": "0011"}}
    )

    model = project.last_model

    assert model is not None
    assert model.id == "mdl01"
    assert model.project_id == project.id


def test_geomai_project_last_model_none(simai_client):
    project = simai_client.geomai.projects._model_from({"id": "0011", "name": "riri"})

    model = project.last_model

    assert model is None


def test_geomai_project_description_get(simai_client):
    """WHEN a GeomAI project has a description
    THEN it can be retrieved via the description property."""
    project = simai_client.geomai.projects._model_from(
        {"id": "0011", "name": "riri", "description": "A geometry optimization study"}
    )

    assert project.description == "A geometry optimization study"


def test_geomai_project_description_get_none(simai_client):
    """WHEN a GeomAI project has no description
    THEN the description property returns None."""
    project = simai_client.geomai.projects._model_from({"id": "0011", "name": "riri"})

    assert project.description is None


def test_geomai_project_description_set(simai_client, httpx2_mock):
    """WHEN setting a GeomAI project description
    THEN a PATCH request is made with the description."""
    project = simai_client.geomai.projects._model_from(
        {"id": "0011", "name": "riri", "description": None}
    )

    httpx2_mock.add_response(
        method="PATCH",
        url="https://test.test/geomai/projects/0011",
        status_code=204,
    )
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/geomai/projects/0011",
        json={"id": "0011", "name": "riri", "description": "New description"},
        status_code=200,
    )

    project.set_description("New description")
    assert project.description == "New description"


def test_geomai_project_create_with_description(simai_client, httpx2_mock):
    """WHEN creating a GeomAI project with a description
    THEN the description is sent in the request."""
    httpx2_mock.add_response(
        method="POST",
        url="https://test.test/geomai/projects",
        json={"id": "0011", "name": "my_project", "description": "My project description"},
        status_code=200,
    )

    project = simai_client.geomai.projects.create(
        name="my_project", description="My project description"
    )

    assert project.name == "my_project"
    assert project.description == "My project description"


def test_geomai_project_starred_property(simai_client):
    project = simai_client.geomai.projects._model_from(
        {"id": "0011", "name": "riri", "starred": True}
    )

    assert project.starred is True


def test_geomai_project_list_starred(simai_client, httpx2_mock):
    raw_projects = [
        {"id": "abc123", "name": "Starred one", "starred": True},
        {"id": "123abc", "name": "Starred two", "starred": True},
    ]
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/geomai/projects/starred?",
        json=raw_projects,
        status_code=200,
    )

    projects = simai_client.geomai.projects.list(starred=True)

    assert [project.id for project in projects] == ["abc123", "123abc"]
    assert all(project.starred for project in projects)


def test_geomai_project_list_starred_with_filters(simai_client, httpx2_mock):
    raw_filters = [{"field": "name", "operator": "EQ", "value": "Starred one"}]
    query = urlencode([("filter[]", json.dumps(f, separators=(",", ":"))) for f in raw_filters])
    httpx2_mock.add_response(
        method="GET",
        url=f"https://test.test/geomai/projects/starred?{query}",
        json=[{"id": "abc123", "name": "Starred one", "starred": True}],
        status_code=200,
    )

    projects = simai_client.geomai.projects.list(filters={"name": "Starred one"}, starred=True)

    assert [project.id for project in projects] == ["abc123"]


def test_geomai_project_iter_starred(simai_client, httpx2_mock):
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/geomai/projects/starred?",
        headers={"X-Pagination": json.dumps({"total": 999})},
        json=[{"id": "one", "name": "Project One", "starred": True}],
        status_code=200,
    )

    project_iter = simai_client.geomai.projects.iter(starred=True)

    assert len(project_iter) == 999
    assert next(project_iter).id == "one"
    assert len(project_iter) == 998


def test_geomai_project_star(simai_client, httpx2_mock):
    httpx2_mock.add_response(
        method="PUT", url="https://test.test/geomai/projects/0011/starred", status_code=204
    )
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/geomai/projects/0011",
        json={"id": "0011", "name": "riri", "starred": True},
        status_code=200,
    )
    project = simai_client.geomai.projects._model_from({"id": "0011", "name": "riri"})

    project.star()

    assert project.starred is True


def test_geomai_project_unstar(simai_client, httpx2_mock):
    httpx2_mock.add_response(
        method="DELETE", url="https://test.test/geomai/projects/0011/starred", status_code=204
    )
    httpx2_mock.add_response(
        method="GET",
        url="https://test.test/geomai/projects/0011",
        json={"id": "0011", "name": "riri", "starred": False},
        status_code=200,
    )
    project = simai_client.geomai.projects._model_from(
        {"id": "0011", "name": "riri", "starred": True}
    )

    project.unstar()

    assert project.starred is False
