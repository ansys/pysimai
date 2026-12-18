:description: Generate new geometries with a GeomAI model in PySimAI, from chosen latent parameters or at random, download them, and set their resolution.

.. _geomai_models_generate_geometries:

Generate geometries with a GeomAI model
=======================================

**Applies to:** GeomAI models

In a GeomAI model, a prediction generates a geometry. Each prediction returns a
:class:`~ansys.simai.core.data.geomai.predictions.GeomAIPrediction` object that you download as a
``.vtp`` file. You can start a prediction in two ways:

- Pass a :class:`~ansys.simai.core.data.geomai.predictions.GeomAIPredictionConfiguration` object
  with :term:`latent parameters <latent parameter>` to
  :meth:`geomai_client.predictions.run()<ansys.simai.core.data.geomai.predictions.GeomAIPredictionDirectory.run>`.
- Call
  :meth:`geomai_client.predictions.sample()<ansys.simai.core.data.geomai.predictions.GeomAIPredictionDirectory.sample>`
  for a random geometry.

Before you generate geometries
------------------------------

You need a built GeomAI model and its :term:`workspace`. The build creates the workspace. See
:doc:`/user-guide/geomai-models/build-a-model`. To find the name of the workspace, list the
workspaces. See :doc:`/user-guide/common-tasks/manage-resources`.

Script to generate geometries
-----------------------------

This script generates five geometries from random latent parameters and downloads them.

.. code-block:: python

   import os
   import random

   import ansys.simai.core as asc
   from ansys.simai.core.data.geomai.predictions import GeomAIPredictionConfiguration
   from ansys.simai.core.errors import ProcessingError

   OUTPUT_DIR = "random_geometries"
   NUM_GEOMETRIES = 5

   simai_client = asc.SimAIClient(organization="<your_organization>")
   geomai_client = simai_client.geomai

   workspace = geomai_client.workspaces.get(name="<your_workspace_name>")

   # Get the number of latent parameters of the GeomAI model
   latent_vectors = workspace.get_latent_parameters()
   if not latent_vectors:
       raise SystemExit("The workspace has no latent parameters.")
   nb_latent_params = len(next(iter(latent_vectors.values())))

   os.makedirs(OUTPUT_DIR, exist_ok=True)

   # Generate geometries from random latent parameters
   predictions = []
   for _ in range(NUM_GEOMETRIES):
       latent_params = [random.gauss(0, 1) for _ in range(nb_latent_params)]
       config = GeomAIPredictionConfiguration(latent_params=latent_params)
       predictions.append(geomai_client.predictions.run(config, workspace))

   # Download the generated geometries
   for i, prediction in enumerate(predictions):
       output_path = os.path.join(OUTPUT_DIR, f"random_{i + 1:02d}_{prediction.id}.vtp")
       try:
           if prediction.wait(timeout=600):
               prediction.download(output_path)
               print(f"Saved geometry to {output_path}")
           else:
               print(f"Prediction {i + 1} timed out.")
       except ProcessingError:
           print(f"Prediction {i + 1} failed: {prediction.failure_reason}")

Generate a geometry from latent parameters
------------------------------------------

Choose the position of the new geometry in the :term:`latent space`. Each training geometry has a
:term:`latent vector`, and a new latent vector gives a new geometry. In the script, these lines
get the number of latent parameters, draw random latent parameters, and run the predictions:

.. code-block:: python

   latent_vectors = workspace.get_latent_parameters()
   nb_latent_params = len(next(iter(latent_vectors.values())))

   predictions = []
   for _ in range(NUM_GEOMETRIES):
       latent_params = [random.gauss(0, 1) for _ in range(nb_latent_params)]
       config = GeomAIPredictionConfiguration(latent_params=latent_params)
       predictions.append(geomai_client.predictions.run(config, workspace))

``workspace.get_latent_parameters()`` returns a dictionary that maps each training geometry name to
its latent vector, or an empty dictionary when the workspace has no latent parameters. Use these
vectors as reference points for exploration and interpolation.

The length of a latent vector is the number of latent parameters of the model. The quickstart reads
it from ``workspace.model_manifest.nb_latent_parameters``. Models built before manifests existed
have no manifest and raise a ``NotFoundError``, so this script reads it from the latent vectors.

Follow these rules for ``latent_params``:

- Length: the list can have as many floats as the :term:`number of latent parameters` of the
  GeomAI model, 512 by default, or fewer. For a shorter list, see
  :doc:`/user-guide/geomai-models/work-with-a-reduced-latent-space`.
- Range: stay close to the latent parameters of the training data. The script draws values from a
  standard normal distribution, which gives values mostly between -3 and +3. Values far from the
  latent parameters of the training data can give garbled or void geometries.

.. tip::

   To see the distribution of the latent parameters of the training data, plot the vectors that
   ``workspace.get_latent_parameters()`` returns.

``geomai_client.predictions.run()`` also accepts the configuration as a dictionary, for example
``dict(latent_params=[0.1, 1.2, 0.76])``. If you don't pass ``workspace``, the prediction runs in
the current workspace of the client. To set it, use the ``geomai_workspace`` client option or
``geomai_client.set_current_workspace("<your_workspace_name>")``. For more information, see
:doc:`/user-guide/common-tasks/client-options`.

