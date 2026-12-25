# FortiZTP Ansible Collection

[<img src="docs/assets/octicons/download-16.svg" width="16" height="16" alt=""> Download Collection](https://github.com/mayuranasairatnam/fortiztp-ansible-collection/releases/latest) · [<img src="docs/assets/octicons/book-16.svg" width="16" height="16" alt=""> Installation](#installation)

[<img src="docs/assets/octicons/bug-16.svg" width="16" height="16" alt=""> Report a Bug](https://github.com/mayuranasairatnam/fortiztp-ansible-collection/issues/new?title=Bug%3A%20) · [<img src="docs/assets/octicons/light-bulb-16.svg" width="16" height="16" alt=""> Request a Feature](https://github.com/mayuranasairatnam/fortiztp-ansible-collection/issues/new?title=Feature%3A%20) · [<img src="docs/assets/octicons/git-pull-request-16.svg" width="16" height="16" alt=""> Contribute](CONTRIBUTING.md)

---

Author: **Mayuran Asairatnam** · Collection: **netauto.fortiztp**

Automate FortiZTP device provisioning and settings with Ansible. Manage devices,
FortiManager metadata and scripts using two modules and example playbooks.

## Automation scope

All module names use the `netauto.fortiztp` prefix.

| Module | Purpose | Check mode |
| --- | --- | --- |
| `devices` | List or read devices, inspect firmware profiles and provision or unprovision devices | Yes |
| `settings` | List, read, create, update or delete FortiManager and script metadata; read or upload script content | Yes |

Writes are explicit, are not idempotent and report changed when submitted. Check
mode skips writes; reads still run. Device and metadata dictionaries use the
field names in the supplied FortiZTP API specification. See the
[module reference](docs/modules.md) and [device provisioning](docs/devices.md)
for operation details and limitations.

### Limits and quotas

The supplied API specification states a limit of 2,000 calls per hour. Reads,
including retries while polling device state, consume API calls. The collection
does not coordinate quotas across playbook runs or API clients.

## Authentication methods

The API host is fixed and TLS verification is enabled by default. Authenticate
with API credentials or an OAuth bearer token. The OAuth client ID defaults to
`fortiztp` and can be overridden. Organization IAM users must provide an
`account_id`; Local IAM users may omit it. See [authentication](docs/authentication.md) for configuration and permissions.

## Installation

1. Download a collection `.tar.gz` from [Latest release](https://github.com/mayuranasairatnam/fortiztp-ansible-collection/releases/latest), or build with `ansible-galaxy collection build --output-path dist`.
2. Install it with `ansible-galaxy collection install netauto-fortiztp-VERSION.tar.gz`.
3. Install `requests` on the host executing the modules.
4. Copy the chosen example playbook, edit its inline `vars:` block and store credentials in Ansible Vault.
5. Run the relevant [device](docs/devices.md) or [FortiManager](docs/settings.md) playbook.

See [Installation and configuration](docs/installation.md) for setup instructions.

## Playbooks

| Playbook | Purpose |
| --- | --- |
| [device_inventory.yml](playbooks/device_inventory.yml) | Read FortiZTP device inventory. |
| [device_provisioning.yml](playbooks/device_provisioning.yml) | Provision FortiZTP devices. |
| [device_unprovisioning.yml](playbooks/device_unprovisioning.yml) | Unprovision FortiZTP devices. |
| [manage_fortimanager.yml](playbooks/manage_fortimanager.yml) | Manage FortiZTP FortiManagers. |

## Compatibility and validation

Local checks simulate device and settings requests. Check mode skips writes, but submitting a write again can repeat the operation. See [Development, tests and releases](docs/development.md).

### FortiZTP transition to FortiManagement Cloud

Fortinet states that, from November 2, 2026, the FortiZTP portal redirects to
FortiManagement Cloud for provisioning. Existing deployments continue to operate
without reprovisioning, and provisioning history moves to FortiManagement Cloud
audit logs. Fortinet advised exporting a separate history copy before the transition.

The FortiZTP API remains available after the transition, but Fortinet plans to
deprecate it in favor of the FortiManagement Cloud provisioning API and will
communicate migration details separately. See [Fortinet's transition notice](https://docs.fortinet.com/document/fortiztp/latest/administration-guide/208067/fortiztp-transition-to-fortimanagement-cloud).

## Tested environments

| Component | Validation scope |
| --- | --- |
| FortiZTP API | Simulated API responses. No live service version is documented. |

## Documentation

| Guide | Contents |
| --- | --- |
| [Installation](docs/installation.md) | Requirements, installation and first run |
| [Authentication and API access](docs/authentication.md) | API credentials, tokens, scope and transport |
| [Module reference](docs/modules.md) | Module operations, inputs and check mode |
| [Device provisioning](docs/devices.md) | Inventory, provisioning, unprovisioning and state checks |
| [FortiManager and scripts](docs/settings.md) | Settings operations, OIDs and script content |
| [Development](docs/development.md) | Source layout and local validation |
| [Releases](docs/releases.md) | Automatic versions, release assets and retries |

## Contributing and license

This project is independently developed and maintained. It is not affiliated with, sponsored by, or endorsed by the vendors of the products it integrates with.

See the [Contributing Guidelines](CONTRIBUTING.md) and [Code of Conduct](CODE_OF_CONDUCT.md).

Licensed under [GPL-2.0-or-later](LICENSE). Copyright (C) 2026 Mayuran Asairatnam. The collection archive includes the license text. Device and service subscriptions are separate. This software is provided without warranty.

[GitHub Octicons](https://github.com/primer/octicons) are licensed under [MIT](docs/assets/octicons/LICENSE).
