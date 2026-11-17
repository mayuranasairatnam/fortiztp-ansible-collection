# FortiManager and scripts

[Back to README](../README.md)

## FortiManager example

[manage_fortimanager.yml](../playbooks/manage_fortimanager.yml) lists existing
FortiManagers and their OIDs, creates an entry using `fortiztp_metadata`, and
then deletes the entry identified by `fortiztp_oid`.

**The tasks run in sequence.** The delete task uses the explicitly configured
OID; it does not automatically select the entry created earlier. Configure both
values and inspect the tasks before running the full playbook. FortiManager
metadata requires `sn` and `ip`; `scriptOid` is optional.

## Other settings operations

The `settings` module exposes list, get, create, update and delete for
both `fortimanagers` and `scripts`. It also reads or uploads script content.
For scripts, the supplied specification requires `oid` and `name` in metadata;
for update, the data OID must match the requested OID. See the
[module reference](modules.md) and `ansible-doc` for parameters and examples.

Script content can contain secrets. Apply `no_log: true` to content read,
upload and subsequent tasks that handle the returned data. Writes are explicit
and non-idempotent; check mode skips them.
