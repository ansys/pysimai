:orphan:

.. _ref_examples:

========
Examples
========

Each example is a complete script for a SimAI model or a GeomAI model. Replace the
placeholder values with your own before you run it.


.. raw:: html

  <div id='sg-tag-list' class='sphx-glr-tag-list'></div>


.. raw:: html

    <div class="sphx-glr-thumbnails">

.. thumbnail-parent-div-open

.. thumbnail-parent-div-close

.. raw:: html

    </div>

SimAI models: basics
--------------------

These examples follow the basic workflow of a SimAI model: upload training data, build the
SimAI model, and run predictions. Start with them if you are new to PySimAI.


.. raw:: html

  <div id='sg-tag-list' class='sphx-glr-tag-list'></div>


.. raw:: html

    <div class="sphx-glr-thumbnails">

.. thumbnail-parent-div-open

.. raw:: html

    <div class="sphx-glr-thumbcontainer" tooltip="This example creates a project in Ansys SimAI, uploads simulation folders as training data for a SimAI model, and waits for Ansys SimAI to process the training data.">

.. only:: html

  .. image:: /_examples/00_basic_simai_ex/images/thumb/sphx_glr_00-create_project_upload_data_thumb.png
    :alt:

  :doc:`/_examples/00_basic_simai_ex/00-create_project_upload_data`

.. raw:: html

      <div class="sphx-glr-thumbnail-title">Create a project and upload training data for a SimAI model</div>
    </div>


.. raw:: html

    <div class="sphx-glr-thumbcontainer" tooltip="This example configures a SimAI model with model inputs, model outputs, global coefficients, and a domain of analysis (DoA), then starts the model build.">

.. only:: html

  .. image:: /_examples/00_basic_simai_ex/images/thumb/sphx_glr_01-build_model_thumb.png
    :alt:

  :doc:`/_examples/00_basic_simai_ex/01-build_model`

.. raw:: html

      <div class="sphx-glr-thumbnail-title">Build a SimAI model</div>
    </div>


.. raw:: html

    <div class="sphx-glr-thumbcontainer" tooltip="This example uploads geometries to the workspace of a SimAI model, runs a prediction on each geometry, and saves the global coefficients and confidence score of each prediction.">

.. only:: html

  .. image:: /_examples/00_basic_simai_ex/images/thumb/sphx_glr_02-run_predictions_thumb.png
    :alt:

  :doc:`/_examples/00_basic_simai_ex/02-run_predictions`

.. raw:: html

      <div class="sphx-glr-thumbnail-title">Run predictions with a SimAI model</div>
    </div>


.. thumbnail-parent-div-close

.. raw:: html

    </div>

PySimAI utilities for SimAI models
----------------------------------

These examples cover specific tasks for SimAI models: reuse a model configuration, rebuild a
SimAI model, assign subsets, run a non-parametric optimization, and upload training data in
parallel processes.


.. raw:: html

  <div id='sg-tag-list' class='sphx-glr-tag-list'></div>


.. raw:: html

    <div class="sphx-glr-thumbnails">

.. thumbnail-parent-div-open

.. raw:: html

    <div class="sphx-glr-thumbcontainer" tooltip="This example gets the latest model configuration of a SimAI model project and uses it to start a SimAI model build in another project.">

.. only:: html

  .. image:: /_examples/01_pysimai_ex/images/thumb/sphx_glr_00-model_configuration_reuse_thumb.png
    :alt:

  :doc:`/_examples/01_pysimai_ex/00-model_configuration_reuse`

.. raw:: html

      <div class="sphx-glr-thumbnail-title">Reuse a model configuration to build a SimAI model in another project</div>
    </div>


.. raw:: html

    <div class="sphx-glr-thumbcontainer" tooltip="This example starts a new SimAI model build in a project with the latest model configuration of that same project.">

.. only:: html

  .. image:: /_examples/01_pysimai_ex/images/thumb/sphx_glr_01-model_recomputation_thumb.png
    :alt:

  :doc:`/_examples/01_pysimai_ex/01-model_recomputation`

.. raw:: html

      <div class="sphx-glr-thumbnail-title">Rebuild a SimAI model with the latest model configuration</div>
    </div>


.. raw:: html

    <div class="sphx-glr-thumbcontainer" tooltip="This example assigns the Test or Training subset to one training data point of a SimAI model project.">

.. only:: html

  .. image:: /_examples/01_pysimai_ex/images/thumb/sphx_glr_02-subset_assignment_thumb.png
    :alt:

  :doc:`/_examples/01_pysimai_ex/02-subset_assignment`

.. raw:: html

      <div class="sphx-glr-thumbnail-title">Assign a subset to a SimAI model training data point</div>
    </div>


.. raw:: html

    <div class="sphx-glr-thumbcontainer" tooltip="This example splits the training data of a SimAI model project between the Test and Training subsets with a list of the training data points to test.">

.. only:: html

  .. image:: /_examples/01_pysimai_ex/images/thumb/sphx_glr_03-list_based_subset_assignment_thumb.png
    :alt:

  :doc:`/_examples/01_pysimai_ex/03-list_based_subset_assignment`

