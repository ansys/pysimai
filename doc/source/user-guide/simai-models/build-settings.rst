:description: How a SimAI model build works: its four steps (analyzing the configuration, transforming the data, training, and deploying), debug mode and production mode, build duration and iterations, and where to set them with the build preset parameter of ModelConfiguration.

.. _concepts_build_settings:

Model build, build settings, and build duration
===============================================

**Applies to:** SimAI models

A model build is the whole chain that turns the training data and the model configuration of a
project into a SimAI model you can use. It analyzes the configuration, transforms the data, trains
the model, and deploys it. This page explains these steps, the build setting, and the build
duration, and how PySimAI sets them with the ``build_preset`` parameter, described in
:ref:`Choose the build setting <build_preset_parameter>`.

Steps of a model build
----------------------

Ansys SimAI runs a model build in four steps:

#. **Analyzing the configuration**: reads the :term:`model configuration`, sets up the training,
   and lists the :term:`training data points <training data point>` to use.
#. **Transforming the data**: converts the data to a format that the SimAI model can use. The
   duration of this step depends on the number of training data points to process.
#. **Training the model**: the duration selected in the build preset (the :term:`build duration`)
   applies to this step only.
#. **Deploying the model**: tests the model, generates the :term:`Model Evaluation Report` (MER),
   and makes the model available to you in a new :term:`workspace`. The more training data points
   the :term:`test subset` contains, the longer the MER generation takes.

In PySimAI, :meth:`ModelDirectory.build() <ansys.simai.core.data.models.ModelDirectory.build>`
starts a build and returns a :class:`~ansys.simai.core.data.models.Model`. Call its ``wait()``
method to wait for the end of the build. See :doc:`/user-guide/simai-models/build-a-model`.

Build settings
--------------

The build setting is the type of build: debug mode or production mode.

Debug mode
   A debug build lasts less than 30 minutes and uses only four training data points. Use it to
   check that the model configuration results in a model with the behavior you expect, before you
   start a longer production build. Do not use a model built in debug mode for production
   purposes.

Production mode
   A production build gives an accurate SimAI model for predictions. Its training step lasts up
   to the build duration that you choose.

Build duration and iterations
-----------------------------

The build duration is the maximum duration of the training step of a production build. It
does not include the other steps of the build.

During training, the model runs iterations. Each iteration processes one training data point,
and the build duration sets the number of iterations:

.. list-table::
   :header-rows: 1
   :widths: 40 30 30

   * - Build duration
     - Iterations
     - ``build_preset`` value
   * - Up to 24 hours
     - 50,000
     - ``1_day``
   * - Up to 48 hours
     - 100,000
     - ``2_days``
   * - Up to 7 days
     - 400,000
     - ``7_days``

A build should not have more training data points than iterations. For example, with more than
50,000 training data points, choose a build duration of up to 48 hours or up to 7 days, or
discard the data that is less relevant to your study or redundant.

More about the model build of a SimAI model
-------------------------------------------

- :class:`~ansys.simai.core.data.model_configuration.ModelConfiguration`
- :class:`~ansys.simai.core.data.models.ModelDirectory`
- :doc:`/user-guide/simai-models/configure-a-model`
- :doc:`/user-guide/simai-models/build-a-model`
- :doc:`/getting-started/overview/glossary`
