#!/usr/bin/python
# -*- coding: utf-8 -*-
"""
Manage FortiZTP device provisioning.

input:
- forticloud_username (str): API user ID from the downloaded credential file.
- forticloud_password (str): API user password. Store in Ansible Vault.
- forticloud_access_token (str): Existing OAuth bearer token. Mutually exclusive with username and password.
- forticloud_client_id (str): OAuth client ID. Defaults to fortiztp; override with the client ID from the credential file if needed.
- validate_certs (bool): Verify HTTPS server certificates. Enabled by default; omit unless explicitly setting false.
- timeout (int): HTTP request timeout in seconds. Must be greater than zero.
- action (str): Select list, get, firmware_profiles, update or update_batch.
- account_id (int): Target account ID, required by the API for Organization IAM users.
- serial_number (str): Device serial number for get, firmware_profiles or update.
- region (str): Region for firmware_profiles.
- filters (dict): API query filters for list or get.
- device (dict): API DeviceData object for update.
- devices (list[dict]): API DeviceData objects for update_batch.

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
from urllib.parse import quote
import requests

DOCUMENTATION = r"""
module: devices
short_description: Manage FortiZTP device provisioning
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
  action:
    description:
    - Select list, get, firmware_profiles, update, or update_batch.
    type: str
    choices:
    - list
    - get
    - firmware_profiles
    - update
    - update_batch
    default: list
  account_id:
    description:
    - FortiCloud account ID. Required by the API for Organization IAM users; optional for
      Local IAM users.
    type: int
  serial_number:
    description:
    - Device serial number for get, firmware_profiles, or update.
    type: str
  region:
    description:
    - Region for firmware_profiles.
    type: str
  filters:
    description:
    - API query filters for list, using provisionStatus, deviceType, deviceSN and useCache.
      For get only useCache is accepted.
    type: dict
  device:
    description:
    - DeviceData API object using the JSON field names, required for update.
    type: dict
  devices:
    description:
    - List of DeviceData objects using API field names, required for update_batch. Devices
      must share provisionTarget, provisionStatus, region and deviceType.
    type: list
    elements: dict
"""

EXAMPLES = r"""
- name: List devices
  netauto.fortiztp.devices:
    forticloud_access_token: '{{ forticloud_access_token }}'
    account_id: 12345
    action: list

- name: Provision one device
  netauto.fortiztp.devices:
    forticloud_access_token: '{{ forticloud_access_token }}'
    action: update
    serial_number: FGTEXAMPLE12345
    device:
      deviceSN: FGTEXAMPLE12345
      deviceType: FortiGate
      provisionStatus: provisioned
      provisionTarget: FortiManagerCloud
      region: Europe
"""

RETURN = r"""
result:
  description: >-
    API response; null when a write is skipped or has an empty response.
  returned: always
  type: raw
"""


def validate(module):
    """
    Validate operation-specific arguments before opening a session.
    """
    p = module.params
    action = p["action"]
    allowed = {
        "list": {"filters"},
        "get": {"serial_number", "filters"},
        "firmware_profiles": {"serial_number", "region"},
        "update": {"serial_number", "device"},
        "update_batch": {"devices"},
    }[action]
    for key in {"serial_number", "region", "filters", "device", "devices"} - allowed:
        if p[key] is not None:
            module.fail_json(msg=key + " is not valid for action=" + action)
    if action in ("get", "firmware_profiles", "update") and not p["serial_number"]:
        module.fail_json(msg="serial_number is required")
    if action == "firmware_profiles" and not p["region"]:
        module.fail_json(msg="region is required")
    filters = p["filters"] or {}
    permitted = (
        {"useCache"}
        if action == "get"
        else {"provisionStatus", "deviceType", "deviceSN", "useCache"}
    )
    if set(filters) - permitted:
        module.fail_json(msg="Unsupported device query filter")
    items = (
        [p["device"]]
        if action == "update"
        else p["devices"] if action == "update_batch" else []
    )
    if action in ("update", "update_batch"):
        if not items or any(
            not isinstance(d, dict)
            or not all(d.get(k) for k in ("deviceSN", "deviceType", "provisionStatus"))
            for d in items
        ):
            module.fail_json(
                msg="Each device requires deviceSN, deviceType and provisionStatus"
            )
        if any(
            d["provisionStatus"] not in ("provisioned", "unprovisioned") for d in items
        ):
            module.fail_json(msg="provisionStatus must be provisioned or unprovisioned")
        if action == "update" and items[0]["deviceSN"] != p["serial_number"]:
            module.fail_json(msg="device.deviceSN must match serial_number")
        if action == "update_batch" and any(
            len({d.get(k) for d in items}) != 1
            for k in ("deviceType", "provisionStatus", "provisionTarget", "region")
        ):
            module.fail_json(
                msg="Batch devices must share deviceType, provisionStatus, provisionTarget and region"
            )


def execute(module, client):
    """
    Send the selected API request or report a skipped write in check mode.
    """
    p = module.params
    action = p["action"]
    path = "/devices"
    if action in ("get", "firmware_profiles", "update"):
        path += "/" + quote(p["serial_number"], safe="")
    if action == "firmware_profiles":
        path += "/regions/" + quote(p["region"], safe="") + "/firmwareprofiles"
    write = action in ("update", "update_batch")
    if write and module.check_mode:
        return dict(changed=True, result=None)
    result = client.request(
        "PUT" if write else "GET",
        path,
        p["account_id"],
        params=p["filters"],
        payload=(
            p["device"]
            if action == "update"
            else p["devices"] if action == "update_batch" else None
        ),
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
                action=dict(
                    type="str",
                    choices=[
                        "list",
                        "get",
                        "firmware_profiles",
                        "update",
                        "update_batch",
                    ],
                    default="list",
                ),
                account_id=dict(type="int"),
                serial_number=dict(type="str"),
                region=dict(type="str"),
                filters=dict(type="dict"),
                device=dict(type="dict"),
                devices=dict(type="list", elements="dict"),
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
