:description: Project an existing geometry onto the latent space of a GeomAI model to get its latent parameters, reuse an existing projection, and generate the geometry again.

.. _geomai_models_project_a_geometry:

Project a geometry onto the latent space
========================================

**Applies to:** GeomAI models

A :term:`projection` finds the :term:`latent parameters <latent parameter>` that represent an
existing geometry in the :term:`latent space` of a trained GeomAI model. The geometry doesn't need
to be part of the training data. Upload it, then project it with
:meth:`geomai_client.projections.run()<ansys.simai.core.data.geomai.projections.GeomAIProjectionDirectory.run>`.

Before you project a geometry
-----------------------------

Projecting requires a built GeomAI model and a geometry file. To get them:

#. Build a GeomAI model. The build creates the workspace. See
   :doc:`/user-guide/geomai-models/build-a-model`.
#. Prepare the geometry file. It must meet the same requirements as training data. See
   :ref:`geometry_requirements`.

Script to project a geometry onto the latent space
--------------------------------------------------

This script uploads a geometry, projects it onto the GeomAI model of a workspace, and generates the
geometry again from its latent parameters.

.. code-block:: python

   import ansys.simai.core as asc
   from ansys.simai.core.data.geomai.predictions import GeomAIPredictionConfiguration
   from ansys.simai.core.errors import ProcessingError

   simai_client = asc.SimAIClient(organization="<your_organization>")
   geomai_client = simai_client.geomai

   workspace = geomai_client.workspaces.get(name="<your_workspace_name>")

   try:
       # Upload the geometry
       geometry = geomai_client.geometries.upload("<path_to_your_geometry>.vtp")
       geometry.wait()

       # Project the geometry onto the latent space
       projection = geomai_client.projections.run(geometry, workspace)
       projection.wait()
       latent_parameters = projection.get_latent_parameters()
       print(f"Retrieved {len(latent_parameters)} latent parameters")

       # Generate the geometry again from its latent parameters
       config = GeomAIPredictionConfiguration(latent_params=latent_parameters)
       prediction = geomai_client.predictions.run(config, workspace)
       prediction.wait()
       prediction.download(f"reconstructed_{prediction.id}.vtp")
       print(f"Saved reconstructed geometry to reconstructed_{prediction.id}.vtp")
   except ProcessingError as error:
       print(f"Processing failed: {error}")

Upload the geometry
-------------------

Upload the geometry with
:meth:`geomai_client.geometries.upload()<ansys.simai.core.data.geomai.geometries.GeomAIGeometryDirectory.upload>`
and wait for its processing. If the geometry is invalid, its processing fails and Ansys SimAI marks
it as invalid. For the requirements, see :ref:`geometry_requirements`.

.. code-block:: python

   geometry = geomai_client.geometries.upload("<path_to_your_geometry>.vtp")
   geometry.wait()

To reuse a geometry that you already uploaded, get it by name:

.. code-block:: python

   geometry = geomai_client.geometries.get(name="<your_geometry_name>")

Run the projection
------------------

Run the projection with ``geomai_client.projections.run(geometry, workspace)``, or with
:meth:`geometry.run_projection(workspace)<ansys.simai.core.data.geomai.geometries.GeomAIGeometry.run_projection>`.
If you don't pass ``workspace``, the projection uses the current workspace of the client.

.. code-block:: python

   projection = geomai_client.projections.run(geometry, workspace)
   projection.wait()

Read the latent parameters
--------------------------

Call
:meth:`projection.get_latent_parameters()<ansys.simai.core.data.geomai.projections.GeomAIProjection.get_latent_parameters>`
once the projection has finished. Latent parameters are ordered by importance, and the method
returns all of them.

.. code-block:: python

   latent_parameters = projection.get_latent_parameters()
   print(f"Retrieved {len(latent_parameters)} latent parameters")

.. note::

   The method returns ``None`` until the projection has finished successfully, and when it fails.

To get only the first ``n`` latent parameters, pass ``n``. For more information, see
:doc:`/user-guide/geomai-models/work-with-a-reduced-latent-space`.

Generate the geometry again
---------------------------

To check how well the latent parameters represent the geometry, generate it again from them. In a
GeomAI model, a prediction generates a geometry. In the script, these lines run the prediction and
download the reconstructed geometry:

.. code-block:: python

   config = GeomAIPredictionConfiguration(latent_params=latent_parameters)
   prediction = geomai_client.predictions.run(config, workspace)
   prediction.wait()
   prediction.download(f"reconstructed_{prediction.id}.vtp")

For more about ``wait()`` and ``ProcessingError``, see
:doc:`/user-guide/common-tasks/work-asynchronously`.

Reuse an existing projection
----------------------------

A projection exists for each geometry and GeomAI model. If the geometry is already projected onto
the GeomAI model of the workspace, ``projections.run()`` returns the existing projection without
computing it again.

To look up a projection without starting a computation, call
:meth:`geometry.get_projection(workspace)<ansys.simai.core.data.geomai.geometries.GeomAIGeometry.get_projection>`.
It returns ``None`` if the geometry isn't projected onto the GeomAI model of this workspace yet.
The variables ``geometry`` and ``workspace`` come from the script at the start of the page:

.. code-block:: python

   existing_projection = geometry.get_projection(workspace)
   if existing_projection is None:
       print("Geometry has not yet been projected onto this workspace's model.")

To list all projections of a workspace, use
:meth:`workspace.list_projections()<ansys.simai.core.data.geomai.workspaces.GeomAIWorkspace.list_projections>`
or ``geomai_client.projections.list(workspace=workspace)``.

Expected result when you run the script
---------------------------------------

The script prints the number of latent parameters and the path of the reconstructed geometry:

.. code-block:: text

   Retrieved 512 latent parameters
   Saved reconstructed geometry to reconstructed_<prediction_id>.vtp

The number of latent parameters depends on the GeomAI model.

Errors when you project a geometry
----------------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - Exception
     - Cause
     - Fix
   * - :class:`~ansys.simai.core.errors.ProcessingError`
     - The processing of the geometry, the projection, or the prediction failed, for example
       because the geometry is invalid.
     - Read ``failure_reason`` on the failed object. Check the geometry against
       :ref:`geometry_requirements`.
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - The file extension isn't ``.vtp`` or ``.stl``. The upload checks it before it sends the
       file.
     - Use a ``.vtp`` or ``.stl`` file.
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - ``n`` is larger than the number of latent parameters of the GeomAI model.
     - Use a lower value of ``n``. See
       :doc:`/user-guide/geomai-models/work-with-a-reduced-latent-space`.
   * - ``AttributeError``
     - The file name has no extension.
     - Pass a file name with an extension.
   * - :class:`~ansys.simai.core.errors.NotFoundError`
     - No workspace or geometry has the requested name.
     - Check the name with ``geomai_client.workspaces.list()`` or ``geomai_client.geometries.list()``.

More about how to project a geometry
------------------------------------

- :doc:`/user-guide/geomai-models/interpolate-geometries`
- :doc:`/user-guide/geomai-models/generate-geometries`
- :doc:`/user-guide/geomai-models/work-with-a-reduced-latent-space`
- :ref:`ref_project_geometries`
- :doc:`/api_reference/geomai/projections`
- :class:`~ansys.simai.core.data.geomai.geometries.GeomAIGeometryDirectory`
