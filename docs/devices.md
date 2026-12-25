# Device provisioning

[Back to README](../README.md)

## Inventory

Configure API credentials in [device_inventory.yml](../playbooks/device_inventory.yml)
and run:

```sh
ansible-playbook playbooks/device_inventory.yml --ask-vault-pass
```

The API returns devices in `result.data`. The `devices` module also
supports exact device and firmware profile reads; see the [module reference](modules.md).

## Provision devices

In [device_provisioning.yml](../playbooks/device_provisioning.yml), configure
`fortiztp_device_serials`, `fortiztp_device_type`, the complete FortiManager
`sn` and the desired region. The playbook lists existing FortiManagers, requires
one serial match, extracts its OID and submits one batch. All devices in that
batch share type, target and region.

```sh
ansible-playbook playbooks/device_provisioning.yml --ask-vault-pass
```

## Unprovision devices

In [device_unprovisioning.yml](../playbooks/device_unprovisioning.yml), set the
serial list and device type, then run:

```sh
ansible-playbook playbooks/device_unprovisioning.yml --ask-vault-pass
```

## Verification and check mode

Both playbooks show state before the write and poll each device afterwards,
using `useCache: false`. The default is 12 attempts at five-second intervals,
configurable through `fortiztp_poll_retries` and `fortiztp_poll_delay`.
Provisioning accepts `provisioned` or `incomplete` when the target and
FortiManager OID match; unprovisioning checks for `unprovisioned`. The API can
report `incomplete` with `Pending FortiGate call home`: this confirms the
reported assignment, not completed deployment. Timeout fails the play. The
summary displays status, message, substatus, target and OID from the subsequent
device read. Inspect timestamps and service status for deployment completion.

Writes are explicit, non-idempotent requests. Check mode still performs reads,
but skips the write and subsequent verification. Confirm the current API state
before retrying a write whose outcome is uncertain. These example workflows
have not been validated end-to-end against the live service.
