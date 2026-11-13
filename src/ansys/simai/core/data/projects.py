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

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal, NamedTuple, Optional, Union

from ansys.simai.core.data.base import DataModel, Directory
from ansys.simai.core.data.model_configuration import ModelConfiguration
from ansys.simai.core.data.types import (
    Filters,
    Identifiable,
    SizedIterator,
    get_id_from_identifiable,
    to_raw_filters,
)
from ansys.simai.core.errors import InvalidArguments, ProcessingError
from ansys.simai.core.utils.pagination import DataModelIterator

if TYPE_CHECKING:
    from ansys.simai.core.data.global_coefficients_requests import (
        ProcessGlobalCoefficient,
    )
    from ansys.simai.core.data.models import Model
    from ansys.simai.core.data.training_data import TrainingData
    from ansys.simai.core.data.workspaces import Workspace

EXTRA_CALCULETTE_FIELDS = ["Area", "Normals", "Centroids"]

logger = logging.getLogger(__name__)


class IsTrainableInfo(NamedTuple):
    """Properties for project's trainability.

    The objects of this class can be used as booleans
    in condition statements as in the example:

    Example:
        Verify the project is trainable:

        .. code-block:: python

            pt = my_project.is_trainable()

            if pt:
                print(pt)

        It prints:

        .. code-block:: shell

            <is_trainable: False, reason(s): Not enough data to train a model: we need at least 3 data points to train a model.>

    Attributes:
        is_trainable (bool):    True if the project is trainable, False if it is not.
        reason (str):           If not_trainable is False, the reason why the project is not trainable. None otherwise.

    """

    is_trainable: bool
    reason: str = None

    def __bool__(self) -> bool:
        return self.is_trainable

    def __repr__(self) -> str:
        return f"<is_trainable: {self.is_trainable}, reason(s): {self.reason}>"


@dataclass
class ContinuousLearningCapabilities:
    """Provides a project's continuous learning capabilities.

    Args:
        able: Is this project able to use continuous learning feature.
        reasons: Reasons why a project cannot use continuous learning feature.
    """

    able: bool
    reasons: list[str]


@dataclass
class TrainingCapabilities:
    """Provides a project's training capabilities.

    Args:
        continuous_learning: Continuous learning capabilities.
    """

    continuous_learning: ContinuousLearningCapabilities