.. raw:: html

      <div class="sphx-glr-thumbnail-title">Assign subsets from a list of training data points for a SimAI model</div>
    </div>


.. raw:: html

    <div class="sphx-glr-thumbcontainer" tooltip="This example runs a non-parametric optimization with a SimAI model to improve the performance of a baseline geometry. Non-parametric optimization applies smooth, data-driven deformations based on predicted sensitivity maps.">

.. only:: html

  .. image:: /_examples/01_pysimai_ex/images/thumb/sphx_glr_04-non_parametric_optimization_thumb.png
    :alt:

  :doc:`/_examples/01_pysimai_ex/04-non_parametric_optimization`

.. raw:: html

      <div class="sphx-glr-thumbnail-title">Run a non-parametric optimization with a SimAI model</div>
    </div>


.. raw:: html

    <div class="sphx-glr-thumbcontainer" tooltip="This example uploads training data to a SimAI model project with several parallel processes. It skips the training data points that are already in the project, so you can run it again without creating duplicates.">

.. only:: html

  .. image:: /_examples/01_pysimai_ex/images/thumb/sphx_glr_05-multiprocess_upload_thumb.png
    :alt:

  :doc:`/_examples/01_pysimai_ex/05-multiprocess_upload`

.. raw:: html

      <div class="sphx-glr-thumbnail-title">Upload training data for a SimAI model with parallel processes</div>
    </div>


.. thumbnail-parent-div-close

.. raw:: html

    </div>

GeomAI models
-------------

These examples follow the workflow of a GeomAI model: upload geometries as training data,
build the GeomAI model, generate random geometries, interpolate between geometries, and
project a geometry onto the GeomAI model.


.. raw:: html

  <div id='sg-tag-list' class='sphx-glr-tag-list'></div>


.. raw:: html

    <div class="sphx-glr-thumbnails">

.. thumbnail-parent-div-open

.. raw:: html

    <div class="sphx-glr-thumbcontainer" tooltip="This example creates a GeomAI model project in Ansys SimAI, uploads geometry files as training data, and waits for Ansys SimAI to process the training data.">

.. only:: html

  .. image:: /_examples/02_generative_design_ex/images/thumb/sphx_glr_00-create_geomai_project_upload_data_thumb.png
    :alt:

  :doc:`/_examples/02_generative_design_ex/00-create_geomai_project_upload_data`

.. raw:: html

      <div class="sphx-glr-thumbnail-title">Create a project and upload training data for a GeomAI model</div>
    </div>


.. raw:: html

    <div class="sphx-glr-thumbcontainer" tooltip="This example configures a GeomAI model, starts the model build, and waits for the model build to finish.">

.. only:: html

  .. image:: /_examples/02_generative_design_ex/images/thumb/sphx_glr_01-build_geomai_model_thumb.png
    :alt:

  :doc:`/_examples/02_generative_design_ex/01-build_geomai_model`

.. raw:: html

      <div class="sphx-glr-thumbnail-title">Build a GeomAI model</div>
    </div>


.. raw:: html

    <div class="sphx-glr-thumbcontainer" tooltip="This example generates geometries with a GeomAI model from random latent parameters and downloads them as VTP files.">

.. only:: html

  .. image:: /_examples/02_generative_design_ex/images/thumb/sphx_glr_02-generate_random_geometries_thumb.png
    :alt:

  :doc:`/_examples/02_generative_design_ex/02-generate_random_geometries`

.. raw:: html

      <div class="sphx-glr-thumbnail-title">Generate random geometries with a GeomAI model</div>
    </div>


.. raw:: html

    <div class="sphx-glr-thumbcontainer" tooltip="This example interpolates between two geometries in the latent space of a GeomAI model and downloads the intermediate geometries as VTP files.">

.. only:: html

  .. image:: /_examples/02_generative_design_ex/images/thumb/sphx_glr_03-interpolate_geometries_thumb.png
    :alt:

  :doc:`/_examples/02_generative_design_ex/03-interpolate_geometries`

.. raw:: html

      <div class="sphx-glr-thumbnail-title">Interpolate between geometries with a GeomAI model</div>
    </div>


.. raw:: html

    <div class="sphx-glr-thumbcontainer" tooltip="This example projects a geometry onto a built GeomAI model, gets its latent parameters, and regenerates the geometry from them.">

.. only:: html

  .. image:: /_examples/02_generative_design_ex/images/thumb/sphx_glr_04-project_geometries_thumb.png
    :alt:

  :doc:`/_examples/02_generative_design_ex/04-project_geometries`

.. raw:: html

      <div class="sphx-glr-thumbnail-title">Project a geometry onto a GeomAI model</div>
    </div>


.. thumbnail-parent-div-close

.. raw:: html

    </div>


.. toctree::
   :hidden:
   :includehidden:


   /_examples/00_basic_simai_ex/index.rst
   /_examples/01_pysimai_ex/index.rst
   /_examples/02_generative_design_ex/index.rst



.. only:: html

 .. rst-class:: sphx-glr-signature

    `Gallery generated by Sphinx-Gallery <https://sphinx-gallery.github.io>`_
