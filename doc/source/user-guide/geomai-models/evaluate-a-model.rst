:description: Download the Model Evaluation Report of a GeomAI model, read its chamfer distance metrics, and check the training settings of the model.

.. _evaluation_workflows_geomai:

.. _geomai_models_evaluate_a_model:

Evaluate a GeomAI model
=======================

**Applies to:** GeomAI models

Download the :term:`Model Evaluation Report` (MER) of a trained GeomAI model with
:meth:`GeomAIWorkspace.download_model_evaluation_report()<ansys.simai.core.data.geomai.workspaces.GeomAIWorkspace.download_model_evaluation_report>`,
read its reconstruction metrics, and check the settings that the model was trained with. If the
metrics or the generated geometries show a quality problem, see
:doc:`/user-guide/geomai-models/troubleshoot-a-model`.

Script to evaluate a GeomAI model
---------------------------------

This script downloads the Model Evaluation Report of a GeomAI model and prints its training
settings. Replace the organization and the workspace name with yours.

.. code-block:: python

   import ansys.simai.core as asc
   from ansys.simai.core.errors import NotFoundError

   simai_client = asc.SimAIClient(organization="<your_organization>")
   geomai_client = simai_client.geomai

   workspace = geomai_client.workspaces.get(name="<your_workspace_name>")

   # Download the Model Evaluation Report as a ZIP file
   workspace.download_model_evaluation_report("model_evaluation_report.zip")

   # Check the training settings
   try:
       manifest = workspace.model_manifest
       print(f"Build preset: {manifest.build_preset}")
       print(f"Epochs: {manifest.nb_epochs} completed, {manifest.requested_nb_epochs} requested")
       print(f"Latent parameters: {manifest.nb_latent_parameters}")
   except NotFoundError:
       print("This GeomAI model has no model manifest")

Before you evaluate a model
---------------------------

To evaluate a GeomAI model, you need its workspace:

#. Build the GeomAI model. See :doc:`/user-guide/geomai-models/build-a-model`. The build creates
   the workspace.
#. Get the workspace by its name. To find the name, list the workspaces. See
   :doc:`/user-guide/common-tasks/manage-resources`.

Download the Model Evaluation Report
------------------------------------

After the build, Ansys SimAI produces a Model Evaluation Report for the GeomAI model. For a
GeomAI model, it's a ZIP file. For a SimAI model, it's a PDF file: see
:doc:`/user-guide/simai-models/evaluate-a-model`.

Get the workspace and call ``download_model_evaluation_report()``. The method writes the ZIP file
to the path that you pass. Without a path, it returns a binary file object.

.. code-block:: python

   workspace = geomai_client.workspaces.get(name="<your_workspace_name>")

   # Download the Model Evaluation Report as a ZIP file
   workspace.download_model_evaluation_report("model_evaluation_report.zip")

The report contains:

- Reconstruction metrics: the chamfer distance for each reconstructed training geometry.
- Quality histograms: visual indicators of which geometries are well reconstructed.
- Interpolation examples: interpolations between pairs of training geometries, computed
  automatically.
- Parameter Importance: how much each :term:`latent dimension` contributes to the variability of
  the training data. Use it to work with a reduced :term:`latent space`. For more information, see
  :doc:`/user-guide/geomai-models/work-with-a-reduced-latent-space`.

Read the chamfer distance
-------------------------

The chamfer distance measures how close a reconstructed geometry is to the original. A lower value
means a better reconstruction. The report includes a threshold that shows whether the chamfer
distance of each geometry is in the acceptable range for the GeomAI model.

Inspect the histogram of the chamfer distances across all training geometries. Most geometries
should cluster in a narrow band: a tight distribution means that the GeomAI model treats the
training data consistently. If some geometries sit far outside that band, or the whole
distribution is shifted high, see :doc:`/user-guide/geomai-models/troubleshoot-a-model`.

Check the training settings
---------------------------

The ``model_manifest`` property of the workspace returns a
:class:`~ansys.simai.core.data.geomai.workspaces.GeomAIModelManifest` object with the settings of
the trained GeomAI model:

- ``build_preset``: the :term:`build preset of a GeomAI model` that trained it, or ``None`` if you
  set the number of epochs instead.
- ``nb_epochs``: the number of :term:`epochs <epoch>` completed.
- ``requested_nb_epochs``: the number of epochs that you requested.
- ``nb_latent_parameters``: the number of latent parameters. This is the value that you set with
  ``nb_latent_param`` in the model configuration.

Ansys SimAI can train for fewer epochs than you request. To see why, see
:doc:`/user-guide/geomai-models/configure-a-model`.

.. code-block:: python

   manifest = workspace.model_manifest
   print(f"Build preset: {manifest.build_preset}")
   print(f"Epochs: {manifest.nb_epochs} completed, {manifest.requested_nb_epochs} requested")
   print(f"Latent parameters: {manifest.nb_latent_parameters}")

.. note::

   ``model_manifest`` raises :class:`~ansys.simai.core.errors.NotFoundError` for GeomAI models
   built before model manifests existed.

Look at the generated geometries
--------------------------------

.. tip::

   The metrics of the report don't show everything. Before you use a GeomAI model in a workflow,
   look at the geometries that it generates. Generate random geometries to get an overview of what
   the model can produce, and interpolate between two training geometries to check that the
   transitions are smooth, without abrupt jumps or garbled intermediate shapes. See
   :doc:`/user-guide/geomai-models/generate-geometries` and
   :doc:`/user-guide/geomai-models/interpolate-geometries`.

Expected result when you run the script
---------------------------------------

The script writes ``model_evaluation_report.zip`` to the current folder and prints the training
settings, for example:

.. code-block:: text

   Build preset: default
   Epochs: 100 completed, 100 requested
   Latent parameters: 512

For a GeomAI model without a model manifest, it prints ``This GeomAI model has no model manifest``
instead of the settings.

Errors when you evaluate a GeomAI model
---------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - Exception
     - Cause
     - Fix
   * - :class:`~ansys.simai.core.errors.NotFoundError`
     - No workspace has the requested name.
     - Check the workspace name. See :doc:`/user-guide/common-tasks/manage-resources`.
   * - :class:`~ansys.simai.core.errors.NotFoundError`
     - The GeomAI model has no model manifest because it was built before model manifests existed.
     - Read the settings in the configuration that you used for the build.

More about how to evaluate a GeomAI model
-----------------------------------------

- :doc:`/user-guide/geomai-models/troubleshoot-a-model`
- :doc:`/user-guide/geomai-models/configure-a-model`
- :doc:`/user-guide/geomai-models/generate-geometries`
- :doc:`/user-guide/geomai-models/interpolate-geometries`
- :class:`~ansys.simai.core.data.geomai.workspaces.GeomAIWorkspace`
- :class:`~ansys.simai.core.data.geomai.workspaces.GeomAIModelManifest`
