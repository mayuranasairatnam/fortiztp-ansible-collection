#!/usr/bin/python
# -*- coding: utf-8 -*-
"""
Manage FortiZTP FortiManager and script settings.

input:
- forticloud_username (str): API user ID from the downloaded credential file.
- forticloud_password (str): API user password. Store in Ansible Vault.
- forticloud_access_token (str): Existing OAuth bearer token. Mutually exclusive with username and password.
- forticloud_client_id (str): OAuth client ID. Defaults to fortiztp; override with the client ID from the credential file if needed.
- validate_certs (bool): Verify HTTPS server certificates. Enabled by default; omit unless explicitly setting false.
- timeout (int): HTTP request timeout in seconds. Must be greater than zero.
- resource (str): Select fortimanagers or scripts.
- action (str): Select list, get, create, update, delete, get_content or upload_content.
- account_id (int): Target account ID, required by the API for Organization IAM users.
- oid (int): Resource OID for get, update, delete or content operations.
- data (dict): API metadata object for create or update.
- content (str): Script content for upload. Store sensitive content in Ansible Vault.

output:
- changed (bool): Whether an explicit write was performed or would run in check mode.
- result (raw): API response, or null for a skipped write or an empty response.
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.netauto.fortiztp.plugins.module_utils.client import (
    authenticate,
    common_argument_spec,
    connection_options,
    fail_request,
)
from ansible_collections.netauto.fortiztp.plugins.module_utils.fortiztp import (
    FortiZTPClient,
)
import requests

DOCUMENTATION = r"""
module: settings
short_description: Manage FortiZTP FortiManager and script settings
description:
- Uses FortiZTP Cloud API v2. Write actions are explicit and are not idempotent.
- Check mode skips writes and reports changed without comparing remote state.
- Organization IAM API users must supply account_id. The OAuth client ID defaults to fortiztp.
version_added: 1.0.0
author:
- Mayuran Asairatnam
extends_documentation_fragment:
- netauto.fortiztp.connection
options:
  resource:
    description:
    - Setting resource to manage.
    type: str
    choices:
    - fortimanagers
    - scripts
    required: true
  action:
    description:
    - Select list, get, create, update, delete, get_content or upload_content. Content actions
      apply to scripts only.
    type: str
    choices:
    - list
    - get
    - create
    - update
    - delete
    - get_content
    - upload_content
    default: list
  account_id:
    description:
    - FortiCloud account ID. Required by the API for Organization IAM users; optional for
      Local IAM users.
    type: int
  oid:
    description:
    - Resource OID for get, update, delete and content actions.
    type: int
  data:
    description:
    - Metadata object using the API field names. FortiManager metadata requires sn and ip;
      script metadata requires oid and name.
    type: dict
  content:
    description:
    - Script content to upload as a multipart file. Store sensitive content in Ansible Vault.
    type: str
"""

EXAMPLES = r"""
- name: List FortiManagers
  netauto.fortiztp.settings:
    forticloud_access_token: '{{ forticloud_access_token }}'
    resource: fortimanagers
    action: list

- name: Upload a script
  netauto.fortiztp.settings:
    forticloud_access_token: '{{ forticloud_access_token }}'
    resource: scripts
    action: upload_content
    oid: 42
    content: '{{ fortiztp_script_content }}'
"""

RETURN = r"""
result:
  description: >-
    API response; null when a write is skipped or has an empty response. Script content may
    contain secrets.
  returned: always
  type: raw
"""


def validate(module):
    """
    Validate operation-specific arguments before opening a session.
    """
    p = module.params
    action = p["action"]
    if action in ("get_content", "upload_content") and p["resource"] != "scripts":
        module.fail_json(msg="Content actions require resource=scripts")
    if action in ("get", "update", "delete", "get_content", "upload_content"):
        if p["oid"] is None:
            module.fail_json(msg="oid is required")
    elif p["oid"] is not None:
        module.fail_json(msg="oid is not valid for this action")
    if action in ("create", "update"):
        required = ("sn", "ip") if p["resource"] == "fortimanagers" else ("oid", "name")
        if not isinstance(p["data"], dict) or any(
            p["data"].get(k) is None for k in required
        ):
            module.fail_json(msg="data requires " + ", ".join(required))
        if (
            action == "update"
            and p["resource"] == "scripts"
            and p["data"]["oid"] != p["oid"]
        ):
            module.fail_json(msg="data.oid must match oid")
    elif p["data"] is not None:
        module.fail_json(msg="data is only valid for create and update")
    if action == "upload_content" and p["content"] is None:
        module.fail_json(msg="content is required")
    if action != "upload_content" and p["content"] is not None:
        module.fail_json(msg="content is only valid for upload_content")


def execute(module, client):
    """
    Send the selected API request or report a skipped write in check mode.
    """
    p = module.params
    action = p["action"]
    path = "/setting/" + p["resource"]
    if p["oid"] is not None:
        path += "/" + str(p["oid"])
    if action in ("get_content", "upload_content"):
        path += "/content"
    method = {
        "list": "GET",
        "get": "GET",
        "get_content": "GET",
        "create": "POST",
        "update": "PUT",
        "delete": "DELETE",
        "upload_content": "PUT",
    }[action]
    write = method != "GET"
    if write and module.check_mode:
        return dict(changed=True, result=None)
    result = client.request(
        method, path, p["account_id"], payload=p["data"], content=p["content"]
    )
    return dict(changed=write, result=result)


def main():
    """
    Run the Ansible module and close transport after each operation.
    """
    module = AnsibleModule(
        argument_spec=dict(
            **common_argument_spec(),
            **dict(
                resource=dict(
                    type="str", choices=["fortimanagers", "scripts"], required=True
                ),
                action=dict(
                    type="str",
                    choices=[
                        "list",
                        "get",
                        "create",
                        "update",
                        "delete",
                        "get_content",
                        "upload_content",
                    ],
                    default="list",
                ),
                account_id=dict(type="int"),
                oid=dict(type="int"),
                data=dict(type="dict"),
                content=dict(type="str", no_log=True),
            )
        ),
        supports_check_mode=True,
    )
    validate(module)
    options = connection_options(module)
    client = FortiZTPClient(**options)
    try:
        authenticate(client, module)
        result = execute(module, client)
    except (
        requests.exceptions.RequestException,
        ValueError,
        KeyError,
        TypeError,
    ) as error:
        fail_request(module, error)
    finally:
        client.logout()
    module.exit_json(**result)


if __name__ == "__main__":
    main()
