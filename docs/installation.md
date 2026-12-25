# Installation and configuration

[Back to README](../README.md)

## Requirements

- Python 3.12–3.14 and Ansible Core on the controller.
- Python `requests` on the host executing the modules.
- A FortiCloud API user with FortiZTP access, or a suitable bearer token.
- Network access to Fortinet's authentication and FortiZTP API endpoints.

## Install the collection

```sh
ansible-galaxy collection build --output-path dist
ansible-galaxy collection install dist/netauto-fortiztp-1.0.0.tar.gz
```

Use the version in `galaxy.yml` in the archive name. When replacing an installed
archive with the same version, add `--force`. For a shared workspace, the parent
repository's `collections/generate.py` builds the available collections.

## Configure the playbook

Edit the `vars:` block of an example under `playbooks/` and store credentials in
Ansible Vault. Organization IAM users must set `fortiztp_account_id`; Local IAM
users may omit it. For a device inventory:

```sh
ansible-playbook playbooks/device_inventory.yml --ask-vault-pass
```

See [authentication](authentication.md), [device provisioning](devices.md) and
[FortiManager settings](settings.md) before running writes.

## Connection settings

Use FortiCloud API credentials or a FortiZTP bearer token. Organization IAM users must specify the target account ID. See [connection settings](authentication.md#connection-settings).

## First run

Run the device inventory example and verify the target account before provisioning.

## Updates and migration

After an update, run `ansible-galaxy collection list netauto.fortiztp` and check which installation your playbook uses. Keep private variables outside the collection.

## TLS certificate verification

Keep certificate verification enabled. Check the hostname and trust chain on the execution host if a connection fails.
