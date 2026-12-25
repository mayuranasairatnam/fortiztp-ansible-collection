"""Transport for the FortiZTP v2 API."""

from ansible_collections.netauto.fortiztp.plugins.module_utils.client import (
    FortiCloudOrgClient,
    api_error_details,
)
import requests


class FortiZTPClient(FortiCloudOrgClient):
    """
    Send FortiZTP v2 requests using the shared authentication and transport.
    """

    def request(
        self, method, path, account_id=None, params=None, payload=None, content=None
    ):
        """
        Send an authenticated request and return JSON or script content.
        """
        if not self.api_token:
            raise ValueError("Authentication is required before API requests")
        query = dict(params or {})
        if account_id is not None:
            query["accountId"] = account_id
        kwargs = {
            "params": query,
            "headers": {
                "Authorization": "Bearer " + self.api_token,
                "Accept": "application/json",
            },
        }
        if payload is not None:
            kwargs["json"] = payload
        if content is not None:
            kwargs["files"] = {"file": ("script.txt", content, "text/plain")}
        response = self.session.request(
            method, "https://fortiztp.forticloud.com/public/api/v2" + path, **kwargs
        )
        try:
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            try:
                error.api_details = api_error_details(response.json(), self.api_token)
            except ValueError:
                error.api_details = {}
            raise
        if not 200 <= response.status_code < 300:
            raise ValueError("Unexpected FortiZTP response status")
        if not response.content:
            return None
        if path.endswith("/content") and method == "GET":
            return response.text
        return response.json()

