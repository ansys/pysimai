:description: Configure the build of a GeomAI model with GeomAIModelConfiguration: set the build preset, then fine-tune the number of epochs and the number of latent parameters, or reuse the last configuration of a project.

.. _model_setup_geomai:

.. _geomai_models_configure_a_model:

Configure a GeomAI model
========================

**Applies to:** GeomAI models

A :term:`model configuration` tells Ansys SimAI how to build a GeomAI model. In PySimAI, you create
it with a :class:`~ansys.simai.core.data.geomai.models.GeomAIModelConfiguration` object. One
parameter is required: the training duration. The other parameters are optional, and the defaults
suit most projects.

Script to configure a GeomAI model
----------------------------------

This script creates a configuration for a quick test build and prints it. To start the build, see
:doc:`/user-guide/geomai-models/build-a-model`.

.. code-block:: python

   from ansys.simai.core.data.geomai.models import GeomAIModelConfiguration

   # Set the build preset
   configuration = GeomAIModelConfiguration(build_preset="debug")
   print(configuration)

Set the training duration
-------------------------

The training duration is the only required part of the configuration. Set exactly one of these
parameters:

- ``build_preset``: a preset that sets the training duration from the number of geometries in
  the training data.
- ``nb_epochs``: the number of :term:`epochs <epoch>`. See :ref:`geomai_models_set_epochs`.

If you set both or neither, ``GeomAIModelConfiguration`` raises
:class:`~ansys.simai.core.errors.InvalidArguments`.

.. _geomai_models_build_preset:

Set the build preset
~~~~~~~~~~~~~~~~~~~~

The ``build_preset`` parameter sets the training duration. The duration grows with the number of
geometries in the training data:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - ``build_preset`` value
     - Training duration
   * - ``"debug"``
     - 4 minutes + 15 seconds per geometry
   * - ``"short"``
     - 45 minutes + 15 seconds per geometry
   * - ``"default"``
     - 3 hours + 15 seconds per geometry
   * - ``"long"``
     - 15 hours + 15 seconds per geometry

These values apply to GeomAI models only. SimAI models use other ``build_preset`` values: see
:doc:`/user-guide/simai-models/build-settings`.

Use ``"debug"`` to test your pipeline. A debug build uses a subset of four
:term:`training data points <training data point>` and one epoch, which reduces the runtime while
you check the processing workflow. A model built in debug mode isn't meant for production. For a
model that you want to use, choose ``"short"``, ``"default"``, or ``"long"``. ``"default"`` is the
usual starting point.

Choose the build preset
~~~~~~~~~~~~~~~~~~~~~~~

The training of a GeomAI model balances two objectives:

- Reconstruction: how well the model reproduces the training geometries.
- Interpolation: how well the model generates meaningful new geometries between known ones.

A model that reconstructs the training data perfectly can overfit and produce poor interpolations.
A model tuned for smooth interpolation might not reproduce every detail of the original
geometries. The build preset sets where the model falls between these two objectives.

Choose it from your use case and your training data:

- Design exploration: you want to generate many diverse geometries. Provide diverse training data
  and favor interpolation quality with the ``"default"`` build preset.
- Complex geometric features: your geometries have fine details or intricate shapes that the model
  must reproduce faithfully. Provide enough training data to represent those features and use a
  longer build preset to favor reconstruction quality.
- Small sets (2 to 10 geometries) focused on interpolation: use a lower build preset
  (``"short"``). Longer training on few geometries tends to overfit, which degrades interpolation
  quality.
- Moderate sets of simple geometries: use ``"short"`` or ``"default"``. Simple geometries, with a
  low polygon count, are easier to learn, and longer training might bring no benefit.
- Large sets or complex geometries: use ``"default"`` or ``"long"``. Complex geometries, with a
  high polygon count, need more training so that the model learns the geometric structure instead
  of approximating it.

A GeomAI model also captures implicit constraints from your training data: see
:ref:`data_preparation_geomai`. Some training data is easy to reconstruct, and even a ``"short"``
build preset gives good reconstruction. Training data of similar size but higher geometric
complexity might need a longer build preset so that the model captures the full geometry.

.. tip::

   If generated geometries are too smooth or lack detail, try a longer build preset. If you see
   void volumes or garbled shapes during interpolation, try a shorter one.

