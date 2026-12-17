:description: Interpolate between two geometries of a GeomAI model by mixing their latent vectors and generating a geometry for each mix.

.. _geomai_models_interpolate_and_project:

.. _geomai_models_interpolate_geometries:

Interpolate between geometries
==============================

**Applies to:** GeomAI models

Interpolate between two geometries of the training data by mixing their
:term:`latent vectors <latent vector>`, which you get from
:meth:`workspace.get_latent_parameters()<ansys.simai.core.data.geomai.workspaces.GeomAIWorkspace.get_latent_parameters>`,
and generate a geometry for each mix. To get the latent parameters of a geometry that isn't in the
training data, see :doc:`/user-guide/geomai-models/project-a-geometry`.

Before you interpolate
----------------------

Interpolating requires a built GeomAI model and its :term:`workspace`. To get them:

#. Upload the training data. See :doc:`/user-guide/geomai-models/upload-training-data`.
#. Configure the GeomAI model. See :doc:`/user-guide/geomai-models/configure-a-model`.
#. Build the GeomAI model. The build creates the workspace. See
   :doc:`/user-guide/geomai-models/build-a-model`.

Script to interpolate between geometries
----------------------------------------

This script generates 11 geometries on a straight path between two training geometries.

.. code-block:: python

   import os

   import ansys.simai.core as asc
   from ansys.simai.core.data.geomai.predictions import GeomAIPredictionConfiguration
   from ansys.simai.core.errors import ProcessingError

   OUTPUT_DIR = "interpolations"
   NUM_STEPS = 10
   GEOM_A_NAME = "<your_first_geometry_name>"
   GEOM_B_NAME = "<your_second_geometry_name>"


   def interpolate_latents(vec1, vec2, alpha):
       """Linear interpolation between two latent vectors (alpha 0.0 = vec1, 1.0 = vec2)."""
       return [(1 - alpha) * x + alpha * y for x, y in zip(vec1, vec2)]


   simai_client = asc.SimAIClient(organization="<your_organization>")
   geomai_client = simai_client.geomai

   workspace = geomai_client.workspaces.get(name="<your_workspace_name>")

   # Get the latent vectors of the two geometries
   latent_dict = workspace.get_latent_parameters()

   for name in (GEOM_A_NAME, GEOM_B_NAME):
       if name not in latent_dict:
           raise ValueError(f"Geometry '{name}' not found. Available: {list(latent_dict)}")

   vec_a = latent_dict[GEOM_A_NAME]
   vec_b = latent_dict[GEOM_B_NAME]

   # Generate a geometry for each mix of the latent vectors
   predictions = []
   for i in range(NUM_STEPS + 1):
       latent_params = interpolate_latents(vec_a, vec_b, i / NUM_STEPS)
       config = GeomAIPredictionConfiguration(latent_params=latent_params)
       predictions.append(geomai_client.predictions.run(config, workspace))

   # Download the generated geometries
   os.makedirs(OUTPUT_DIR, exist_ok=True)
   for i, prediction in enumerate(predictions):
       try:
           if not prediction.wait(timeout=600):
               print(f"Prediction {i + 1} timed out.")
               continue
       except ProcessingError:
           print(f"Prediction {i + 1} failed: {prediction.failure_reason}")
           continue
       output_path = os.path.join(OUTPUT_DIR, f"interpolation_{i + 1:02d}_{prediction.id}.vtp")
       prediction.download(output_path)
       print(f"Saved geometry to {output_path}")

A linear interpolation creates smooth transitions between two existing designs and blends their
features.

.. tip::

   An interpolation is also a good check of a GeomAI model: the intermediate shapes should change
   gradually, without abrupt jumps or garbled geometries. If the path doesn't look as expected, the
   training data probably has too few geometries between the two endpoints. For how to fix it, see
   :doc:`/user-guide/geomai-models/troubleshoot-a-model`.

Get the latent vectors of the two geometries
--------------------------------------------

``workspace.get_latent_parameters()`` returns a dictionary that maps the name of each training
geometry to its latent vector. In the script, these lines get the two vectors and stop with a
``ValueError`` if a name isn't in the training data:

.. code-block:: python

   latent_dict = workspace.get_latent_parameters()

   for name in (GEOM_A_NAME, GEOM_B_NAME):
       if name not in latent_dict:
           raise ValueError(f"Geometry '{name}' not found. Available: {list(latent_dict)}")

   vec_a = latent_dict[GEOM_A_NAME]
   vec_b = latent_dict[GEOM_B_NAME]

