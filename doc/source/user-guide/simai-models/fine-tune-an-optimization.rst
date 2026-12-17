:description: Fine-tune a non-parametric optimization of a SimAI model design with its optional parameters: symmetries, detail level, and part morphing.

.. _configure_npo:

.. _simai_models_fine_tune_an_optimization:

Fine-tune a non-parametric optimization
=======================================

**Applies to:** SimAI models

All the parameters on this page are optional. Without them, the optimization still runs and
deforms the baseline geometry inside the bounding boxes. Use them to make the deformation
symmetrical, to set how fine it is, or to restrict it to some parts of the geometry. For the
required parameters, see :doc:`/user-guide/simai-models/set-up-an-optimization`. To run the
optimization, see :doc:`/user-guide/simai-models/optimize-a-design`.

Script to fine-tune a non-parametric optimization
-------------------------------------------------

This script adds the optional parameters to the call of ``run_non_parametric()``. Replace the
values with ones that fit your geometry and your SimAI model.

.. code-block:: python

   from ansys.simai.core.data.optimizations import OptimizationPartMorphingSchema

   optimization = simai_client.optimizations.run_non_parametric(
       geometry=geometry,
       bounding_boxes=bounding_boxes,
       max_displacement=max_displacement,
       maximize=gc_to_optimize,
       scalars=scalars,
       n_iters=n_iters,
       offline_token=offline_token,
       # Set the symmetries
       symmetries=["X"],
       # Set the detail level
       detail_level=4,
       # Restrict the deformation to some parts
       part_morphing=OptimizationPartMorphingSchema(part_ids=[1, 2], continuity_constraint=0.8),
   )

The variables come from the script in
:doc:`/user-guide/simai-models/set-up-an-optimization`.

Set the symmetries
------------------

Symmetry constraints reduce computational costs and keep the results physically consistent
when you want a symmetrical design. Symmetry is planar or axial, and the two parameters are
mutually exclusive:

- Planar symmetry (``symmetries`` parameter) mirrors the geometry across a plane normal to each
  given axis: ``"x"``, ``"y"``, or ``"z"``. Lowercase and uppercase both work. Use it for designs that
  are identical on both sides of a plane. For example, for a symmetry across the YZ plane, pass
  ``["X"]``. It applies to all the bounding boxes.
- Axial symmetry (``axial_symmetry`` parameter) makes the deformation equal around one axis:
  ``"x"``, ``"y"``, or ``"z"``. The center of each bounding box must be on this axis, and the
  mesh must be axially symmetrical in the bounding box. It applies to all the bounding boxes.

Set the detail level
--------------------

The ``detail_level`` parameter sets how much deformation can be applied to the geometry. It is an
integer from 1 to 10:

- Low values give coarse deformations with only rough shape changes.
- High values allow fine details and subtle local adjustments.

For a given ``detail_level``, the deformation refinement is the same whatever the size of the
bounding box. With several bounding boxes, each box gets the same amount of deformation.

.. warning::

   The total number of points to deform cannot be greater than 6x10⁷.

Depending on the baseline geometry and the bounding boxes, some values of ``detail_level``
cannot be reached. In those cases, the error gives the accepted range:

- If the value is too low:

  .. code-block:: text

      InputValueError: The size of box 'box_id' is too small for the chosen detail level.
      The minimum detail level is 'min_detail_level'.

- If the value is too high:

  .. code-block:: text

      InputValueError: The number of points to be deformed in the geometry ('nb_point') and
      this detail level ('current_detail_level') might lead to Out of Memory. The maximum detail level is 'max_detail_level'.

A legacy optimization ignores ``detail_level`` and shows a warning.

Restrict the deformation to some parts
--------------------------------------

The ``part_morphing`` parameter restricts the deformation to some parts of the geometry. Pass an
:class:`~ansys.simai.core.data.optimizations.OptimizationPartMorphingSchema` object or a
dictionary with the same keys:

- ``part_ids``: the IDs of the parts to deform, as a list of integers. They must match a cell
  field of the baseline geometry named exactly ``PartId``.
- ``continuity_constraint``: how much the continuity at the interface between deformed and
  non-deformed parts is enforced, from 0 to 1 included. At 0, the continuity is not constrained.
  At 1, the continuity enforcement is at its maximum.

.. code-block:: python

   from ansys.simai.core.data.optimizations import OptimizationPartMorphingSchema

   part_morphing = OptimizationPartMorphingSchema(part_ids=[1, 2], continuity_constraint=0.8)

.. note::

   A higher ``continuity_constraint`` reduces the overall deformation. To compensate, increase
   ``detail_level``.

.. warning::

   For a configuration of ``detail_level``, ``bounding_boxes``, and other parameters that passes
   validation, adding ``part_morphing`` can cause an out-of-memory error. If it happens, lower
   ``detail_level`` or simplify the bounding boxes.

A legacy optimization ignores ``part_morphing`` and shows a warning.

Expected result when you run the script
---------------------------------------

The optimization runs and returns its results as described in
:doc:`/user-guide/simai-models/optimize-a-design`, with the optional parameters applied.

Errors when you fine-tune a non-parametric optimization
-------------------------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 40 35

   * - Exception
     - Cause
     - Fix
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - Both ``symmetries`` and ``axial_symmetry`` are set, ``axial_symmetry`` is not ``"x"``,
       ``"y"``, or ``"z"``, or ``part_morphing`` is neither an
       ``OptimizationPartMorphingSchema`` object nor a dictionary.
     - Fix the parameter named in the message.

More about how to fine-tune a non-parametric optimization
---------------------------------------------------------

- :doc:`/user-guide/simai-models/optimization-overview`
- :doc:`/user-guide/simai-models/optimize-a-design`
- :ref:`ref_non_parametric_optimization`
- :class:`~ansys.simai.core.data.optimizations.OptimizationPartMorphingSchema`
