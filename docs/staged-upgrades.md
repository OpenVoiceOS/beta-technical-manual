# Staged Upgrades and Rollback

<!-- agent-hint
covers: upgrade one device or a fleet in stages with a rollback point
source: OpenVoiceOS/ovos-releases:constraints-testing.txt, OpenVoiceOS/ovos-core:pyproject.toml, OpenVoiceOS/ovos-installer:docs/services.md, OpenVoiceOS/ovos-installer:ansible/roles/ovos_virtualenv/tasks/venv.yml, OpenVoiceOS/ovos-installer:ansible/roles/ovos_containers/defaults/main.yml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/staged-upgrades.md
see: release-rollback.md
-->

!!! abstract "In a nutshell"
    Upgrading OVOS safely means freezing the current package set before you touch anything, so
    you can force-reinstall it if the upgrade misbehaves. The recipes cover a single
    device and a fleet, plus the fleet-wide canary pattern.

## Updating a single device

The [staged-upgrade recipe](#staged-upgrades-and-rollback) below is written for a fleet, but
the same steps apply to a single, standalone device with the fleet-specific parts dropped:
back up the config, freeze the current package set, upgrade, and verify.

!!! warning "Installed with `ovos-installer`? Know your method first"
    Every `pip`/`uv pip` command below assumes the **`virtualenv`** install method,
    run **inside that venv**. Activate it first: `source ~/.venvs/ovos/bin/activate`. The
    `ExecStart` line of the `ovos-core.service` unit also shows the path. The umbrella
    `ovos.service` is a no-op meta unit, so check a component unit.

    The commands on this page use user systemd units. On a Raspberry Pi with the installer's
    tuning option (on by default), the units are system units. There, use
    `sudo systemctl cat ovos-core.service` and `sudo systemctl restart ovos.service`.
    On macOS the installer uses `launchd`, so use `ovos restart ovos`.

    With the **`containers`** method (Docker or Podman), pip on the host changes nothing.
    Update by [re-running the installer](ovos-installer-scenarios.md). Answer no to the
    uninstall question and yes to the update question. The installer keeps your method, pulls
    the images and recreates the containers that changed. Do not run a bare
    `docker compose up -d`. The installer uses its own project name and set of compose files.
    The project is `ovos`, or `hivemind` on a
    [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellite.
    The compose files are in `/tmp/ovos-docker/compose`, or `/tmp/hivemind-docker/compose`
    on a satellite. See [Running OVOS in Containers](docker-deployment.md).

    To check what you have installed, see
    [Checking what you have installed](release-channels.md#checking-what-you-have-installed).

```bash
# 1. Back up config and freeze the current package set, in case you need to go back
sudo install -d -o "$USER" /etc/ovos          # once per device
cp ~/.config/mycroft/mycroft.conf ~/.config/mycroft/mycroft.conf.bak-$(date +%F)
uv pip freeze > /etc/ovos/known-good-$(date +%F).txt

# 2. Upgrade on the channel this device already uses: stable, testing or alpha
CHANNEL=testing
uv pip install --upgrade "ovos-core[mycroft]" "setuptools<82" \
    -c https://raw.githubusercontent.com/OpenVoiceOS/ovos-releases/refs/heads/main/constraints-$CHANNEL.txt

# 3. Restart and re-run the readiness probe (see below) before declaring success
systemctl --user restart ovos.service
```

`ovos-installer` installs only the `testing` or `alpha` channel. Set `CHANNEL` to the channel
of the device. Another channel moves the packages to the version ranges of that channel. That
move can be a downgrade.

!!! warning "Alpha channel only"
    On the alpha channel, add `--prerelease=if-necessary` to the `uv pip install` command of
    step 2. This needs uv 0.12.0 or later. Check the version with `uv --version`.

This command upgrades `ovos-core`, its dependencies and the service packages of the `mycroft`
extra. It does not upgrade skills and plugins that are outside that dependency tree. Name the
extras that you installed, for example `"ovos-core[mycroft,plugins,skills-essential]"`. Also
name each package that you added by hand. On an `ovos-installer` device, you can instead
[run the installer again](ovos-installer-scenarios.md): decline the uninstall and accept the
update. The installer upgrades the packages that it installed, on the same channel.

If the upgrade misbehaves, roll back the same way as in the fleet recipe:
`env -u UV_CONSTRAINT uv pip install --force-reinstall -r /etc/ovos/known-good-<date>.txt`, then restart the service.
See [Staged upgrades and rollback](#staged-upgrades-and-rollback) for what `--force-reinstall`
does on rollback. See [Rolling Back an OVOS Upgrade: Pinning or rolling back a single
package](release-rollback.md#pinning-or-rolling-back-a-single-package) if only one package
regressed rather than the whole stack.

---

!!! warning "Check the breaking-change reference before any version jump"
    An upgrade that crosses release eras can hit renamed config keys, changed skill
    APIs, and removed bus topics. Before upgrading, go straight to
    [For Device & Fleet Operators](updating-deployers.md), the deployer page of the
    [Updating from Older OVOS](updating-from-older-ovos.md) hub, and read forward from
    your current era. If you maintain custom skills or plugins, see
    [Version-Compatible Skills & Plugins](version-compat-guide.md).

## Staged upgrades and rollback

```mermaid
flowchart LR
    Freeze["Freeze known-good<br/>packages<br/>(uv pip freeze)"] --> Canary[Upgrade one<br/>canary device]
    Canary --> Verify{Readiness probe +<br/>real voice check pass?}
    Verify -- yes --> Fleet[Upgrade the fleet to<br/>the canary versions]
    Verify -- no --> Rollback["--force-reinstall<br/>known-good,<br/>restart ovos.service"]
```

*Diagram:* The flow starts at freezing known-good packages and ends at either the fleet rollout or a rollback, and it branches on whether the canary device passes its readiness probe and real voice check.

See [Knowing when the assistant is actually ready](production-operations.md#knowing-when-the-assistant-is-actually-ready) for the readiness probe both recipes use.

[Release channels](release-channels.md) covers `stable`/`testing`/`alpha` constraints files.
For a fleet, the same mechanism gives you a controlled, reversible upgrade path:

If only a single package regressed, rolling back the whole stack is unnecessary. See
[Rolling Back an OVOS Upgrade: Pinning or rolling back a single
package](release-rollback.md#pinning-or-rolling-back-a-single-package) for how to pin that one
package and restart its service. Run the same commands on each device of the fleet.

!!! tip "Back up your configuration too"
    Package freezing protects the code. It does not protect your settings. Before an
    upgrade, also copy `~/.config/mycroft/mycroft.conf` somewhere safe. It can contain
    plaintext tokens and API keys (see [privacy-security](privacy-security.md#mycroftconf-can-contain-plaintext-secrets)),
    so store the backup with the same care you'd give the original file. See
    [Backup and Restore](backup-restore.md) for the full recipe.

```bash
# 1. Freeze exactly what's currently installed, in case you need to go back
sudo install -d -o "$USER" /etc/ovos          # once per device
uv pip freeze > /etc/ovos/known-good-$(date +%F).txt
cp ~/.config/mycroft/mycroft.conf ~/.config/mycroft/mycroft.conf.bak-$(date +%F)

# 2. Upgrade on the channel this device already uses: stable, testing or alpha
CHANNEL=testing
uv pip install --upgrade "ovos-core[mycroft]" "setuptools<82" \
    -c https://raw.githubusercontent.com/OpenVoiceOS/ovos-releases/refs/heads/main/constraints-$CHANNEL.txt

# 3. Restart and re-run the readiness probe (see above) before declaring success
systemctl --user restart ovos.service
```

The notes about the channel and the extras in [Updating a single device](#updating-a-single-device)
apply to this command too.

If the upgrade misbehaves, roll back to the frozen set:

```bash
env -u UV_CONSTRAINT uv pip install --force-reinstall -r /etc/ovos/known-good-YYYY-MM-DD.txt  # the file from step 1
systemctl --user restart ovos.service
```

The activate script of an `ovos-installer` venv sets `UV_CONSTRAINT` to the constraints file of
your channel. A frozen version below the minimum version in that file makes the install fail, so
the command removes the variable with `env -u UV_CONSTRAINT`.

`uv pip install -r` with the frozen file downgrades each package that the upgrade moved,
because the file pins an exact version. `--force-reinstall` also reinstalls the packages whose
version already matches. This rewrites files that an interrupted install can leave damaged.

!!! tip "Stage it on one device first"
    Constraints files change upstream, and they give version ranges. Roll an upgrade out to one
    canary device. Confirm that the readiness probe and a couple of real voice interactions
    succeed. Then freeze the canary with `uv pip freeze > canary.txt`. Copy `canary.txt` to
    each device. On each device, run the step 2 command with `-c canary.txt` in place of the
    URL. The packages that the command installs then get the versions that you tested.

!!! warning "Detecting a partially-failed rollback"
    `--force-reinstall` can itself be interrupted (network drop, disk full, `Ctrl-C`) partway
    through reinstalling the packages listed in the frozen file, leaving some packages back at
    the old pinned version and others still on the newer one. Compare the current environment
    against the frozen file to check:

    ```bash
    diff <(uv pip freeze | sort) <(sort /etc/ovos/known-good-YYYY-MM-DD.txt)
    ```

    Any line in the diff is a package that does not match the known-good snapshot. A `<` line
    comes from the environment, and a `>` line comes from the frozen file. For a package that
    the file lists, re-run the `--force-reinstall` rollback command before you restart the
    service.

    A package that the file does not list is a package that the upgrade added. `uv pip install -r`
    does not remove it. To make the environment match the file exactly, run
    `env -u UV_CONSTRAINT uv pip sync /etc/ovos/known-good-YYYY-MM-DD.txt`, then restart the service. Add
    `--reinstall` to rewrite every package.

    Also run `uv pip check` after an upgrade or a rollback. It reports installed packages whose
    declared requirements are not satisfied, which a partial rollback commonly causes.

---
**Read next:** [Rolling Back an OVOS Upgrade](release-rollback.md)
**Related:** [Production Operations](production-operations.md) · [Backup and Restore](backup-restore.md) · [Release Channels](release-channels.md) · [Updating from Older OVOS](updating-from-older-ovos.md) · [ovos-installer](ovos-installer.md) · [Running OVOS in Containers](docker-deployment.md)
**Source:** [ovos-installer](https://github.com/OpenVoiceOS/ovos-installer) · [ovos-releases](https://github.com/OpenVoiceOS/ovos-releases) · [ovos-core](https://github.com/OpenVoiceOS/ovos-core) · [ovos-docker](https://github.com/OpenVoiceOS/ovos-docker)
