:description: Create and configure the PySimAI client: SimAIClient for SimAI models, GeomAIClient for GeomAI models, the default project and workspace of each, and the main client options.

.. _configuration:

Configure the PySimAI client
============================

**Applies to:** SimAI models and GeomAI models

Every PySimAI script starts with a :class:`~ansys.simai.core.client.SimAIClient` instance,
which connects to your :term:`organization` and gives access to all the other objects.
This page shows how to create the client, configure it for SimAI models and for GeomAI models,
and which configuration options it accepts. To sign in without a browser or run scripts without
prompts, see :doc:`/getting-started/authenticate`.

The PySimAI clients
-------------------

PySimAI has one client for each type of AI model: a
:class:`~ansys.simai.core.client.SimAIClient` object for SimAI models, and a
:class:`~ansys.simai.core.data.geomai.client.GeomAIClient` object for GeomAI models. A client
connects to your :term:`organization` and gives access to the objects of its type of AI model,
such as its projects, training data, and workspaces, through its directories (for example
``simai_client.projects``). You create the SimAI client yourself. You get the GeomAI client from
the SimAI client, which passes it its configuration and its connection.

Configure the SimAI client
--------------------------

The :class:`~ansys.simai.core.client.SimAIClient` instance is the client for SimAI models. Its
directories, such as ``simai_client.projects``, ``simai_client.training_data``, and
``simai_client.workspaces``, give access to the objects of SimAI models.

.. _create_simai_client:

Create the SimAI client
^^^^^^^^^^^^^^^^^^^^^^^

To create the client for SimAI models, pass the configuration parameters to the constructor of
:class:`~ansys.simai.core.client.SimAIClient`. The ``organization`` parameter is the name of your
organization, as it appears in the web app URL, for example
``https://simai.ansys.com/<organization-name>``. This example creates the client, then uses it to
access the projects of your organization:

.. code-block:: python

    import ansys.simai.core as asc

    simai_client = asc.SimAIClient(organization="<your_organization>")

    # The client gives access to the objects of your organization, such as its projects
    for project in simai_client.projects.list():
        print(project.name)

By default, the client prompts you for any missing parameter and opens your web browser so
that you can sign in. For the other ways to authenticate, see :doc:`/getting-started/authenticate`.

To keep the parameters out of your scripts, store them in a configuration file. For more
information, see :doc:`/getting-started/use-a-configuration-file`.

Set a default project and workspace
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Some methods, such as :meth:`GeometryDirectory.list() <ansys.simai.core.data.geometries.GeometryDirectory.list>`,
use the current workspace of the client when you don't pass a workspace. To set the current
project and workspace when you create the client, pass their names:

.. code-block:: python

    import ansys.simai.core as asc

    simai_client = asc.SimAIClient(
        organization="<your_organization>",
        project="<your_project_name>",
        workspace="<your_workspace_name>",
    )

To change them later, call :meth:`~ansys.simai.core.client.SimAIClient.set_current_project`
and :meth:`~ansys.simai.core.client.SimAIClient.set_current_workspace`.

Configure the GeomAI client
---------------------------

The :class:`~ansys.simai.core.data.geomai.client.GeomAIClient` instance is the client for GeomAI
models. Its directories, such as ``geomai_client.projects``, ``geomai_client.training_data``, and
``geomai_client.models``, give access to the objects of GeomAI models. It has its own current
project and current workspace. The projects, training data, and workspaces of GeomAI models are
separate from those of SimAI models. For details, see
:doc:`/getting-started/overview/architecture`.

.. _create_geomai_client:

Create the GeomAI client
^^^^^^^^^^^^^^^^^^^^^^^^

You don't create the GeomAI client yourself. You get it from the ``geomai`` property of the
:class:`~ansys.simai.core.client.SimAIClient` object, which passes it its configuration and its
connection.

This example gets the client, then uses it to access the projects of GeomAI models in your
organization:

.. code-block:: python

    import ansys.simai.core as asc

    simai_client = asc.SimAIClient(organization="<your_organization>")

    # GeomAI models have their own client, created from the PySimAI client
    geomai_client = simai_client.geomai

    # The client gives access to the objects of GeomAI models, such as their projects
    for project in geomai_client.projects.list():
        print(project.name)

Set a default GeomAI project and workspace
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

