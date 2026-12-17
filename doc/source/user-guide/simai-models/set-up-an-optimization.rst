:description: Set up a non-parametric optimization of a SimAI model design: the requirements, the baseline geometry, the bounding boxes, the maximum displacement, the objective, the scalars, the number of iterations, and the offline token.

.. _simai_models_set_up_an_optimization:

Set up an optimization with a SimAI model
=========================================

**Applies to:** SimAI models

Define the parameters that a non-parametric optimization needs before you run it with
:meth:`OptimizationDirectory.run_non_parametric() <ansys.simai.core.data.optimizations.OptimizationDirectory.run_non_parametric>`.
For the concepts and the workflow, see :doc:`/user-guide/simai-models/optimization-overview`. To
run the optimization, see :doc:`/user-guide/simai-models/optimize-a-design`.

Script to set up an optimization with a SimAI model
---------------------------------------------------

This script gets the workspace and the baseline geometry, generates an offline token, and defines
the parameters of an optimization of 10 iterations that maximizes one global coefficient inside
one bounding box. Replace the names, the bounding box, the maximum displacement, and the scalars
with values that fit your geometry and your SimAI model.

.. code-block:: python

   import ansys.simai.core as asc

   simai_client = asc.SimAIClient(organization="<your_organization>")

   # Get the workspace and the baseline geometry
   workspace = simai_client.workspaces.get(name="<your_workspace_name>")
   geometry = simai_client.geometries.get(name="<your_geometry_name>.vtp", workspace=workspace)

   # Define the bounding boxes
   bounding_boxes = [[-0.07, 0.15, -0.06, 0.12, -0.09, 0.15]]

   # Set the maximum displacement
   max_displacement = [0.01]

   # Define the global coefficient to optimize
   gc_to_optimize = ["<your_global_coefficient_name>"]

   # Set the scalars
   scalars = {"<your_scalar_name>": 10.5}

   # Set the number of iterations
   n_iters = 10

   # Provide an offline token (opens a browser login prompt)
   offline_token = simai_client.me.generate_offline_token()

   print(f"Baseline geometry: {geometry.name}, workspace: {workspace.name}")

Before running an optimization
------------------------------

Running a non-parametric optimization requires a production SimAI model and a :term:`workspace`
to work on. To get them:

#. Prepare the training data. See :doc:`/user-guide/simai-models/prepare-training-data`.
#. Upload the training data. See :doc:`/user-guide/simai-models/upload-training-data`.
#. Configure the SimAI model. Its model configuration must define the :term:`global coefficient`
   to optimize, computed from surface fields. See
   :doc:`/user-guide/simai-models/configure-a-model`.
#. Build the SimAI model in production mode. The build creates the workspace. See
   :doc:`/user-guide/simai-models/build-a-model`.

Set the required parameters
---------------------------

These parameters are always required:

- The baseline geometry.
- The bounding boxes.
- The number of iterations.
- The global coefficient to optimize.

For a server-side optimization, you also need a maximum displacement and an offline token. The
``scalars`` parameter is optional. For the other optional parameters, see
:doc:`/user-guide/simai-models/fine-tune-an-optimization`.

Choose the baseline geometry
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The baseline geometry (``geometry`` parameter) is the geometry that the optimization deforms.
Choose a geometry that is representative of your training data, so that the optimization produces
relevant results. It must be a geometry of the workspace that has been used to build the SimAI
model.

The accepted geometry formats are ``vtp``, ``stl``, ``zip``, and ``cgns``. Upload the geometry to
your workspace with ``simai_client.geometries.upload()`` and wait until Ansys SimAI has processed
it:

.. code-block:: python

   geometry = simai_client.geometries.upload(
       ("<path_to_your_geometry>.vtp", "<your_geometry_name>.vtp"),
       workspace=workspace,
   )
   geometry.wait()

If the geometry is already in the workspace, get it:

.. code-block:: python

   geometry = simai_client.geometries.get(name="<your_geometry_name>.vtp", workspace=workspace)

.. tip::

   If the optimization shows no improvement after several runs, try another geometry of the
   training data as the baseline. Make sure the geometry is clean and of high quality: mesh errors
   can harm the optimization.

Define the bounding boxes
~~~~~~~~~~~~~~~~~~~~~~~~~

Bounding boxes (``bounding_boxes`` parameter) define the regions where deformations can happen.
Each box is a list of six numbers, ``[xmin, xmax, ymin, ymax, zmin, zmax]``, in the coordinates
of the geometry, with each minimum less than its maximum. You can get them from any CAD tool.

.. code-block:: python

   bounding_boxes = [[-0.07, 0.15, -0.06, 0.12, -0.09, 0.15]]

Start with boxes that cover the areas most likely to improve the performance. If the results
don't improve, make the boxes larger for more flexibility, or add boxes for finer control.