To interpolate in a reduced :term:`latent space`, pass ``n`` to ``get_latent_parameters()``. For
more information, see :doc:`/user-guide/geomai-models/work-with-a-reduced-latent-space`.

Mix the latent vectors
----------------------

Mix the two latent vectors with a factor ``alpha`` from 0.0 (first geometry) to 1.0 (second
geometry): ``(1 - alpha) * x + alpha * y`` for each latent parameter. The function
``interpolate_latents()`` of the script does this:

.. code-block:: python

   def interpolate_latents(vec1, vec2, alpha):
       """Linear interpolation between two latent vectors (alpha 0.0 = vec1, 1.0 = vec2)."""
       return [(1 - alpha) * x + alpha * y for x, y in zip(vec1, vec2)]

Generate a geometry for each mix
--------------------------------

Run one prediction for each value of ``alpha`` with
:meth:`geomai_client.predictions.run()<ansys.simai.core.data.geomai.predictions.GeomAIPredictionDirectory.run>`.
The script uses ``NUM_STEPS + 1`` values, from ``0 / NUM_STEPS`` to ``NUM_STEPS / NUM_STEPS``. In a
GeomAI model, a prediction generates a geometry.

.. code-block:: python

   predictions = []
   for i in range(NUM_STEPS + 1):
       latent_params = interpolate_latents(vec_a, vec_b, i / NUM_STEPS)
       config = GeomAIPredictionConfiguration(latent_params=latent_params)
       predictions.append(geomai_client.predictions.run(config, workspace))

Download the generated geometries
---------------------------------

Wait for each prediction, then download its geometry. ``wait()`` returns ``False`` when the timeout
is reached and raises :class:`~ansys.simai.core.errors.ProcessingError` when the prediction
fails. For more information, see :doc:`/user-guide/common-tasks/work-asynchronously`.

.. code-block:: python

   os.makedirs(OUTPUT_DIR, exist_ok=True)
   for i, prediction in enumerate(predictions):
       try:
           if not prediction.wait(timeout=600):
               print(f"Prediction {i + 1} timed out.")
               continue
       except ProcessingError:
           print(f"Prediction {i + 1} failed: {prediction.failure_reason}")
           continue
       output_path = os.path.join(OUTPUT_DIR, f"interpolation_{i + 1:02d}_{prediction.id}.vtp")
       prediction.download(output_path)
       print(f"Saved geometry to {output_path}")

Expected result when you run the script
---------------------------------------

The script creates the ``interpolations`` folder and prints one line for each of the 11 geometries:

.. code-block:: text

   Saved geometry to interpolations/interpolation_01_<prediction_id>.vtp
   ...
   Saved geometry to interpolations/interpolation_11_<prediction_id>.vtp

The files follow the path from the first geometry to the second. A prediction that
times out or fails prints ``Prediction <number> timed out.`` or ``Prediction <number> failed:``
with the failure reason instead.

Errors when you interpolate between geometries
----------------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - Exception
     - Cause
     - Fix
   * - ``ValueError``
     - The script raises it when a geometry name isn't in the training data of the GeomAI model.
     - Use a name from the list that the message prints.
   * - :class:`~ansys.simai.core.errors.ProcessingError`
     - The generation of a geometry failed.
     - Read ``failure_reason`` on the failed prediction.
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - ``n`` is larger than the number of latent parameters of the GeomAI model.
     - Use a lower value of ``n``. See
       :doc:`/user-guide/geomai-models/work-with-a-reduced-latent-space`.
   * - :class:`~ansys.simai.core.errors.NotFoundError`
     - No workspace has the requested name.
     - Check the name with ``geomai_client.workspaces.list()``.

More about how to interpolate between geometries
------------------------------------------------

- :doc:`/user-guide/geomai-models/project-a-geometry`
- :doc:`/user-guide/geomai-models/generate-geometries`
- :doc:`/user-guide/geomai-models/work-with-a-reduced-latent-space`
- :ref:`ref_interpolate_geometries`
- :class:`~ansys.simai.core.data.geomai.predictions.GeomAIPredictionDirectory`
- :class:`~ansys.simai.core.data.geomai.workspaces.GeomAIWorkspace`
