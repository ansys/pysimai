:description: Fix quality problems of a GeomAI model: poor reconstruction of training geometries, void or garbled geometries, lack of sharpness, disconnected parts, an interpolation that does not follow the expected path, and a model that does not improve after a new build.

.. _geomai_models_troubleshoot_a_model:

Troubleshoot the quality of a GeomAI model
==========================================

**Applies to:** GeomAI models

Use these steps when the :term:`Model Evaluation Report` or the geometries that a GeomAI model
generates show a quality problem. For how to download and read the report, see
:doc:`/user-guide/geomai-models/evaluate-a-model`.

Fix poor reconstruction
-----------------------

If the training geometries aren't correctly reconstructed:

#. Find the flagged geometries: open the Model Evaluation Report and check which geometries the
   chamfer distance thresholds flag.
#. Read the histogram: if the poorly reconstructed geometries are outliers, investigate them one
   by one. See :ref:`geomai_remove_outliers`. If the whole distribution is shifted high, the
   GeomAI model needs more training.
#. Check the mesh: the flagged training geometries must be watertight, manifold, and free of
   self-penetration. See :ref:`geometry_requirements`.
#. Check the resolution: if the mesh quality isn't the issue, generate the geometries again with
   a higher resolution. See :ref:`geomai_increase_resolution`.
#. Choose a longer build preset: if neither the mesh quality nor the resolution is the issue, use
   a longer :term:`build preset of a GeomAI model` so that the model favors reconstruction. See
   :doc:`/user-guide/geomai-models/configure-a-model`.

Fix void or garbled geometries
------------------------------

If generated geometries are void or garbled:

- Stay close to known :term:`latent parameters <latent parameter>`: use the
  :meth:`sample()<ansys.simai.core.data.geomai.predictions.GeomAIPredictionDirectory.sample>`
  method, or interpolate between training geometries, instead of choosing arbitrary latent
  parameters. ``sample()`` is a beta method: see
  :doc:`/user-guide/geomai-models/generate-geometries`. For an interpolation, see
  :doc:`/user-guide/geomai-models/interpolate-geometries`.
- Keep your own latent parameters in range: if you set latent parameters yourself, keep all values
  within the approximate range of the latent parameters of your training data, which
  ``workspace.get_latent_parameters()`` returns. Values far outside this range fall outside the
  region that the GeomAI model learned.
- Reduce the training: if void geometries appear even with ``sample()``, the GeomAI model might have
  overfit. Try a shorter build preset or fewer epochs.

.. _geomai_increase_resolution:

Fix a lack of sharpness or disconnected parts
---------------------------------------------

- Increase the resolution: raise the ``resolution`` parameter when you generate geometries. The
  automatic resolution can be too low for geometries with fine details or sharp edges. Try
  ``(300, 300, 300)`` or higher. See :ref:`ref_geomai_resolution_section`.
- Check the resolution first for disconnected parts: parts that disconnect unexpectedly often come
  from a resolution that is too low, rather than from the quality of the GeomAI model.

Fix an interpolation that doesn't follow the expected path
----------------------------------------------------------

A GeomAI model interpolates meaningfully only within the region that it learned. A poor path
between two geometries usually means that the training data has too few geometries in that area of
the :term:`design space`.

#. Add geometries: add intermediate geometries between the two endpoints to the training data. They
   give the GeomAI model anchor points for the interpolation path.
#. Build again: build the GeomAI model again with the new training data. See
   :doc:`/user-guide/geomai-models/build-a-model`.

Fix a model that doesn't improve after a new build
--------------------------------------------------

- Check the diversity of the training data: very similar geometries limit what the GeomAI model
  can learn, whatever the training duration. Add more varied shapes.
- Compare equal builds: compare GeomAI models built with the same build preset. A ``short`` build
  and a ``default`` build give different results.
- Remove persistent outliers: see the following section.

.. _geomai_remove_outliers:

Remove outliers from the training data
--------------------------------------

A geometry that the report flags in every build, or that is valid but structurally very different
from the rest of the training data, can pull the GeomAI model in conflicting directions. If the
geometry isn't critical to your use case, remove it from the training data. Check first whether
its shape belongs to the design space that you want to explore.

Outliers can also come from mesh quality issues, such as holes or non-manifold edges. See
:ref:`geometry_requirements`.

More about how to troubleshoot a GeomAI model
---------------------------------------------

- :doc:`/user-guide/geomai-models/evaluate-a-model`
- :doc:`/user-guide/geomai-models/configure-a-model`
- :doc:`/user-guide/geomai-models/generate-geometries`
- :doc:`/user-guide/geomai-models/interpolate-geometries`
- :doc:`/user-guide/geomai-models/prepare-training-data`