Download a generated geometry
-----------------------------

A prediction produces a ``.vtp`` file. Wait for the prediction, then download the file with
:meth:`prediction.download()<ansys.simai.core.data.geomai.predictions.GeomAIPrediction.download>`.
In the script, these lines download the geometry of each prediction:

.. code-block:: python

   output_path = os.path.join(OUTPUT_DIR, f"random_{i + 1:02d}_{prediction.id}.vtp")
   try:
       if prediction.wait(timeout=600):
           prediction.download(output_path)
           print(f"Saved geometry to {output_path}")
       else:
           print(f"Prediction {i + 1} timed out.")
   except ProcessingError:
       print(f"Prediction {i + 1} failed: {prediction.failure_reason}")

For how ``wait()`` works and for more ways to wait, see
:doc:`/user-guide/common-tasks/work-asynchronously`.

``prediction.download()`` waits for the prediction before it downloads. To download by ID, use
``geomai_client.predictions.download(prediction.id, "<your_output_file>.vtp")``. This method
doesn't wait and raises an error if the prediction isn't ready.

You can use the downloaded ``.vtp`` files in your usual solver, as geometries to run predictions
on with a SimAI model, or for other postprocessing.

.. _ref_geomai_resolution_section:

Set the resolution of a generated geometry
------------------------------------------

The ``resolution`` parameter of ``GeomAIPredictionConfiguration`` is a tuple of three positive
integers ``(x, y, z)``, the number of voxels along each axis. By default, it's set automatically
from the training data. To set it, add ``resolution`` to the configuration of the script:

.. code-block:: python

   config = GeomAIPredictionConfiguration(
       latent_params=latent_params,
       resolution=(300, 300, 300),
   )

Choose the resolution from the use case:

- Low resolution, for example ``(50, 50, 50)``: fast generation, for quick previews.
- Medium resolution, for example ``(100, 100, 100)``: a good balance for most use cases.
- High resolution, for example ``(300, 300, 300)`` or more: captures fine details and sharp
  edges.

The total number of voxels must not exceed 900³, that is, ``x * y * z <= 729,000,000``. The client
doesn't check this limit: the server rejects a request above it. At the maximum resolution, a
prediction takes about 10 minutes.

.. tip::

   If generated geometries have the right shape but lack sharpness or have an unexpected number of
   disconnected parts, increase the resolution.

Generate a random geometry
--------------------------

.. warning::

   The ``sample()`` method is in beta. It's likely to be recast or retired. Don't include it in
   a production workflow.

``sample()`` is the simplest way to see what a GeomAI model can produce. It picks random latent
parameters with a sampling strategy that stays within the bounds of the training data. This example
is separate from the script. It uses the ``geomai_client`` and ``workspace`` variables of the
script:

.. code-block:: python

   prediction = geomai_client.predictions.sample(workspace=workspace)
   prediction.download("sample.vtp")

``sample()`` also accepts a ``resolution`` argument. Without it, the resolution is set
automatically from the closest training data point.

Expected result when you run the script
---------------------------------------

The script creates the ``random_geometries`` folder and prints one line for each generated
geometry:

.. code-block:: text

   Saved geometry to random_geometries/random_01_<prediction_id>.vtp
   Saved geometry to random_geometries/random_02_<prediction_id>.vtp
   ...

Errors when you generate geometries
-----------------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - Exception
     - Cause
     - Fix
   * - :class:`~ansys.simai.core.errors.ProcessingError`
     - The prediction failed, or the server failed to process the request.
     - Read ``prediction.failure_reason``. Check the number of latent parameters and the
       resolution.
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - ``latent_params`` is missing or isn't a list of floats.
     - Read the message: it lists each invalid field and the reason.
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - ``resolution`` isn't a tuple of three positive integers.
     - Fix the resolution.
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - You didn't pass a workspace and the client has no current workspace. The message reads
       ``Argument None is neither a data model nor an ID string.``
     - Pass the workspace, or set the current workspace.
   * - :class:`~ansys.simai.core.errors.NotFoundError`
     - No workspace has the requested name.
     - Check the workspace name with ``geomai_client.workspaces.list()``. For more information, see
       :doc:`/user-guide/common-tasks/manage-resources`.

For the other exceptions, see :doc:`/user-guide/common-tasks/handle-errors`.

More about how to generate geometries
-------------------------------------

- :doc:`/user-guide/geomai-models/work-with-a-reduced-latent-space`
- :doc:`/user-guide/geomai-models/interpolate-geometries`
- :doc:`/user-guide/geomai-models/project-a-geometry`
- :ref:`ref_generate_random_geometries`
- :class:`~ansys.simai.core.data.geomai.predictions.GeomAIPredictionDirectory`
- :class:`~ansys.simai.core.data.geomai.predictions.GeomAIPredictionConfiguration`
- :class:`~ansys.simai.core.data.geomai.predictions.GeomAIPrediction`
- :meth:`~ansys.simai.core.data.geomai.workspaces.GeomAIWorkspace.get_latent_parameters`