class Project(DataModel):
    """Provides the local representation of a project object."""

    def __repr__(self) -> str:
        return f"<Project: {self.id}, {self.name}>"

    @property
    def name(self) -> str:
        """Name of project."""
        return self.fields["name"]

    @property
    def description(self) -> Optional[str]:
        """Description of the project."""
        return self.fields.get("description")

    def set_description(self, new_description: Optional[str]) -> None:
        """Set the project description.

        Args:
            new_description: New description for the project.
        """
        self._client._api.update_project(self.id, description=new_description)
        self.reload()

    @property
    def starred(self) -> bool:
        """Whether the current user has starred this project."""
        return self.fields.get("starred", False)

    def star(self) -> None:
        """Star the project for the current user."""
        self._client._api.star_project(self.id)
        self.reload()

    def unstar(self) -> None:
        """Unstar the project for the current user."""
        self._client._api.unstar_project(self.id)
        self.reload()

    def rename(self, new_name: str) -> None:
        """Rename the project.

        Args:
            new_name: New name to give to the project.
        """
        self._client._api.update_project(self.id, name=new_name)
        self.reload()

    @property
    def data(self) -> list["TrainingData"]:
        """(**Deprecated**)List of all :class:`~ansys.simai.core.data.training_data.TrainingData` instances in the project.

        Use :py:meth:`.list_training_data` instead.
        """
        return self.list_training_data()

    @property
    def sample(self) -> Optional["TrainingData"]:
        """Sample of the project. The sample determines what variable and settings are available during model configuration."""
        raw_sample = self.fields["sample"]
        if raw_sample is None:
            return None
        return self._client.training_data._model_from(self.fields["sample"])

    @property
    def training_capabilities(self) -> TrainingCapabilities:
        """Training capabilities of the project. Determines whether a project can use continuous learning."""
        raw_tc = self.fields["training_capabilities"]
        continuous_learning = ContinuousLearningCapabilities(**raw_tc["continuous_learning"])
        return TrainingCapabilities(continuous_learning=continuous_learning)

    @sample.setter
    def sample(self, new_sample: Identifiable["TrainingData"]):
        td_id = get_id_from_identifiable(new_sample)
        self._client._api.set_project_sample(self.id, td_id)
        self.reload()

    @property
    def last_model_configuration(self) -> Optional[ModelConfiguration]:
        """Last :class:`configuration <ansys.simai.core.data.model_configuration.ModelConfiguration>` used for model training in this project."""
        raw_last_model_configuration = self.fields.get("last_model_configuration")
        if raw_last_model_configuration is None:
            return None
        return ModelConfiguration._from_payload(project=self, **raw_last_model_configuration)

    @property
    def last_model(self) -> Optional["Model"]:
        """Last :class:`model <ansys.simai.core.data.models.Model>` launched in the project."""
        model = self.fields.get("last_model", None)
        if not model:
            return None

        return self._client.models._model_from(model)

    def list_workspaces(self) -> list["Workspace"]:
        """List all :class:`~ansys.simai.core.data.workspaces.Workspace` instances in the project."""
        workspaces = self._client._api.get_project_related_workspaces(self.id)
        return [self._client.workspaces._model_from(workspace) for workspace in workspaces]

    def list_training_data(self) -> list["TrainingData"]:
        """List of all :class:`~ansys.simai.core.data.training_data.TrainingData` instances in the project."""
        raw_td_list = self._client._api.iter_training_data_in_project(self.id)
        return [
            self._client.training_data._model_from(training_data) for training_data in raw_td_list
        ]

    def list_models(self) -> list["Model"]:
        """List of all :class:`~ansys.simai.core.data.models.Model` instances in the project."""
        models_data = self._client._api.get_project_models(self.id)
        return [self._client.models._model_from(model_data) for model_data in models_data]

    def is_trainable(self) -> IsTrainableInfo:
        """Check if the project meets the prerequisites to be trained."""
        tt = self._client._api.is_project_trainable(self.id)
        return IsTrainableInfo(**tt)

    def delete(self) -> None:
        """Delete the project."""
        self._client._api.delete_project(self.id)

    def get_variables(self) -> Optional[dict[str, list[str]]]:
        """Get the available variables for the model's input/output."""
        if not self.sample:
            return None

        sample_metadata = self.sample.fields.get("extracted_metadata")
        data = {}
        for key, vals in sample_metadata.items():
            local_fields = vals.get("fields", [])
            data[key] = [local_field.get("name") for local_field in local_fields]
        return data

    def process_gc_formula(
        self,
        gc_formula: str,
        bc: list[str] = None,
        surface_variables: list[str] = None,
        gc_location: Literal["cells", "points"] = "cells",
    ) -> Union[float, None]:
        """Process the formula of a global coefficient according to the project sample.
        It handles checking and computing the global coefficient formula as one workflow.
        """

        if not self.sample:
            raise ProcessingError(
                f"No sample is set for the project {self.id}. A sample should be set "
                f"for computing the results of a Global Coefficients formula."
            )

        sample_metadata = self.sample.fields.get("extracted_metadata")

        gc_process_id = f"{self.id}-process-{gc_formula}-{gc_location}"
        # A registered request would be reused with its previous variables
        self._client._process_gc_formula_directory._unregister_item_with_id(gc_process_id)
        gc_process: ProcessGlobalCoefficient = (
            self._client._process_gc_formula_directory._model_from(
                data={
                    "id": gc_process_id,
                },
                project_id=self.id,
                gc_formula=gc_formula,
                sample_metadata=sample_metadata,
                bc=bc,
                surface_variables=surface_variables,
                gc_location=gc_location,
            )
        )

        gc_process.run()
        gc_process.wait()

        return gc_process.result

    def cancel_build(self):
        """Cancel a build if there is one pending."""

        self.reload()
        if self.fields.get("is_being_trained") is False:
            raise ProcessingError("No build pending for this project.")
        self._client._api.cancel_build(self.id)

    def set_as_current_project(self) -> None:
        """Configure the client to use this project instead of the one currently configured."""
        self._client.current_project = self

    def get_last_workspace(self) -> Optional["Workspace"]:
        """Get the last generated workspace of the project."""
        workspace = self._client._api.get_project_last_workspace(self.id)
        if not workspace:
            return None
        return self._client.workspaces._model_from(workspace[0])


