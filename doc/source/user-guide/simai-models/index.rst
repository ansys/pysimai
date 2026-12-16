:description: Follow the SimAI model workflow in PySimAI, from preparing training data to building, evaluating, predicting, postprocessing, and optimizing designs.

.. _ref_pysimai_guide:

.. _simai_models_index:

SimAI user guide
================

**Applies to:** SimAI models

A SimAI model is the type of AI model that Ansys SimAI trains on simulation data. It predicts
physical fields for new geometries. These pages show how to work with SimAI models from
Python with PySimAI, in the order of the workflow.

Workflow of a SimAI model
-------------------------

A SimAI model project goes through four stages. PySimAI covers stages 2 and 3, which run on the
Ansys SimAI platform. The sections below list the pages of this guide for each stage.

Stage 1: prepare the data, outside Ansys SimAI
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Convert your simulation results to the supported formats and optimize them for upload.

1. :doc:`Prepare the training data </user-guide/simai-models/prepare-training-data>`: one simulation
   folder per simulation case, with a surface file and optional volume and scalar files.

Stage 2: upload the training data, configure the model, and build it, on the Ansys SimAI platform
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

2. :doc:`Upload the training data </user-guide/simai-models/upload-training-data>` to your
   organization and add it to a project.
3. :doc:`Assign the training data points to subsets </user-guide/simai-models/assign-subsets>`: the
   default random split between the training and test subsets can be overridden if required.
4. :doc:`Configure the SimAI model </user-guide/simai-models/configure-a-model>`: model inputs, model
   outputs, postprocessing inputs, global coefficients, domain of analysis, and build setting.
5. :doc:`Build the SimAI model </user-guide/simai-models/build-a-model>` and follow the model build.

Stage 3: run predictions and generate postprocessings, on the Ansys SimAI platform
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

6. :doc:`Run predictions </user-guide/simai-models/run-predictions>` in a workspace of the built
   SimAI model: upload new geometries that have no simulation results, and run predictions with the
   SimAI model.
7. :doc:`Run postprocessings </user-guide/simai-models/postprocess-predictions>` on the predictions
   to get global coefficient values, surface files, or volume files.
8. :doc:`Explore many predictions at once </user-guide/simai-models/explore-predictions-with-selections>`
   with selections.
9. :doc:`Optimize a design </user-guide/simai-models/optimization-overview>` with non-parametric
   optimization.

Stage 4: analyze and validate the results, on the platform or outside it
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

10. :doc:`Evaluate the SimAI model </user-guide/simai-models/evaluate-a-model>` by reading its Model
    Evaluation Report.

Before you start
----------------

Install PySimAI and configure the client first. For more information, see
:doc:`/getting-started/index`. Tasks that apply to both types of AI model, such as waiting for
results, are in :doc:`/user-guide/common-tasks/index`.

The :ref:`Examples <ref_examples>` section has runnable scripts for the main steps:
:ref:`ref_basic_create_project_upload_data`, :ref:`ref_basic_build_model`, and
:ref:`ref_basic_run_predictions`.

.. toctree::
   :maxdepth: 2
   :hidden:

   prepare-training-data
   upload-training-data
   assign-subsets
   build-settings
   configure-a-model
   build-a-model
   evaluate-a-model
   run-predictions
   postprocess-predictions
   explore-predictions-with-selections
   optimization-overview
