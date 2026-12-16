:description: Organize simulation results into simulation folders that follow the file requirements of Ansys SimAI before you upload them as training data for a SimAI model.

.. _simai_models_prepare_training_data:

Prepare the training data of a SimAI model
==========================================

**Applies to:** SimAI models

Training data must follow a specific format and folder organization. Before you upload the data
to the platform, put each simulation case in its own simulation folder, and name the files as
this page describes.

After upload, each simulation folder becomes one training data point, represented in PySimAI by a
:class:`~ansys.simai.core.data.training_data.TrainingData` object.

Structure of a simulation folder
--------------------------------

A simulation folder holds the files of one simulation case. Each type of file appears at most
once in a simulation folder.

The table lists the accepted formats of each file.

.. list-table::
   :header-rows: 1
   :widths: 18 20 12 50

   * - File
     - Accepted formats
     - Required
     - Content and naming rule
   * - Surface file
     - ``.vtp``
     - Yes
     - The geometry and the surface fields. The filename contains ``surface``.
   * - Volume file
     - ``.vtu`` for a mesh, or ``.vtp`` for a point cloud
     - No
     - The volume fields. Add it only if the SimAI model must predict volume fields.
       The filename contains ``volume``.
   * - Scalar file
     - ``.json``
     - No
     - The scalars of the case, as name and value pairs without units. The filename
       contains ``scalar`` or ``boundary``.

Example of a dataset with two simulation folders:

.. code-block:: text

   dataset/
   ├── case_001/
   │   ├── surface.vtp
   │   ├── volume.vtu
   │   └── scalars.json
   └── case_002/
       ├── surface.vtp
       ├── volume.vtu
       └── scalars.json

Content of a scalar file
------------------------

The scalar file lists the scalars associated to one simulation case, such as an inlet velocity or
a fluid temperature. Each scalar is a name and a value, with no unit:

.. code-block:: json

   {
       "Vx": 12.4,
       "Temperature": 293.15
   }

.. warning::

   The data has no unit, so the values of all the training data points of a dataset must be on
   the same scale. This applies to all the variables: scalars, surface variables, and volume
   variables.

The scalars you choose as model inputs are required to train the model. This implies they must
exist in every training data point of the project.

How the files of a simulation folder become a training data point
-----------------------------------------------------------------

When you upload a simulation folder, PySimAI uploads each file as a
:class:`~ansys.simai.core.data.training_data_parts.TrainingDataPart` object of the
training data point. A training data part is one file of the simulation folder: the surface
file, the volume file, or the scalar file. Each part has a name, the filename, and a size in bytes.

Ansys SimAI extracts the data from the training data point once all its parts are uploaded.
The :meth:`~ansys.simai.core.data.training_data.TrainingData.upload_folder` method knows when the
last file is uploaded, so it requests this extraction for you.

If you upload the training data parts one by one with
:meth:`~ansys.simai.core.data.training_data.TrainingData.upload_part`, PySimAI cannot know which
part is the last one. Call
:meth:`~ansys.simai.core.data.training_data.TrainingData.extract_data` yourself after the last
part. For more information, see :doc:`/user-guide/simai-models/upload-training-data`.

More about how to prepare the training data of a SimAI model
------------------------------------------------------------

- :doc:`/user-guide/simai-models/upload-training-data`
- :ref:`ref_basic_create_project_upload_data`
- :class:`~ansys.simai.core.data.training_data.TrainingData`
- :class:`~ansys.simai.core.data.training_data_parts.TrainingDataPart`