To set the current project and workspace of the GeomAI client when you create the PySimAI
client, pass their names with the ``geomai_project`` and ``geomai_workspace`` parameters:

.. code-block:: python

    import ansys.simai.core as asc

    simai_client = asc.SimAIClient(
        organization="<your_organization>",
        geomai_project="<your_geomai_project_name>",
        geomai_workspace="<your_geomai_workspace_name>",
    )
    geomai_client = simai_client.geomai

To change them later, call
:meth:`GeomAIClient.set_current_project() <ansys.simai.core.data.geomai.client.GeomAIClient.set_current_project>`
and
:meth:`GeomAIClient.set_current_workspace() <ansys.simai.core.data.geomai.client.GeomAIClient.set_current_workspace>`
on ``simai_client.geomai``.

.. _close_the_client:

Close the client
----------------

A client keeps a pool of HTTP connections and a background event stream open for as long as it
exists. The GeomAI client shares the connections of the SimAI client that created it, so closing
the SimAI client closes both clients. Create one client and reuse it for all the operations of
your script, instead of creating a new client inside a loop, so that connections don't
accumulate. When you are done, close the client with
:meth:`~ansys.simai.core.client.SimAIClient.close` to release its connections and its event
stream:

.. code-block:: python

    import ansys.simai.core as asc

    # Create the client once, outside any loop
    simai_client = asc.SimAIClient(organization="<your_organization>")

    # Use the client for all the operations of your script
    for project in simai_client.projects.list():
        print(project.name)

    # Close the client when you are done
    simai_client.close()

You can also use the client as a context manager. It then closes itself when the ``with`` block
ends:

.. code-block:: python

    import ansys.simai.core as asc

    # Create the client once, outside any loop
    with asc.SimAIClient(organization="<your_organization>") as simai_client:
        # Use the client inside the block
        for project in simai_client.projects.list():
            print(project.name)
    # The client is closed here

Configuration options
---------------------

The :class:`~ansys.simai.core.client.SimAIClient` constructor accepts configuration options.
These are the options you use most often:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - Description
   * - ``organization``
     - Name of your organization. Required.
   * - ``project``, ``workspace``
     - Names of the project and workspace of SimAI models to use by default.
   * - ``geomai_project``, ``geomai_workspace``
     - Names of the project and workspace of GeomAI models to use by default.
   * - ``credentials``, ``offline_token``, ``access_token``
     - Ways to authenticate without the web browser. See :doc:`/getting-started/authenticate`.
   * - ``interactive``
     - ``True`` by default. With ``False``, the client never prompts. See
       :ref:`Interactive mode`.
   * - ``https_proxy``, ``tls_ca_bundle``
     - Proxy URL and TLS certificate settings. See :doc:`/getting-started/work-behind-a-proxy`.

For all the options, their default values, and what they do, see
:doc:`/user-guide/common-tasks/client-options`.

Expected result when you configure the PySimAI client
-----------------------------------------------------

The code in :ref:`Create the SimAI client <create_simai_client>` prints the names of the projects
of SimAI models in your organization.

The code in :ref:`Create the GeomAI client <create_geomai_client>` prints the names of the
projects of GeomAI models.

Errors when you configure the PySimAI client
--------------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * - Exception
     - Cause
     - Fix
   * - :class:`~ansys.simai.core.errors.InvalidConfigurationError`
     - A parameter is invalid or missing with ``interactive=False``.
     - Pass every required parameter.
   * - :class:`~ansys.simai.core.errors.InvalidConfigurationError`
     - The ``project``, ``workspace``, ``geomai_project``, or ``geomai_workspace`` you passed
       doesn't exist. The message lists the available names.
     - Use one of the names in the message.

For the authentication errors, see :doc:`/getting-started/authenticate`. For all the exceptions,
see :doc:`/user-guide/common-tasks/handle-errors`.

More about how to configure the PySimAI client
----------------------------------------------

- :class:`~ansys.simai.core.client.SimAIClient`
- :class:`~ansys.simai.core.data.geomai.client.GeomAIClient`
- :doc:`/user-guide/common-tasks/client-options`
- :doc:`/getting-started/authenticate`
- :doc:`/getting-started/use-a-configuration-file`
- :doc:`/getting-started/work-behind-a-proxy`
- :doc:`/getting-started/overview/architecture`
