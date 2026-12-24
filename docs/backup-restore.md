# Backup and Restore

<!-- agent-hint
covers: files to back up, restore onto a fresh install, fleet copies
source: OpenVoiceOS/ovos-config:ovos_config/locations.py, OpenVoiceOS/ovos-config:ovos_config/models.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/util/scheduled_events/store.py, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-installer:docs/services.md, OpenVoiceOS/ovos-docker:compose/docker-compose.server.yml, JarbasHiveMind/HiveMind-core:hivemind_core/config.py, JarbasHiveMind/hivemind-websocket-client:hivemind_bus_client/identity.py, TigreGotico/json_database:json_database/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/backup-restore.md
see: locations-ref.md
-->

!!! abstract "In a nutshell"
    Two kinds of state matter on an OVOS device: installed packages, and the files in a
    user's config, data and state directories. The steps below back up and restore those
    files. See [Staged Upgrades and Rollback](staged-upgrades.md#staged-upgrades-and-rollback)
    for the package side.

## Backup and restore

```mermaid
flowchart TD
    Backup["Copy config, data<br/>and state files"] --> Store[Store backup<br/>securely]
    Store -.-> Install[Install OVOS<br/>on new machine]
    Install --> Stop["systemctl --user stop<br/>ovos.service"]
    Stop --> CopyBack[Copy the files<br/>back into place]
    CopyBack --> Restart["systemctl --user start<br/>ovos.service"]
    Restart --> Probe[Re-run readiness probe]
```

*Diagram:* The flow starts at the copy of the config, data and state files and ends at re-running the readiness probe, and the stored backup branches off to a new machine before the service is stopped, restored, and restarted.

Two kinds of state matter on an OVOS device: the packages that are installed, and the files in
a user's config, data and state directories. The staged-upgrade recipe covers packages, see
[Staged Upgrades and Rollback](staged-upgrades.md). This section covers the files.

| What | Path | Source |
|---|---|---|
| User config (`mycroft.conf`), may hold plaintext secrets | `~/.config/mycroft/mycroft.conf` | [Locations](locations-ref.md#path-constants) |
| System config (fleet-wide layer, if you use one) | `/etc/mycroft/mycroft.conf` | [Locations](locations-ref.md#path-constants), [one config for many devices](production-operations.md#one-config-for-many-devices-the-system-config-layer) |
| Per-skill settings | `~/.config/mycroft/skills/<skill_id>/settings.json` | [Skill Settings: Storage Location](skill-settings.md#storage-location) |
| Per-skill persistent files | `~/.local/share/mycroft/filesystem/skills/<skill_id>/` | [Filesystem Access: Storage Path](skill-filesystem.md#storage-path) |
| Scheduled events | `~/.config/mycroft/schedule.json` | [Scheduled Events](scheduler-service.md) |
| Your own personas, which can hold API keys | `~/.config/ovos_persona/` | [Personas](personas.md) |
| [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) client identity | `~/.config/hivemind/` | [HiveMind docs](https://jarbashivemind.github.io/HiveMind-community-docs/) |
| HiveMind server configuration, client database and certificates | `~/.config/hivemind-core/`, `~/.local/share/hivemind-core/`, `~/.local/share/hivemind/` | [HiveMind docs](https://jarbashivemind.github.io/HiveMind-community-docs/) |

!!! warning "Alpha channel only"
    With [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client) 2.11.0a1 or later,
    the scheduled events file is `~/.local/state/mycroft/schedule.json`. A stable install keeps
    it in `~/.config/mycroft/`. The backup commands below copy both locations.

`~/.config/mycroft` and `~/.local/share/mycroft` are the effective defaults under the standard
XDG layout. Both move together if `OVOS_CONFIG_BASE_FOLDER` renames the `mycroft` subdirectory
system-wide (see [Locations](locations-ref.md#environment-variable-influence)).

### Backup recipe

!!! note "Container installs use other paths"
    The commands on this page are for the `virtualenv` install method and for raspOVOS. An
    [ovos-installer](ovos-installer.md) install with the `containers` method has no
    `ovos.service`. Its configuration, personas and data are in `~/ovos/config` and
    `~/ovos/share`. HiveMind containers also use `~/hivemind/`. The Docker volume
    `ovos_local_state` holds the state directory. A HiveMind server keeps its configuration and
    client database in the volumes `hivemind_core_config` and `hivemind_core_share`. Stop the
    containers that `docker ps` lists, copy those folders and volumes, and start the containers
    again. See [Docker Deployment](docker-deployment.md).

A copy is enough — none of this needs a database dump. Stop the assistant first. On a HiveMind
server, also stop the HiveMind server service, and start it again after the copy.

```bash
systemctl --user stop ovos.service
BACKUP_DIR=~/ovos-backup-$(date +%F)
mkdir -p "$BACKUP_DIR"
cp -a ~/.config/mycroft "$BACKUP_DIR/config"
cp -a ~/.local/share/mycroft "$BACKUP_DIR/data"
# Files outside the two mycroft directories. Paths that do not exist are skipped.
for item in .config/ovos_persona .config/hivemind .config/hivemind-core \
            .local/share/hivemind-core .local/share/hivemind \
            .local/state/mycroft/schedule.json; do
  [ -e ~/"$item" ] && echo "$item"
done | tar -C ~ -cf "$BACKUP_DIR/extra.tar" -T -
[ -f /etc/mycroft/mycroft.conf ] && cp /etc/mycroft/mycroft.conf "$BACKUP_DIR/system-mycroft.conf"
systemctl --user start ovos.service
```

Copy the backup folder to storage that is not on the device.

An [ovos-installer](ovos-installer.md) install with Raspberry Pi tuning has system-scope units.
There, use `sudo systemctl stop ovos.service` and `sudo systemctl start ovos.service` in the
steps on this page. On macOS, use `ovos stop ovos` and `ovos start ovos`.

!!! warning "Do not copy `mycroft.conf` while the assistant is running"
    `LocalConf.store()` in [`ovos-config`](https://github.com/OpenVoiceOS/ovos-config)
    truncates the file and then streams JSON into it, without writing to a temporary file and
    renaming, so there is a window in which `mycroft.conf` on disk is half-written. A `cp`
    that lands in that window copies a truncated file, and the backup then looks fine until
    the day you restore it.

    Per-skill `settings.json` has the same window on a stable install. There,
    `JsonStorage.store()` in [`json_database`](https://github.com/TigreGotico/json_database)
    0.10 writes into the file directly.
    [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) writes a skill's settings
    on the first run of the skill and when remote settings arrive. It also writes changed
    settings after an event handler and at shutdown. A live copy usually works, which is
    exactly what makes the failure hard to trace. Stop the service instead.

!!! warning "Alpha channel only"
    With `json_database` 1.0.4a1 or later, `JsonStorage.store()` writes a temporary file in
    the same directory and swaps it in with `os.replace` (atomic). A reader of
    `settings.json` then sees the old file or the new one. `mycroft.conf` keeps its window.

If you cannot take the downtime, copy to a snapshot of the filesystem (LVM, btrfs, ZFS)
and back that up, rather than copying the live directories.

`mycroft.conf` can contain plaintext API keys and tokens (see
[Privacy & Security: mycroft.conf can contain plaintext secrets](privacy-security.md#mycroftconf-can-contain-plaintext-secrets)).
Persona files can hold API keys too, and the HiveMind identity file holds the client password.
Store the backup with the same care you'd give the original files, and never commit it to a
public repository.

### Restore onto a fresh install

1. [Install OVOS](ovos-installer.md) normally on the new machine, and confirm the stock
    assistant works before restoring anything, so a restore problem is not confused with an
    install problem.
2. Stop the services: `systemctl --user stop ovos.service`. On a HiveMind server, also stop the
    HiveMind server service.
3. Copy the backup folder from your storage to the new device. Set `BACKUP_DIR` to the path of
    that folder, then copy the files back into place, over the freshly-installed defaults:

    ```bash
    BACKUP_DIR=~/ovos-backup-YYYY-MM-DD
    cp -a "$BACKUP_DIR/config/." ~/.config/mycroft/
    cp -a "$BACKUP_DIR/data/." ~/.local/share/mycroft/
    tar -C ~ -xpf "$BACKUP_DIR/extra.tar"
    if [ -f "$BACKUP_DIR/system-mycroft.conf" ]; then
      sudo mkdir -p /etc/mycroft
      sudo cp "$BACKUP_DIR/system-mycroft.conf" /etc/mycroft/mycroft.conf
    fi
    ```

4. Restart: `systemctl --user start ovos.service`. On a HiveMind server, also start the
    HiveMind server service. Then re-run the
    [readiness probe](production-operations.md#knowing-when-the-assistant-is-actually-ready)
    before relying on the device.

### Across a fleet

The recipe above is per device, and it takes each device down for the length of a copy. Run
it the same way you roll out an upgrade: one canary first, restored and verified end to end,
then the rest — see [Staged Upgrades and
Rollback](staged-upgrades.md#staged-upgrades-and-rollback) for that pattern. Verify each
device's [readiness probe](production-operations.md#knowing-when-the-assistant-is-actually-ready)
individually. A restore that succeeded on the canary can still fail on a device whose
hardware config differs.

Each device holds its own state: `mycroft.conf` (and `runtime.conf` on the alpha channel), the
skills' settings and persistent files, and the other items in the table above that the device uses. Anything
fleet-wide belongs in the system config layer instead (`/etc/mycroft/mycroft.conf`, see
[one config for many devices](production-operations.md#one-config-for-many-devices-the-system-config-layer)),
which you back up once rather than 40 times.

Skills themselves are not part of this backup. They are Python packages, reinstalled the same
way they were installed originally (see [Skill Installer](skill-installer.md) or your own
provisioning step). Only their settings and persisted files travel with the config/data
backup above.

---
**Read next:** [Staged Upgrades and Rollback](staged-upgrades.md)
**Related:** [Production Operations](production-operations.md) · [Privacy & Security](privacy-security.md) · [Rolling Back an OVOS Upgrade](release-rollback.md)
