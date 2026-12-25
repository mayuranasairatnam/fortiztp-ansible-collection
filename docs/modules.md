# Module reference

[Back to README](../README.md)

## Automation scope

Two modules use the `netauto.fortiztp` prefix. Both support check mode: reads
still run, while explicit writes are skipped and report a prospective change.
Writes do not reconcile existing state and are not idempotent.

## Connection and parameters

Both modules accept `account_id` and the shared connection parameters described
in [authentication](authentication.md). `result` contains the API response,
or null for an empty response or a write skipped in check mode. The exact
response shape depends on the operation. Use `ansible-doc` for complete options:

```sh
ansible-doc netauto.fortiztp.devices
ansible-doc netauto.fortiztp.settings
```

## Modules and results

### devices

| Action | Required input | Behavior |
| --- | --- | --- |
| `list` | None | List devices; optional `filters` use API field names |
| `get` | `serial_number` | Read one device; `useCache` can be supplied in `filters` |
| `firmware_profiles` | `serial_number`, `region` | Read available profiles |
| `update` | `serial_number`, `device` | Provision or unprovision one device |
| `update_batch` | `devices` | Submit one batch of device objects |

Each device object must contain `deviceSN`, `deviceType` and `provisionStatus`.
For writes, status must be `provisioned` or `unprovisioned`; the serial for an
individual update must match `serial_number`. Batch entries must share device
type, status, target and region. API JSON field names are case-sensitive.
See [device provisioning](devices.md) for examples and verification.

### settings

| Action | Required input | Behavior |
| --- | --- | --- |
| `list` | `resource` | List `fortimanagers` or `scripts` |
| `get` | `resource`, `oid` | Read metadata |
| `create` | `resource`, `data` | Create metadata |
| `update` | `resource`, `oid`, `data` | Update metadata |
| `delete` | `resource`, `oid` | Delete metadata |
| `get_content` | `resource: scripts`, `oid` | Read script content |
| `upload_content` | `resource: scripts`, `oid`, `content` | Upload script content |

FortiManager metadata requires `sn` and `ip`; script metadata requires `oid`
and `name` according to the supplied schema. For script updates, `data.oid`
must match the path OID. Script content may contain secrets: use task-level
`no_log: true` for reads and uploads, and protect subsequent tasks using it.

## Check mode and limitations

A skipped write does not establish that the device will accept the requested settings. Check inventory after provisioning.
