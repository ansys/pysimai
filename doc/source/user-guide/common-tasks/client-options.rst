:description: The options of the PySimAI client and what they do: organization, default project and workspace, authentication, connection, and behavior of the client.

.. _client_options:

Client configuration options
============================

**Applies to:** SimAI models and GeomAI models

The :class:`~ansys.simai.core.client.SimAIClient` constructor accepts the options on this page as
keyword arguments. You can also set them in a
:doc:`configuration file </getting-started/use-a-configuration-file>`, with the same names. To
create and close the client, see :doc:`/getting-started/configure-the-client`.

Identify your organization and your default objects
---------------------------------------------------

``organization``
   Name of your organization, as it appears in the web app URL. It is the only required option.
   When you don't set it and the client is interactive, the client prompts you for it.

``project`` and ``workspace``
   Names of the project and the workspace of SimAI models that the client uses by default.
   Methods that take a project or a workspace use them when you don't pass one.

``geomai_project`` and ``geomai_workspace``
   Names of the project and the workspace of GeomAI models that the GeomAI client uses by default.

Authenticate
------------

By default, the client opens your web browser so that you can sign in. Use one of these options
to authenticate in another way. You can set only one of them. For the details of each method, see
:doc:`/getting-started/authenticate`.

``credentials``
   Your user name and password, and your one-time password when your account uses two-factor
   authentication.

``offline_token``
   An offline token, used instead of your credentials or the browser sign-in.

``access_token``
   An access token that your identity provider already issued, for example in a CI pipeline. When
   you don't set it, the client reads the ``SIMAI_ACCESS_TOKEN`` environment variable.

``interactive``
   Default: ``True``. With ``False``, the client never prompts you in the terminal, so you must set
   ``credentials``, ``offline_token``, or ``access_token``.

Connect to the server
---------------------

``url``
   URL of the Ansys SimAI API. Default: ``https://api.simai.ansys.com/v2/``.

``https_proxy``
   URL of the HTTPS proxy to use. For details, see :doc:`/getting-started/work-behind-a-proxy`.

``tls_ca_bundle``
   Settings of the TLS certificates. The value is ``None`` for the secure defaults, ``"system"``
   for the CA certificates of your system, the path of a CA certificate file, or
   ``"unsecure-none"`` to turn off the certificate validation. For details, see
   :doc:`/getting-started/work-behind-a-proxy`.

Control the behavior of the client
----------------------------------

``no_sse_connection``
   Default: ``False``. With ``True``, the client doesn't receive live updates from the Ansys SimAI
   API.

``skip_version_check``
   Default: ``False``. When a newer version of PySimAI exists, the client logs a message about it
   each time you create a client. With ``True``, the client skips this check.

.. _skip_version_check:

Turn off the check for a newer version
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

By default, PySimAI checks whether a newer version of PySimAI exists each time you create a
client, and logs a message when there is one. To turn off this check, set the
``skip_version_check`` option to ``True`` when you create the
client:

.. code-block:: python

   import ansys.simai.core as asc

   simai_client = asc.SimAIClient(organization="<your_organization>", skip_version_check=True)

You can also set it in your configuration file, in the section of your profile:

.. code-block:: toml

   [default]
   organization = "<your_organization>"
   skip_version_check = true
