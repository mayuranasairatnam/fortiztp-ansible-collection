# Development, tests and releases

[Back to README](../README.md)

`netauto.fortiztp` provides two modules for the FortiZTP Cloud API v2.
The collection is independent of `netauto.forticloud`.

## Source layout, tests and reproducible package build

### Development setup

CI validates Python 3.12, 3.13 and 3.14 with Ansible Core.

```sh
python3 -m venv .venv
source .venv/bin/activate
core_spec=$(awk -F"'" '/^requires_ansible:/ {print $2}' meta/runtime.yml)
python3 -m pip install "ansible-core${core_spec}" 'requests>=2.31.0,<3.0.0' \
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

## CI and releases

```sh
ansible-galaxy collection build --output-path dist
```

The archive is `netauto-fortiztp-VERSION.tar.gz`. GitHub Actions runs Python,
YAML and Ansible lint, unit tests and collection checks. Successful validation
on `main` prepares a GitHub Release; see [Releases](releases.md). Local checks
do not push or publish anything.

## Lint checks

The validation workflow runs Ruff on Python sources, yamllint on YAML files and Ansible Lint on the example playbooks. See `.github/workflows/ci.yml` at the repository root for the commands.
