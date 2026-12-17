:description: Define the model configuration of a SimAI model in PySimAI (model inputs, model outputs, global coefficients, domain of analysis, and build setting), check global coefficient formulas, and reuse the last model configuration.

.. _simai_models_configure_a_model:

Configure a SimAI model
=======================

**Applies to:** SimAI models

Define what a SimAI model learns and how it is built with a
:class:`~ansys.simai.core.data.model_configuration.ModelConfiguration` object: its model inputs
(:class:`~ansys.simai.core.data.model_configuration.ModelInput`), model outputs
(:class:`~ansys.simai.core.data.model_configuration.ModelOutput`), global coefficients, domain of
analysis (:class:`~ansys.simai.core.data.model_configuration.DomainOfAnalysis`), and build setting.

Script to configure a SimAI model
---------------------------------

This script lists the variables of the reference sample, checks a global coefficient formula, and
creates a model configuration for a production build of up to 24 hours. Replace the variable
names and the domain of analysis values with the ones of your training data.

.. code-block:: python

   import ansys.simai.core as asc
   from ansys.simai.core.data.model_configuration import (
       DomainOfAnalysis,
       GlobalCoefficientDefinition,
       ModelConfiguration,
       ModelInput,
       ModelOutput,
       PostProcessInput,
   )

   simai_client = asc.SimAIClient(organization="<your_organization>")
   project = simai_client.projects.get(name="<your_project_name>")

   # Choose the model inputs and model outputs
   # Variables available in the reference sample of the project
   print(project.get_variables())

   model_input = ModelInput(surface=["<your_surface_input_variable>"], scalars=["<your_scalar_name>"])
   # Remove the volume variables if your training data has no volume file
   model_output = ModelOutput(
       surface=["<your_surface_output_variable>"],
       volume=["<your_volume_output_variable>"],
   )
   # Variables that the model does not learn but that global coefficients can use
   pp_input = PostProcessInput(surface=["<your_postprocessing_input_variable>"])

   # Check a global coefficient formula
   # Check the formula on the reference sample before you add it to the configuration
   value = project.process_gc_formula(
       "max(<your_surface_output_variable>)",
       bc=["<your_scalar_name>"],
       surface_variables=["<your_surface_output_variable>"],
       gc_location="cells",
   )
   print(f"Value on the reference sample: {value}")

   # Define the global coefficients
   global_coefficients = [
       GlobalCoefficientDefinition(
           formula="max(<your_surface_output_variable>)",
           name="<your_global_coefficient_name>",
           gc_location="cells",
       )
   ]

   # Set the domain of analysis
   doa = DomainOfAnalysis(
       length=("relative_to_min", 0.102, 1.219),
       width=("relative_to_min", 0.102, 1.219),
       height=("relative_to_min", 0.134, 1.61),
   )

   model_configuration = ModelConfiguration(
       project=project,
       # Choose the build setting
       build_preset="1_day",
       input=model_input,
       output=model_output,
       pp_input=pp_input,
       global_coefficients=global_coefficients,
       domain_of_analysis=doa,
   )
   print(model_configuration.build_preset)

Choose the model inputs and model outputs
-----------------------------------------

The variables that you can use to configure a SimAI model come from the reference sample of the
project, which is the training data point stored in ``project.sample``. List them with
:meth:`Project.get_variables() <ansys.simai.core.data.projects.Project.get_variables>`.

- :class:`~ansys.simai.core.data.model_configuration.ModelInput` takes the ``surface`` variables
  and the ``scalars`` that the SimAI model uses to predict its outputs. A model input must exist in
  every training data point and in every geometry you intend to predict on.
- :class:`~ansys.simai.core.data.model_configuration.ModelOutput` takes the ``surface`` and
  ``volume`` variables, and the ``scalars``, that the SimAI model learns to predict. Volume
  variables need a volume file in the training data.
- :class:`~ansys.simai.core.data.model_configuration.PostProcessInput` takes the ``surface``
  variables that the SimAI model does not learn but that you need for the computation of global
  coefficients, or for postprocessing that you perform outside the platform after a prediction.
  Pass it with the ``pp_input`` parameter of ``ModelConfiguration``.

.. code-block:: python

   from ansys.simai.core.data.model_configuration import PostProcessInput

   pp_input = PostProcessInput(surface=["<your_postprocessing_input_variable>"])

``ModelConfiguration`` checks the variables against the reference sample when you create it, and
raises :class:`~ansys.simai.core.errors.ProcessingError` if a variable does not exist there.

Define the global coefficients
------------------------------

A global coefficient is a single value computed for a whole design after a prediction, such as a
drag or a lift, from a formula. Define each one with a
:class:`~ansys.simai.core.data.model_configuration.GlobalCoefficientDefinition` object:

- ``formula``: the formula, for example ``"integral(Pressure)"`` or ``"max(Pressure)"``.
- ``name``: the name of the global coefficient. It cannot be the name of an output scalar.
- ``gc_location``: ``"cells"`` (default) or ``"points"``.

You can also pass a ``(formula, name)`` tuple, such as ``("max(Pressure)", "maxpress")``.
``ModelConfiguration`` computes each formula on the reference sample when you set the global
coefficients, so a project must be set first.

This example defines a global coefficient and sets it in a model configuration:

.. code-block:: python

   from ansys.simai.core.data.model_configuration import (
       GlobalCoefficientDefinition,
       ModelConfiguration,
   )

   global_coefficients = [
       GlobalCoefficientDefinition(
           formula="max(<your_surface_output_variable>)",
           name="<your_global_coefficient_name>",
           gc_location="cells",
       )
   ]

   # project, model_input, and model_output come from the script at the start of this page.
   # The formula variables must be model inputs, model outputs, or postprocessing inputs.
   model_configuration = ModelConfiguration(
       project=project,
       input=model_input,
       output=model_output,
       global_coefficients=global_coefficients,
   )

