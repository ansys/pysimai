:description: Work with a reduced latent space of a GeomAI model: choose how many latent dimensions to keep, get the first latent parameters of the training geometries, and generate geometries from them.

.. _geomai_models_reduced_latent_space:

.. _reduced_latent_space_geomai:

Work with a reduced latent space
================================

**Applies to:** GeomAI models

A GeomAI model orders its :term:`latent dimensions <latent dimension>` by importance. The first
dimensions capture the largest sources of variation in the training data, and later dimensions
capture finer and finer details. A reduced latent space keeps the first ``n`` dimensions only.
You can often work with it for exploration and interpolation.

Before you work with a reduced latent space
-------------------------------------------

You need a built GeomAI model and its :term:`workspace`. The build creates the workspace. See
:doc:`/user-guide/geomai-models/build-a-model`. To find the name of the workspace, list the
workspaces. See :doc:`/user-guide/common-tasks/manage-resources`.

Script to work with a reduced latent space
------------------------------------------

This script gets the 10 most important latent parameters of the training geometries, generates a
geometry from the first latent vector, and downloads it.

.. code-block:: python

   import ansys.simai.core as asc
   from ansys.simai.core.data.geomai.predictions import GeomAIPredictionConfiguration

   simai_client = asc.SimAIClient(organization="<your_organization>")
   geomai_client = simai_client.geomai

   workspace = geomai_client.workspaces.get(name="<your_workspace_name>")

   # Get only the 10 most important latent parameters
   reduced = workspace.get_latent_parameters(n=10)
   if not reduced:
       raise SystemExit("The workspace has no latent parameters.")

   # Generate a geometry from a reduced latent vector
   latent_params = next(iter(reduced.values()))
   config = GeomAIPredictionConfiguration(latent_params=latent_params)
   prediction = geomai_client.predictions.run(config, workspace)

   # Download the generated geometry
   prediction.download("<your_output_file>.vtp")
   print("Saved the geometry")

Choose the number of dimensions
-------------------------------

To choose how many dimensions to keep, read the Parameter Importance section of the
:term:`Model Evaluation Report`. If the first 10 latent parameters account for most of the
variance, ``n=10`` gives a compact space with little loss of geometric fidelity. For more
information, see :doc:`/user-guide/geomai-models/evaluate-a-model`.

Get the reduced latent parameters
---------------------------------

The ``n`` argument of ``workspace.get_latent_parameters()`` truncates each latent vector to its
first ``n`` values. ``n`` must not exceed the :term:`number of latent parameters` of the GeomAI
model. Without ``n``, the method returns the full latent vectors. In the script, this line gets
the reduced ones:

.. code-block:: python

   # All latent parameters
   full = workspace.get_latent_parameters()

   # Only the 10 most important latent parameters
   reduced = workspace.get_latent_parameters(n=10)

The method returns a dictionary that maps each training geometry name to its latent vector. To
get the reduced latent parameters of a projected geometry, see
:doc:`/user-guide/geomai-models/project-a-geometry`.

Generate a geometry from a reduced latent vector
------------------------------------------------

Pass a reduced latent vector directly to
:class:`~ansys.simai.core.data.geomai.predictions.GeomAIPredictionConfiguration`. The number of
floats can be less than or equal to the number of latent parameters of the GeomAI model. In the
script, these lines generate the geometry:

.. code-block:: python

   latent_params = next(iter(reduced.values()))
   config = GeomAIPredictionConfiguration(latent_params=latent_params)
   prediction = geomai_client.predictions.run(config, workspace)

.. note::

   A reduced latent vector loses the information of the removed dimensions. Geometries generated
   from a reduced space are close approximations of the originals, not exact copies. The fewer
   dimensions you keep, the coarser the approximation.

For how to download and set the resolution of the geometry, see
:doc:`/user-guide/geomai-models/generate-geometries`.

Expected result when you run the script
---------------------------------------

The script writes the generated geometry to ``<your_output_file>.vtp`` and prints:

.. code-block:: text

   Saved the geometry

Errors when you work with a reduced latent space
------------------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - Exception
     - Cause
     - Fix
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - ``n`` is larger than the number of latent parameters used to build the GeomAI model.
     - Use a smaller ``n``.
   * - :class:`~ansys.simai.core.errors.ProcessingError`
     - The prediction failed.
     - Read ``prediction.failure_reason``.

Go further: use the latent parameters in an optimization
--------------------------------------------------------

You can use a GeomAI model in an optimization workflow outside PySimAI, for example with Ansys
optiSLang, with the latent parameters as design variables. PySimAI has no optimization function
for GeomAI models. A reduced latent space lowers the number of design variables, which can make
the optimization converge faster, but it keeps less geometric detail. Use the Parameter
Importance section of the :term:`Model Evaluation Report` to choose how many dimensions to keep.

To start from an existing design, project it onto the latent space first. See
:doc:`/user-guide/geomai-models/project-a-geometry`.

More about how to work with a reduced latent space
--------------------------------------------------

- :doc:`/user-guide/geomai-models/generate-geometries`
- :doc:`/user-guide/geomai-models/evaluate-a-model`
- :doc:`/user-guide/geomai-models/interpolate-geometries`
- :meth:`~ansys.simai.core.data.geomai.workspaces.GeomAIWorkspace.get_latent_parameters`
