# Authentication and API access

[Back to README](../README.md)

## Required account and permissions

The supplied API specification requires `accountId` for Organization IAM API
users. Pass the target account as `account_id`, or as `fortiztp_account_id` in
the examples. Local IAM users may omit it. The API user needs the appropriate
FortiZTP permissions for the requested read or write.

## Authentication methods

Use `forticloud_username` and `forticloud_password`, or supply
`forticloud_access_token`. Password and token are mutually exclusive with the
other authentication method. Store credentials in Ansible Vault.

The collection requests an OAuth token from
`https://customerapiauth.fortinet.com/api/v1/oauth/token` with the password grant.
The client ID defaults to `fortiztp`; override `forticloud_client_id` when the
credential file specifies a different value. Each module authenticates separately;
tokens are not cached. An externally supplied token must be valid for FortiZTP.

## Connection settings

Requests use `https://fortiztp.forticloud.com/public/api/v2`, with TLS
verification enabled and a 30-second timeout by default. `validate_certs` and
`timeout` can be configured in each module.

## API endpoints

OAuth requests go to `customerapiauth.fortinet.com`. Device and settings requests use `https://fortiztp.forticloud.com/public/api/v2`.

## Error handling and password protection

Avoid sharing tokens, passwords or sensitive API responses when reporting errors.

## Troubleshooting

HTTP errors can originate from the
OAuth endpoint or FortiZTP; check credentials, client ID, scope and permissions.
