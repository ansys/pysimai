:description: Create a project for a GeomAI model with PySimAI, upload geometry files as training data, and wait for their processing.

.. _geomai_models_upload_training_data:

Upload training data for a GeomAI model
=======================================

**Applies to:** GeomAI models

To upload training data for a GeomAI model, create a :term:`project` with
:meth:`geomai_client.projects.create()<ansys.simai.core.data.geomai.projects.GeomAIProjectDirectory.create>`,
then upload each geometry file with
:meth:`geomai_client.training_data.create_from_file()<ansys.simai.core.data.geomai.training_data.GeomAITrainingDataDirectory.create_from_file>`.
Each geometry file is one :term:`training data point`. For the formats and the requirements of the
files, see :ref:`geometry_requirements`.

Script to upload training data for a GeomAI model
-------------------------------------------------

This script gets the project or creates it, then uploads each geometry file of a folder as training
data, or adds the training data that already exists to the project. It then waits for the data
extraction and prints how many training data points are ready.

.. code-block:: python

   import os

   import ansys.simai.core as asc
   from ansys.simai.core.errors import NotFoundError, ProcessingError

   DATASET_PATH = "<path_to_your_geometry_folder>"

   simai_client = asc.SimAIClient(organization="<your_organization>")
   geomai_client = simai_client.geomai

   # Get the project, or create it if it doesn't exist
   try:
       project = geomai_client.projects.get(name="<your_project_name>")
   except NotFoundError:
       project = geomai_client.projects.create("<your_project_name>")

   # Upload each geometry file, or add it to the project if it's already uploaded
   for fname in os.listdir(DATASET_PATH):
       if not fname.lower().endswith((".vtp", ".stl")):
           continue
       td_name = os.path.splitext(fname)[0]
       try:
           existing_td = geomai_client.training_data.get(name=td_name)
           existing_td.add_to_project(project)
       except NotFoundError:
           geomai_client.training_data.create_from_file(
               file=os.path.join(DATASET_PATH, fname), project=project
           )

   # Wait for the processing of the training data
   project_data = project.list_training_data()
   for data in project_data:
       try:
           data.wait()
       except ProcessingError:
           print(f"'{data.name}' failed: {data.failure_reason}")

   ready_count = sum(1 for d in project_data if d.is_ready)
   print(f"Project '{project.name}': {ready_count}/{len(project_data)} training data points ready.")

Create or get a project
-----------------------

A project, :class:`~ansys.simai.core.data.geomai.projects.GeomAIProject`, holds the training data
of a GeomAI model. Get an existing project by name with
:meth:`geomai_client.projects.get()<ansys.simai.core.data.geomai.projects.GeomAIProjectDirectory.get>`.
The method raises :class:`~ansys.simai.core.errors.NotFoundError` if no project has this name.
Create the project in that case. ``NotFoundError`` comes from the imports of the script at the
start of this page:

.. code-block:: python

   try:
       project = geomai_client.projects.get(name="<your_project_name>")
   except NotFoundError:
       project = geomai_client.projects.create("<your_project_name>")

``geomai_client.projects.create()`` also accepts an optional ``description`` argument:

.. code-block:: python

   project = geomai_client.projects.create(
       "<your_project_name>", description="<your_project_description>"
   )

Upload a geometry file
----------------------

The
:meth:`create_from_file()<ansys.simai.core.data.geomai.training_data.GeomAITrainingDataDirectory.create_from_file>`
method creates a :class:`~ansys.simai.core.data.geomai.training_data.GeomAITrainingData` object,
uploads the file, and starts its processing. The name of the training data is the file name
without its extension. In the script, the call runs for each file of the folder. For one file:

.. code-block:: python

   training_data = geomai_client.training_data.create_from_file(
       file="<path_to_your_geometry>.vtp", project=project
   )

``create_from_file()`` doesn't check the file extension on the client. The script skips the files
that aren't ``.vtp`` or ``.stl`` with its own check.

