# Development

[Back to README](../README.md)

`netauto.fortiztp` provides two modules for the FortiZTP Cloud API v2.
The collection is independent of `netauto.forticloud`.

## Development setup

CI validates Python 3.12, 3.13 and 3.14 with Ansible Core 2.21.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install 'ansible-core>=2.21,<2.22' 'requests>=2.31.0,<3.0.0' \
  'pytest>=7.4' 'PyYAML>=6.0'
python3 -m pytest -q tests/unit
python3 tools/check_collection.py
```

Module sources are in `plugins/modules`, authentication and transport in
`plugins/module_utils`, shared connection documentation in
`plugins/doc_fragments`, and example playbooks in `playbooks`. Imports use the
`ansible_collections.netauto.fortiztp` namespace. The API contract informed the resource operations and examples.

Tests simulate API responses and exercise documentation and release behavior.
The collection check builds and installs an archive into a temporary directory,
loads both module documents, and syntax-checks the example playbooks. These
checks do not contact FortiZTP. A live test requires suitable API credentials.
Writes are explicit operations and are not idempotent; check mode skips writes.

## Builds and releases

```sh
ansible-galaxy collection build --output-path dist
```

The archive is `netauto-fortiztp-VERSION.tar.gz`. GitHub Actions runs Python,
YAML and Ansible lint, unit tests and collection checks. Successful validation
on `main` prepares a GitHub Release; see [Releases](releases.md). Local checks
do not push or publish anything.
