:description: Run a non-parametric optimization on a baseline geometry with simai_client.optimizations.run_non_parametric, wait for it, read the generated geometries and objectives, and retrieve past optimizations.

.. _simai_models_optimize_a_design:

Optimize a design with a SimAI model
====================================

**Applies to:** SimAI models

Deform a baseline geometry to minimize or maximize a global coefficient with
:meth:`OptimizationDirectory.run_non_parametric() <ansys.simai.core.data.optimizations.OptimizationDirectory.run_non_parametric>`,
then read the generated geometries and their objective values. Before you run the optimization,
set it up: see :doc:`/user-guide/simai-models/set-up-an-optimization`. For the concepts and the
workflow, see :doc:`/user-guide/simai-models/optimization-overview`. To refine the result, see
:doc:`/user-guide/simai-models/fine-tune-an-optimization`.

Script to optimize a design with a SimAI model
----------------------------------------------

This script runs the non-parametric optimization that the script in
:doc:`/user-guide/simai-models/set-up-an-optimization` sets up, then prints the generated
geometries and objective values.

.. code-block:: python

   import ansys.simai.core as asc
   from ansys.simai.core.data.optimizations import Optimization
   from ansys.simai.core.errors import ProcessingError

   simai_client = asc.SimAIClient(organization="<your_organization>")

   # Parameters from "Set up an optimization with a SimAI model"
   workspace = simai_client.workspaces.get(name="<your_workspace_name>")
   geometry = simai_client.geometries.get(name="<your_geometry_name>.vtp", workspace=workspace)
   bounding_boxes = [[-0.07, 0.15, -0.06, 0.12, -0.09, 0.15]]
   max_displacement = [0.01]
   gc_to_optimize = ["<your_global_coefficient_name>"]
   scalars = {"<your_scalar_name>": 10.5}
   n_iters = 10
   offline_token = simai_client.me.generate_offline_token()

   # Run the optimization
   optimization = simai_client.optimizations.run_non_parametric(
       geometry=geometry,
       bounding_boxes=bounding_boxes,
       max_displacement=max_displacement,
       maximize=gc_to_optimize,
       scalars=scalars,
       n_iters=n_iters,
       offline_token=offline_token,
   )

   try:
       if isinstance(optimization, Optimization):
           # Server-side optimization: runs in the background
           optimization.wait()
           print(f"Optimization ID: {optimization.id}")
       else:
           # Legacy optimization: already finished
           print(f"Optimization ID: {optimization.optimization.id}")
       # Read the results of the optimization
       print(f"Generated geometries: {[geo.name for geo in optimization.list_geometries()]}")
       print(f"Objectives: {optimization.list_objectives()}")
   except ProcessingError as error:
       print(f"Optimization failed: {error}")

Run the optimization
--------------------

Call ``simai_client.optimizations.run_non_parametric()`` with the baseline geometry, as an object
or an ID, and the other parameters. The optimization runs in the workspace of the geometry.

``run_non_parametric()`` runs the optimization loop on the server when the SimAI model of the
workspace supports it. Otherwise, it falls back to a legacy loop that runs on the client. The
type of the returned object depends on this:

- A server-side optimization returns an
  :class:`~ansys.simai.core.data.optimizations.Optimization` object right away. Call
  ``wait()`` to block until it ends. ``wait()`` raises
  :class:`~ansys.simai.core.errors.ProcessingError` if the optimization fails.
- A legacy optimization returns a
  :class:`~ansys.simai.core.data.optimizations.LegacyOptimizationResult` object once it has
  finished. It has no ``wait()`` method. Its ID is in ``optimization.optimization.id``. It ignores
  the ``detail_level`` and ``part_morphing`` parameters and shows a warning. Its optional
  ``show_progress`` parameter prints a progress bar that updates at each iteration. To follow a
  server-side optimization, use ``wait()``.

In the script, this code runs the optimization, waits for a server-side optimization, and prints
the ID of either type:

.. code-block:: python

   optimization = simai_client.optimizations.run_non_parametric(
       geometry=geometry,
       bounding_boxes=bounding_boxes,
       max_displacement=max_displacement,
       maximize=gc_to_optimize,
       scalars=scalars,
       n_iters=n_iters,
       offline_token=offline_token,
   )

   if isinstance(optimization, Optimization):
       # Server-side optimization: runs in the background
       optimization.wait()
       print(f"Optimization ID: {optimization.id}")
   else:
       # Legacy optimization: already finished
       print(f"Optimization ID: {optimization.optimization.id}")

Read the results of the optimization
------------------------------------

Both result types have the same two methods:

- ``list_geometries()`` returns the :class:`~ansys.simai.core.data.geometries.Geometry`
  objects generated by the optimization, one per iteration, in the workspace.
- ``list_objectives()`` returns the objective values of the iterations.

The generated geometries are regular geometries of the workspace. Run predictions and
postprocessings on them to compare them with the baseline:

.. code-block:: python

   for generated in optimization.list_geometries():
       prediction = generated.run_prediction(scalars={"<your_scalar_name>": 10.5})

For more information, see :doc:`/user-guide/simai-models/run-predictions`.

Retrieve the results of a past optimization
-------------------------------------------

Server-side optimizations stay on Ansys SimAI. To read their results later, from another script
or session, get them by ID with
:meth:`OptimizationDirectory.get() <ansys.simai.core.data.optimizations.OptimizationDirectory.get>`,
or list the optimizations of a workspace with
:meth:`OptimizationDirectory.list() <ansys.simai.core.data.optimizations.OptimizationDirectory.list>`,
which takes the workspace ID:

.. code-block:: python

   import ansys.simai.core as asc

   simai_client = asc.SimAIClient(organization="<your_organization>")
   workspace = simai_client.workspaces.get(name="<your_workspace_name>")

   for past in simai_client.optimizations.list(workspace_id=workspace.id):
       print(past.id, past.is_ready)

   optimization = simai_client.optimizations.get(id="<your_optimization_id>")
   optimization.wait()
   print(optimization.list_objectives())
   print([geo.name for geo in optimization.list_geometries()])

Both methods return :class:`~ansys.simai.core.data.optimizations.Optimization` objects. If the
optimization is still running, ``wait()`` blocks until it ends. The ``iteration_results`` property
gives the raw results of each iteration. To delete an optimization, call
``simai_client.optimizations.delete(optimization)``.

Expected result when you run the script
---------------------------------------

It prints the ID of the optimization, the names of the generated geometries, and
the list of objective values, one per iteration.

Errors when you optimize a design with a SimAI model
----------------------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 40 35

   * - Exception
     - Cause
     - Fix
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - The message names the invalid parameter: missing offline token or ``max_displacement`` for
       a server-side optimization, ``max_displacement`` with a different number of items than
       ``bounding_boxes``, both or neither of ``minimize`` and ``maximize``, a bounding box that
       is not six numbers in increasing order, or ``n_iters`` that is not a positive integer.
     - Fix the parameter named in the message.
   * - :class:`~ansys.simai.core.errors.ProcessingError`
     - The server-side optimization failed.
     - Read the message, check the parameters, or try another baseline geometry.
   * - :class:`~ansys.simai.core.errors.NotFoundError`
     - No workspace, geometry, or optimization has this name or ID.
     - Check the name or the ID.

More about how to optimize a design with a SimAI model
------------------------------------------------------

- :doc:`/user-guide/simai-models/optimization-overview`
- :doc:`/user-guide/simai-models/set-up-an-optimization`
- :doc:`/user-guide/simai-models/fine-tune-an-optimization`
- :ref:`ref_non_parametric_optimization`
- :class:`~ansys.simai.core.data.optimizations.OptimizationDirectory`
- :class:`~ansys.simai.core.data.optimizations.Optimization`
