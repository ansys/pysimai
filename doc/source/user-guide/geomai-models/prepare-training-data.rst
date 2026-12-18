:description: Check that your geometries meet the requirements for GeomAI model training data and decide how many geometries you need.

.. _data_preparation_geomai:

.. _geomai_models_prepare_training_data:

Prepare training data for a GeomAI model
========================================

**Applies to:** GeomAI models

Before you upload geometries as :term:`training data` for a GeomAI model, check that each file
meets the geometry requirements and that the set of geometries covers the :term:`design space` you
want to explore.

Training data as the design language
------------------------------------

The training data you provide defines the design space where the GeomAI model operates. The
GeomAI model learns a compressed representation of your geometries and generates new ones that
share the same design language. As a result:

- If you only provide square-looking shapes, the GeomAI model doesn't generate circles.
- If you only provide two geometries, the GeomAI model can only interpolate between them, without
  learning specific geometric features.
- The more diverse and representative your training data, the richer the :term:`latent space` and
  the more meaningful the generated geometries.

.. note::

   A GeomAI model also captures implicit constraints from your training data. For example, if all
   your geometries share a common plane or feature, the GeomAI model learns that feature and
   reproduces it in every generated geometry.

.. _geometry_requirements:

Geometry requirements
---------------------

Each geometry used as training data must meet these requirements:

- File format: ``.vtp`` or ``.stl``.
- Watertight: the geometry forms a closed surface with no holes or gaps, that is, no open or
  boundary edges.
- Manifold: every edge is connected to exactly two faces, and each vertex has a well-defined,
  continuous neighborhood without branching or overlaps.
- No self-penetration: no part of the surface passes through another part of the same object.

.. warning::

   PySimAI doesn't check these requirements before the upload. If a geometry doesn't meet them,
   its processing fails after the upload and Ansys SimAI marks it as invalid.

Check a geometry with PyVista
-----------------------------

.. TODO: confirm that the documentation may name PyVista before publication.

This script uses `PyVista <https://docs.pyvista.org/>`_ to check locally that every ``.vtp`` and
``.stl`` file of a folder is watertight and manifold. It doesn't check self-penetration: check it
in your CAD or meshing tool. It doesn't connect to Ansys SimAI. Install PyVista with
``pip install pyvista``.

.. code-block:: python

   import os

   import pyvista as pv

   DATASET_PATH = "<path_to_your_geometry_folder>"

   for fname in sorted(os.listdir(DATASET_PATH)):
       if not fname.lower().endswith((".vtp", ".stl")):
           continue
       mesh = pv.read(os.path.join(DATASET_PATH, fname))
       # A watertight manifold mesh has no open edges and every edge is shared by exactly two faces.
       if mesh.is_manifold and mesh.n_open_edges == 0:
           print(f"{fname}: manifold and watertight")
       else:
           print(f"{fname}: fix holes, open edges, or non-manifold edges before upload")

To find the issues of a geometry, display it with its edges:

.. code-block:: python

   mesh = pv.read("<path_to_your_geometry>.vtp")
   mesh.plot(show_edges=True)

Fix common geometry issues
--------------------------

If a geometry isn't watertight or manifold, try these fixes:

- Open the geometry in a CAD tool such as Ansys SpaceClaim to find and fill holes, remove
  duplicate faces, or fix non-manifold edges.
- Fill small holes with the utilities of a mesh processing library such as PyVista or ``trimesh``.
- Export the geometry again from your CAD software as a clean, closed surface mesh.

Choose how many geometries to use as training data
--------------------------------------------------

A GeomAI model needs at least 2 geometries to train. The number of training geometries
determines what the GeomAI model can learn. These numbers are rough orders of magnitude, not
limits:

- Small set (about 2 to 10 geometries): the GeomAI model mostly interpolates between these shapes
  and doesn't learn general geometric features.
- Moderate set (around 30 geometries): the GeomAI model starts to capture patterns and variations,
  and the geometries that you generate become more interesting.
- Large set (more than 50 geometries): the GeomAI model can capture complex variations and fine
  details, which gives a richer design space.

In general, more geometries give a better GeomAI model. The build preset that fits your project
depends on both the number and the complexity of the geometries. For the details, see
:doc:`/user-guide/geomai-models/configure-a-model`.

More about how to prepare training data for a GeomAI model
----------------------------------------------------------

- :doc:`/user-guide/geomai-models/upload-training-data`
- :doc:`/user-guide/geomai-models/configure-a-model`
- :ref:`ref_create_project_upload_data`
