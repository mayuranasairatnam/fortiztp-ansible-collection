"""FortiZTP request routing, validation, and check mode."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from ansible_collections.netauto.fortiztp.plugins.modules import (
    devices,
    settings,
)
from ansible_collections.netauto.fortiztp.plugins.module_utils.fortiztp import (
    FortiZTPClient,
)


def module(**values):
    defaults = dict(
        action="list",
        account_id=None,
        serial_number=None,
        region=None,
        filters=None,
        device=None,
        devices=None,
        resource="scripts",
        oid=None,
        data=None,
        content=None,
    )
    defaults.update(values)
    result = SimpleNamespace(params=defaults, check_mode=False)

    def fail_json(**kwargs):
        raise ValueError(kwargs["msg"])

    result.fail_json = fail_json
    return result


def test_device_path_and_account_scope():
    client = Mock()
    m = module(
        action="firmware_profiles",
        serial_number="FGT/1",
        region="Europe west",
        account_id=12,
    )
    devices.validate(m)
    devices.execute(m, client)
    client.request.assert_called_once_with(
        "GET",
        "/devices/FGT%2F1/regions/Europe%20west/firmwareprofiles",
        12,
        params=None,
        payload=None,
    )


def test_batch_requires_same_target():
    m = module(
        action="update_batch",
        devices=[
            dict(
                deviceSN="one",
                deviceType="FortiGate",
                provisionStatus="provisioned",
                provisionTarget="FortiManager",
            ),
            dict(
                deviceSN="two",
                deviceType="FortiGate",
                provisionStatus="provisioned",
                provisionTarget="FortiGateCloud",
            ),
        ],
    )
    with pytest.raises(ValueError, match="share"):
        devices.validate(m)


def test_check_mode_skips_upload():
    m = module(action="upload_content", oid=42, content="secret")
    m.check_mode = True
    client = Mock()
    settings.validate(m)
    assert settings.execute(m, client) == dict(changed=True, result=None)
    client.request.assert_not_called()


def test_upload_is_multipart_and_account_scoped():
    client = FortiZTPClient()
    client.api_token = "token"
    response = Mock(status_code=200, content=b"{}")
    response.json.return_value = {}
    client.session.request = Mock(return_value=response)
    client.request("PUT", "/setting/scripts/42/content", 123, content="script")
    args, kwargs = client.session.request.call_args
    assert args == (
        "PUT",
        "https://fortiztp.forticloud.com/public/api/v2/setting/scripts/42/content",
    )
    assert kwargs["params"] == {"accountId": 123}
    assert kwargs["files"]["file"] == ("script.txt", "script", "text/plain")
    assert kwargs["headers"]["Authorization"] == "Bearer token"


def test_credentials_default_to_fortiztp_client_id():
    client = FortiZTPClient()
    response = Mock(status_code=200)
    response.json.return_value = {"access_token": "token"}
    client.session.post = Mock(return_value=response)
    client.login(username="user", password="secret")
    assert client.session.post.call_args.kwargs["json"]["client_id"] == "fortiztp"
    assert client.api_token == "token"


def test_credentials_allow_client_id_override():
    client = FortiZTPClient()
    response = Mock(status_code=200)
    response.json.return_value = {"access_token": "token"}
    client.session.post = Mock(return_value=response)
    client.login(username="user", password="secret", client_id="custom")
    assert client.session.post.call_args.kwargs["json"]["client_id"] == "custom"