class ProjectDirectory(Directory[Project]):
    """Provides a collection of methods related to projects.

    This class is accessed through ``client.projects``.

    Example:
        List all projects::

            import ansys.simai.core as asc

            simai_client = asc.from_config()
            simai_client.projects.list()

        List only the projects starred by the current user::

            simai_client.projects.list(starred=True)
    """

    _data_model = Project

    def iter(
        self, filters: Optional[Filters] = None, starred: bool = False
    ) -> SizedIterator[Project]:
        """Iterate over all :class`Project` objects on the server.

        Args:
            filters: Optional :obj:`~.types.Filters` to apply.
            starred: Whether to only return the projects starred by the current user.

        Returns:
            Iterator over all :class:`Project` objects on the server.
        """
        raw_filters = to_raw_filters(filters)
        raw_iterable = self._client._api.iter_projects(raw_filters, starred=starred)
        return DataModelIterator(raw_iterable, self)

    def list(
        self,
        filters: Optional[Filters] = None,
        created_by_me: Optional[bool] = None,
        starred: bool = False,
    ) -> list[Project]:
        """List all projects available on the server.

        Args:
            filters: Optional :obj:`~.types.Filters` to apply.
            created_by_me: Whether to only return the projects created by the current user.
            starred: Whether to only return the projects starred by the current user.
        """
        raw_filters = to_raw_filters(filters)
        if created_by_me:
            user_uuid = self._client._api._session.auth._user_uuid
            if not user_uuid:
                pass
            else:
                created_by_me_filter = to_raw_filters({"created_by": user_uuid})
                if raw_filters:
                    raw_filters.extend(created_by_me_filter)
                else:
                    raw_filters = created_by_me_filter

        return list(self.iter(raw_filters, starred=starred))

    def create(self, name: str, description: Optional[str] = None) -> Project:
        """Create a project.

        Args:
            name: Name to give to the project.
            description: Optional description for the project.
        """
        return self._model_from(
            self._client._api.create_project(name=name, description=description)
        )

    def get(self, id: Optional[str] = None, name: Optional[str] = None) -> Project:
        """Get a project by either ID or name.

        You can specify either the ID or the name, not both.

        Args:
            id: ID of the project.
            name: Name of the project.

        Raises:
            ansys.simai.core.errors.NotFoundError: If the project doesn't exist
        """
        if name and id:
            raise InvalidArguments("Cannot specify both 'id' and 'name' arguments.")
        elif name:
            return self._model_from(self._client._api.get_project_by_name(name))
        elif id:
            return self._model_from(self._client._api.get_project(id))
        else:
            raise InvalidArguments("Either 'id' or 'name' argument must be specified.")

    def delete(self, project: Identifiable[Project]) -> None:
        """Delete a project.

        Args:
            project: ID or :class:`model <Project>` of the project.
        """
        self._client._api.delete_project(get_id_from_identifiable(project))

    def cancel_build(self, project: Identifiable[Project]):
        """Cancel a build if one is in progress.

        Args:
            project: ID or :class:`model <Project>` of the project.
        """

        project_id = get_id_from_identifiable(project)
        project_response = self._client._api.get_project(project_id)
        if project_response.get("is_being_trained") is False:
            raise ProcessingError("No build pending for this project.")
        self._client._api.cancel_build(project_id)