.. note::

   If you don't pass ``project``, the training data is attached to the current project of the
   client, if one is set. To set it, use the ``geomai_project`` client option or
   ``geomai_client.set_current_project("<your_project_name>")``. For more information, see
   :doc:`/user-guide/common-tasks/client-options`.

Add existing training data to the project
-----------------------------------------

Training data that you already uploaded doesn't need a new upload. Get it by name with
:meth:`geomai_client.training_data.get()<ansys.simai.core.data.geomai.training_data.GeomAITrainingDataDirectory.get>`
and add it to the project with
:meth:`add_to_project()<ansys.simai.core.data.geomai.training_data.GeomAITrainingData.add_to_project>`:

.. code-block:: python

   existing_td = geomai_client.training_data.get(name="<your_training_data_name>")
   existing_td.add_to_project(project)

To remove training data from a project, use
:meth:`remove_from_project()<ansys.simai.core.data.geomai.training_data.GeomAITrainingData.remove_from_project>`:

.. code-block:: python

   existing_td.remove_from_project(project)

.. warning::

   ``remove_from_project()`` raises :class:`~ansys.simai.core.errors.ApiClientError` if the
   project is in training. For more information, see
   :doc:`/user-guide/common-tasks/manage-resources`.

Wait for the processing of the training data
--------------------------------------------

After upload, Ansys SimAI processes each geometry. List the training data of the project with
:meth:`project.list_training_data()<ansys.simai.core.data.geomai.projects.GeomAIProject.list_training_data>`
and call ``wait()`` on each item. ``wait()`` raises
:class:`~ansys.simai.core.errors.ProcessingError` if the processing fails, and the reason is in
``failure_reason``. ``ProcessingError`` comes from the imports of the script at the start of this
page:

.. code-block:: python

   project_data = project.list_training_data()
   for data in project_data:
       try:
           data.wait()
       except ProcessingError:
           print(f"'{data.name}' failed: {data.failure_reason}")

   ready_count = sum(1 for d in project_data if d.is_ready)
   print(f"Project '{project.name}': {ready_count}/{len(project_data)} training data points ready.")

For more ways to wait, see :doc:`/user-guide/common-tasks/work-asynchronously`. An "invalid
geometry" failure means that the geometry doesn't meet the requirements. For how to fix it, see
:ref:`geometry_requirements`.

Expected result when you run the script
---------------------------------------

The script prints a line for each training data point that failed processing, then a summary:

.. code-block:: text

   '<training_data_name>' failed: <failure_reason>
   Project '<your_project_name>': 24/24 training data points ready.

When all the training data points are ready, you can build a GeomAI model.

Errors when you upload training data
------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - Exception
     - Cause
     - Fix
   * - :class:`~ansys.simai.core.errors.NotFoundError`
     - No project or training data has the requested name.
     - Create the project, or upload the file with ``create_from_file()``.
   * - :class:`~ansys.simai.core.errors.ProcessingError`
     - The processing of a geometry failed, for example because the geometry is invalid.
     - Read ``failure_reason``, fix the geometry, and upload it again.
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - The ``file`` argument isn't a valid path or named file.
     - Pass a path, or a ``(file, name)`` tuple.
   * - ``AttributeError``
     - The name of the file has no extension.
     - Add the ``.vtp`` or ``.stl`` extension to the file name.

More about how to upload training data for a GeomAI model
---------------------------------------------------------

- :doc:`/user-guide/geomai-models/prepare-training-data`
- :doc:`/user-guide/geomai-models/configure-a-model`
- :doc:`/user-guide/common-tasks/work-asynchronously`
- :ref:`ref_create_project_upload_data`
- :class:`~ansys.simai.core.data.geomai.projects.GeomAIProjectDirectory`
- :class:`~ansys.simai.core.data.geomai.training_data.GeomAITrainingDataDirectory`
- :class:`~ansys.simai.core.data.geomai.training_data.GeomAITrainingData`
