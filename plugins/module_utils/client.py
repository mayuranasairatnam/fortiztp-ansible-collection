"""Shared FortiZTP authentication and HTTP transport."""

import requests


def common_argument_spec():
    """
    Connection arguments shared by every module.
    """
    return dict(
        forticloud_username=dict(type="str"),
        forticloud_password=dict(type="str", no_log=True),
        forticloud_access_token=dict(type="str", no_log=True),
        forticloud_client_id=dict(type="str"),
        validate_certs=dict(type="bool", default=True),
        timeout=dict(type="int", default=30),
    )


def connection_options(module):
    """
    Validate transport configuration before opening a session.
    """
    if module.params["timeout"] <= 0:
        module.fail_json(msg="timeout must be greater than zero")
    token = module.params["forticloud_access_token"]
    username = module.params["forticloud_username"]
    password = module.params["forticloud_password"]
    if token and (username or password):
        module.fail_json(msg="Use either an access token or API user credentials")
    if not token and not (username and password):
        module.fail_json(
            msg="An access token or both API username and password are required"
        )
    return dict(
        validate_certs=module.params["validate_certs"], timeout=module.params["timeout"]
    )


def api_error_details(data, token=None):
    """
    Extract API messages and codes without exposing the complete response body.
    """
    if not isinstance(data, dict):
        return {}
    secrets = [token] if token else []

    def collect(value):
        """
        Find echoed secret values so they can also be masked inside messages.
        """
        if isinstance(value, dict):
            for key, item in value.items():
                if (
                    key.lower().replace("_", "")
                    in {
                        "token",
                        "accesstoken",
                        "refreshtoken",
                        "password",
                        "cloudkey",
                        "licenseregistrationcode",
                        "registrationcode",
                        "licensekey",
                        "licensefile",
                        "additionalinfo",
                    }
                    and isinstance(item, str)
                    and item
                ):
                    secrets.append(item)
                collect(item)
        elif isinstance(value, list):
            for item in value:
                collect(item)

    collect(data)
    error = data.get("error")
    candidates = [data.get("message")]
    if isinstance(error, dict):
        candidates.append(error.get("message"))
    assets = data.get("assets")
    if isinstance(assets, list):
        candidates.extend(a.get("message") for a in assets if isinstance(a, dict))
    messages = []
    for message in candidates:
        if not isinstance(message, str) or not message.strip():
            continue
        for secret in sorted(set(secrets), key=len, reverse=True):
            message = message.replace(secret, "[REDACTED]")
        if message not in messages:
            messages.append(message)
    details = {"api_messages": messages} if messages else {}
    if type(data.get("status")) is int:
        details["api_status"] = data["status"]
    if isinstance(error, dict) and type(error.get("errorCode")) is int:
        details["api_error_code"] = error["errorCode"]
    return details


class FortiCloudOrgSession(requests.Session):
    """
    Use one TLS policy and a finite timeout for all HTTP methods.
    """

    def __init__(self, validate_certs=True, timeout=30):
        super().__init__()
        self.verify = validate_certs
        self.timeout = timeout

    def request(self, method, url, **kwargs):
        kwargs.setdefault("timeout", self.timeout)
        kwargs["verify"] = self.verify
        # Mutating POST requests are never automatically retried.
        kwargs["allow_redirects"] = False
        return super().request(method, url, **kwargs)


class FortiCloudOrgClient:
    """Authenticate and close the FortiCloud API session."""

    service = "fortiztp"
    oauth_client_id = None

    def __init__(self, validate_certs=True, timeout=30):
        self.host = "support.fortinet.com"
        self.session = FortiCloudOrgSession(validate_certs, timeout)
        self.api_token = None

    def login(self, username=None, password=None, client_id=None, access_token=None):
        """
        Use a supplied bearer token or obtain an OAuth token from FAC.
        """
        if access_token:
            self.api_token = access_token
            return
        response = self.session.post(
            "https://customerapiauth.fortinet.com/api/v1/oauth/token",
            json=dict(
                username=username,
                password=password,
                client_id=client_id or self.oauth_client_id or self.service,
                grant_type="password",
            ),
            headers={"Content-Type": "application/json"},
        )
        response.raise_for_status()
        if response.status_code != 200:
            raise ValueError("Unexpected OAuth response status")
        data = response.json()
        if not isinstance(data, dict):
            raise ValueError(
                "OAuth response must be an object containing an access token"
            )
        self.api_token = data.get("access_token")
        if not isinstance(self.api_token, str) or not self.api_token:
            raise ValueError("OAuth response did not contain an access token")

    def logout(self):
        """
        Clear local credentials and close transport; no revocation API is specified.
        """
        self.api_token = None
        self.session.close()


def authenticate(client, module):
    """
    Authenticate using shared module options.
    """
    client.login(
        username=module.params["forticloud_username"],
        password=module.params["forticloud_password"],
        client_id=module.params["forticloud_client_id"],
        access_token=module.params["forticloud_access_token"],
    )


def fail_request(module, error):
    """
    Report useful status without echoing credentials or server response bodies.
    """
    if isinstance(error, requests.exceptions.RequestException):
        response = getattr(error, "response", None)
        status = response.status_code if response is not None else "unavailable"
        details = getattr(error, "api_details", {})
        messages = details.get("api_messages", [])
        reason = (
            "; ".join(messages)
            if messages
            else "check connectivity, permissions and quotas"
        )
        module.fail_json(
            msg=f"FortiCloud API request failed (HTTP {status}): {reason}",
            **details,
        )
    module.fail_json(msg=f"Invalid FortiCloud API response: {error}")