Check a global coefficient formula
----------------------------------

To test a formula before you put it in a model configuration, call
:meth:`Project.process_gc_formula() <ansys.simai.core.data.projects.Project.process_gc_formula>`.
The method checks and computes the formula on the reference sample, waits for the result, and
returns it as a float:

.. code-block:: python

   value = project.process_gc_formula(
       "integral(Pressure)",
       bc=["<your_scalar_name>"],
       surface_variables=["Pressure"],
       gc_location="points",
   )

- ``bc``: the names of the scalars that the formula can use.
- ``surface_variables``: the surface variables that the formula can use, in addition to
  ``Area``, ``Normals``, and ``Centroids``, which are always available by default in a global
  coefficient definition.
- ``gc_location``: ``"cells"`` (default) or ``"points"``.

The method raises :class:`~ansys.simai.core.errors.ProcessingError` if the project has no
reference sample or if the formula fails.

.. warning::

   ``process_gc_formula()`` does not check that the variables of the formula are model inputs,
   model outputs, or postprocessing inputs of your model configuration. ``ModelConfiguration``
   checks it when you set the global coefficients and when the model build starts, and raises
   :class:`~ansys.simai.core.errors.ProcessingError` otherwise. Make sure the variables are in the
   model configuration before you build.

Set the domain of analysis
--------------------------

The domain of analysis (DoA) is the box that must enclose all designs: the training data and the
geometries you intend to predict on. A smaller domain gives better accuracy. Set one axis definition for
each of ``length`` (X axis), ``width`` (Y axis), and ``height`` (Z axis), as a
``(position, value, length)`` tuple or a
:class:`~ansys.simai.core.data.model_configuration.DomainAxisDefinition` object:

- ``position``: ``"relative_to_min"``, ``"relative_to_max"``, ``"relative_to_center"``, or
  ``"absolute"``.
- ``value``: the distance of the anchor from the position. It must be positive unless the
  position is ``"absolute"``.
- ``length``: the length of the domain along the axis. It must be positive.

All three axes must be set before a model build.

.. note::

   The Ansys SimAI web app offers a 3D visualization that helps you configure the domain of
   analysis.

.. _build_preset_parameter:

Choose the build setting
------------------------

The ``build_preset`` parameter sets the build setting and, for production mode, the build duration:

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - ``build_preset``
     - Build
   * - ``"debug"``
     - Debug mode: less than 30 minutes, only four training data points. Checks that the model
       configuration works. Do not use the SimAI model for production purposes.
   * - ``"1_day"``
     - Production mode, up to 24 hours of training (50,000 iterations), for up to 50,000
       training data points.
   * - ``"2_days"``
     - Production mode, up to 48 hours of training (100,000 iterations), for up to 100,000
       training data points. The default build duration of production mode.
   * - ``"7_days"``
     - Production mode, up to 7 days of training (400,000 iterations), for up to 400,000
       training data points.

Always set ``build_preset`` explicitly when you want to train a model for production purposes:
when you omit it, the ``ModelConfiguration`` constructor uses ``"debug"``. Any other value than
the four above raises :class:`~ansys.simai.core.errors.InvalidArguments`.

Each iteration processes one training data point, so a build should not have more training data
points than iterations. If your project has more training data points, choose a longer build
duration, or discard the data that is less relevant to your study or redundant. For more
information, see :doc:`/user-guide/simai-models/build-settings`.

Reuse the configuration of the last model build
-----------------------------------------------

The :attr:`Project.last_model_configuration <ansys.simai.core.data.projects.Project.last_model_configuration>`
property returns the model configuration of the last model build of a project, or ``None`` if the
project has no build yet. Change what you need before you build the model. To build it, see
:doc:`/user-guide/simai-models/build-a-model`:

.. code-block:: python

   model_configuration = project.last_model_configuration
   model_configuration.build_preset = "2_days"

To use it in another project, set its ``project`` attribute:

.. code-block:: python

   model_configuration.project = simai_client.projects.get(name="<your_other_project_name>")

Expected result when you run the script
---------------------------------------

It prints the variables of the reference sample, the value of the global
coefficient on the reference sample, and the build preset: ``1_day``.

Errors when you configure a SimAI model
---------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 25 40 35

   * - Exception
     - Cause
     - Fix
   * - :class:`~ansys.simai.core.errors.ProcessingError`
     - A variable does not exist in the reference sample, a global coefficient has the name of an
       output scalar, a formula fails, or the project has no reference sample.
     - Check the names with ``project.get_variables()`` and the formula with
       ``project.process_gc_formula()``.
   * - :class:`~ansys.simai.core.errors.InvalidArguments`
     - ``build_preset`` is not one of ``debug``, ``1_day``, ``2_days``, ``7_days``, a domain of
       analysis value or length is out of range, or, when the model build starts, a domain of
       analysis axis is missing.
     - Use an accepted value and set the three axes.

More about how to configure a SimAI model
-----------------------------------------

- :doc:`/user-guide/simai-models/build-a-model`
- :ref:`ref_basic_build_model`
- :ref:`ref_model_configuration_reuse`
- :class:`~ansys.simai.core.data.model_configuration.ModelConfiguration`
- :meth:`Project.process_gc_formula() <ansys.simai.core.data.projects.Project.process_gc_formula>`