Fine-tune the configuration (optional)
--------------------------------------

The parameters in this part are optional. Without them, the model builds with the build preset
that you set and the default number of latent parameters.

.. _geomai_models_set_epochs:

Set the number of epochs
~~~~~~~~~~~~~~~~~~~~~~~~

The ``nb_epochs`` parameter sets the number of epochs, that is, the number of times the model
processes the whole training data during training. The minimum is 1. Use it instead of
``build_preset``:

.. code-block:: python

   configuration = GeomAIModelConfiguration(nb_epochs=100)

.. warning::

   ``nb_epochs`` is for experienced users. It allows finer tuning but requires prior knowledge of
   how the model behaves on your training data. Start with ``build_preset`` and switch to
   ``nb_epochs`` only when you need more tuning.

Adjust the number of epochs from the quality of the results:

- Poor reconstruction quality: increase the number of epochs to give the model more training.
- Void or garbled geometries during interpolation: decrease the number of epochs. The model might
  overfit the training data, which degrades interpolation quality.

.. note::

   Training has a maximum runtime of 72 hours. If the requested number of epochs leads to a longer
   training, Ansys SimAI might reduce the number of epochs, so the model can complete fewer epochs
   than requested. To compare the two values, read ``requested_nb_epochs`` and ``nb_epochs`` in the
   :class:`~ansys.simai.core.data.geomai.workspaces.GeomAIModelManifest` of the workspace. For
   more information, see :doc:`/user-guide/geomai-models/evaluate-a-model`.

Set the number of latent parameters
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``nb_latent_param`` parameter defines the :term:`latent dimension`, that is, the length of
the :term:`latent vector` that represents each geometry in the :term:`latent space`. Valid values
are between 2 and 1024. The default value is 512.

.. code-block:: python

   configuration = GeomAIModelConfiguration(build_preset="debug", nb_latent_param=256)

.. warning::

   Keep the default value of 512 unless your use case has specific constraints. A higher value lets
   the model encode more complex variations and fine geometric details, but raises the risk of
   overfitting, and the model might fail to generate new geometries correctly. A value that is too
   low can make geometries too coarse and degrade reconstruction.

Reuse the last configuration of a project
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The
:attr:`last_model_configuration<ansys.simai.core.data.geomai.projects.GeomAIProject.last_model_configuration>`
property of a project returns the last configuration used to build a model in that project, or
``None`` if the project has no model build yet. Pass it to ``geomai_client.models.build()`` to
build again with the same configuration, in the same project or in another one:

.. code-block:: python

   import ansys.simai.core as asc

   simai_client = asc.SimAIClient(organization="<your_organization>")
   geomai_client = simai_client.geomai

   project_a = geomai_client.projects.get(name="<your_project_name>")
   project_b = geomai_client.projects.get(name="<your_other_project_name>")

   configuration = project_a.last_model_configuration
   new_model = geomai_client.models.build(project_b, configuration)

Expected result when you configure a GeomAI model
-------------------------------------------------

The script prints the configuration:

.. code-block:: text

   nb_latent_param=512 build_preset='debug' nb_epochs=None

Errors when you configure a GeomAI model
----------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - Exception
     - Cause
     - Fix
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - Both ``build_preset`` and ``nb_epochs`` are set.
     - Set exactly one of them.
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - Neither ``build_preset`` nor ``nb_epochs`` is set.
     - Set exactly one of them.
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - ``build_preset`` isn't ``"debug"``, ``"short"``, ``"default"``, or ``"long"``.
     - Use one of the four values.
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - ``nb_epochs`` is lower than 1.
     - Set a number of epochs of 1 or more.
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - ``nb_latent_param`` is outside the range 2 to 1024.
     - Set a value from 2 to 1024.

More about how to configure a GeomAI model
------------------------------------------

- :doc:`/user-guide/geomai-models/build-a-model`
- :doc:`/user-guide/geomai-models/evaluate-a-model`
- :ref:`ref_build_model`
- :class:`~ansys.simai.core.data.geomai.models.GeomAIModelConfiguration`
- :class:`~ansys.simai.core.data.geomai.models.GeomAIModelDirectory`