.. tip::

   Avoid boxes that are too large: they can lead to unrealistic or unstable deformations that make
   no physical sense.

Examples of bounding boxes:

.. list-table::

   * - .. image:: /_static/bounding_boxes_view_0.png
          :alt: Bounding boxes of Ansys SUV (front view)
     - .. image:: /_static/bounding_boxes_view_1.png
          :alt: Bounding boxes of Ansys SUV (back view)
   * - .. image:: /_static/bounding_boxes_view_3.png
          :alt: Bounding boxes of Ansys SUV (top view)
     - .. image:: /_static/bounding_boxes_view_2.png
          :alt: Bounding boxes of Ansys SUV (side view)

Set the maximum displacement
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``max_displacement`` parameter limits the deformation in each bounding box. It's required for
a server-side optimization and optional for a legacy one. It's computed from the baseline
geometry and applies to the whole optimization.

Pass one value per bounding box, in the same order as the bounding boxes. The example
below has one bounding box, so ``max_displacement`` has one value:

.. code-block:: python

   bounding_boxes = [[-0.07, 0.15, -0.06, 0.12, -0.09, 0.15]]
   max_displacement = [0.01]

The values use the unit of the geometry coordinates.

For example, if the bounding box is 2 meters long, give the maximum displacement in meters too.

A value that is too high leads to an error that gives the maximum possible value for the
optimization parameters. A value that is too low can restrict the optimization too much.

.. tip::

   Limit the displacement to a small percentage of the characteristic length of the geometry in
   each bounding box, so that the optimized geometry stays physically realistic.

Define the global coefficient to optimize
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The objective of the optimization is carried by one :term:`global coefficient`: the one you want
to minimize or maximize. Define its name in a list of one item, then pass the list to the
``maximize`` parameter, or to the ``minimize`` parameter. The two parameters are mutually
exclusive. The global coefficient must exist in the model configuration of the SimAI model and
must be computed from surface fields. Choose the most relevant performance indicator, for example
a drag to minimize or a lift to maximize.

.. code-block:: python

   gc_to_optimize = ["<your_global_coefficient_name>"]

Set the scalars
~~~~~~~~~~~~~~~

The ``scalars`` parameter sets the :term:`scalars <scalar>` at which the optimization runs. They
must be scalars of the SimAI model of the workspace, listed in
``workspace.model_manifest.scalars``.

.. code-block:: python

   scalars = {"<your_scalar_name>": 10.5}

.. note::

   Changing the scalars often between runs makes the results inconsistent and less reliable.
   Change them only when you need to.

Set the number of iterations
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``n_iters`` parameter sets the number of :term:`iterations <iteration>` of one optimization
run, and the number of deformed geometries uploaded to the workspace. It must be a strictly
positive integer.

.. code-block:: python

   n_iters = 10

Five iterations are usually enough for quick tests. If the convergence is slow or the optimum
stays unstable, use 100 iterations or more. Before you commit to long runs, check the convergence
trend to make sure the extra iterations are worth their computation time.

.. _provide_an_offline_token:

Provide an offline token
~~~~~~~~~~~~~~~~~~~~~~~~

A server-side optimization uploads the geometry of the current step to your workspace at each
iteration. To authenticate on your behalf during this process, the server needs an offline token
(``offline_token`` parameter).

Generate the token with ``simai_client.me.generate_offline_token()``. This call needs a manual
action from you: a browser login prompt. The token expires, and you can generate as many tokens
as you need.

.. TODO: confirm the offline token lifetime with the product team.

.. code-block:: python

   # Opens a browser login prompt
   offline_token = simai_client.me.generate_offline_token()

If you pass no ``offline_token`` and the client configuration defines none, a server-side
optimization raises :class:`~ansys.simai.core.errors.InvalidArguments`. A legacy optimization
doesn't use the token. For more information on tokens, see :ref:`current_user`.

Expected result when you run the script
---------------------------------------

It prints the name of the baseline geometry and of the workspace. The browser opens a login
prompt for the offline token.

Errors when you set up an optimization with a SimAI model
---------------------------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 40 35

   * - Exception
     - Cause
     - Fix
   * - :class:`~ansys.simai.core.errors.NotFoundError`
     - No workspace or geometry has this name.
     - Check the names.

The parameters are validated when you run the optimization. For the errors they raise, see
:doc:`/user-guide/simai-models/optimize-a-design`.

More about how to set up an optimization with a SimAI model
-----------------------------------------------------------

- :doc:`/user-guide/simai-models/optimization-overview`
- :doc:`/user-guide/simai-models/optimize-a-design`
- :doc:`/user-guide/simai-models/fine-tune-an-optimization`
- :ref:`ref_non_parametric_optimization`
