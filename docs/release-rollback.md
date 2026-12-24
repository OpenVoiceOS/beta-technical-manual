# Rolling Back an OVOS Upgrade

<!-- agent-hint
covers: pin or roll back one package or a whole install
source: OpenVoiceOS/ovos-installer:ansible/roles/ovos_virtualenv/tasks/venv.yml, OpenVoiceOS/ovos-installer:ansible/roles/ovos_containers/tasks/composer.yml, OpenVoiceOS/ovos-docker:README.md, OpenVoiceOS/ovos-releases:constraints-testing.txt
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/release-rollback.md
see: staged-upgrades.md
-->

!!! abstract "In a nutshell"
    A [release channel](release-channels.md) bounds versions going forward. It does not
    remember what you actually had installed before an upgrade. Freeze a
    known-good package set before you upgrade. If an upgrade misbehaves, roll the whole stack
    back, or pin or roll back just one package.

!!! warning "Installed with `ovos-installer`? Know your method first"
    The `uv pip` commands here apply to the **`virtualenv`** install method of
    [`ovos-installer`](ovos-installer.md). Run them inside that venv. Activate it first:
    `source ~/.venvs/ovos/bin/activate`.

    The activate script of that venv sets `UV_CONSTRAINT` to the constraints file of your
    channel, from [ovos-releases](https://github.com/OpenVoiceOS/ovos-releases). That file
    rejects a version below the channel floor. So start each rollback command with
    `env -u UV_CONSTRAINT`.

    To restart one component, restart its own unit, for example `ovos-listener.service`. The
    umbrella `ovos.service` restarts all the OVOS units except `ovos-phal-admin.service`.
    That one is always a system unit: restart it with
    `sudo systemctl restart ovos-phal-admin.service`. If you enabled tuning on a
    Raspberry Pi, the installer made system units: use `sudo systemctl restart` without
    `--user`. On macOS, use `ovos restart <name>`, for example `ovos restart ovos-listener`.

    On a **`containers`** install, see
    [Rolling back a container install](#rolling-back-a-container-install).

---

## Pinning or rolling back a single package

The [freeze/force-reinstall pattern](#rolling-back) below rolls back your *entire*
environment. If only one package regressed, you don't need the sledgehammer. Pin
just that package instead:

```bash
env -u UV_CONSTRAINT uv pip install "ovos-stt-plugin-whisper==<old-version>"
```

That pin lives only in the installed environment. A later upgrade of the package, for example
with `uv pip install --upgrade`, replaces it with a newer version that the channel allows.

A re-run of `ovos-installer` upgrades the packages that it installs, so it replaces a pin on
one of them. The installer does not read your own constraints file. Pin such a package again
after you re-run the installer.

If you use a local constraints file (see [Release Channels: Offline and mirrored
installs](release-channels.md#offline-and-mirrored-installs)), record the pin there in the
same step.

A copy of a channel file can already have a line for the package. A resolver applies all the
lines of one package together, so remove that line before you add the pin:

```bash
sed -i.bak '/^ovos-stt-plugin-whisper[<>=!~]/d' ~/ovos-constraints.txt
echo "ovos-stt-plugin-whisper==<old-version>" >> ~/ovos-constraints.txt
env -u UV_CONSTRAINT uv pip install -c ~/ovos-constraints.txt "ovos-stt-plugin-whisper==<old-version>"
```

Either way, you need to know what the old, working version was. Get it from your frozen
snapshot with `grep ovos-stt-plugin-whisper /etc/ovos/known-good-<date>.txt` (see [Rolling
Back](#rolling-back) below), or, if you didn't freeze one, from `uv pip show
ovos-stt-plugin-whisper` run *before* you upgraded.

Pinning the package alone is not enough. A process that already loaded the broken version
keeps it in memory until it restarts. Restart the service that loads that package before you
consider the rollback complete.

For a Speech-to-Text (STT) plugin, run `systemctl --user restart ovos-listener.service`. With
system units, run `sudo systemctl restart ovos-listener.service`.

!!! note "A release channel isn't a maturity guarantee"
    Picking the `stable` channel bounds *versions*, not the maturity of every plugin that
    channel resolves. See [Maturity Scale: a release channel is not a maturity
    guarantee](maturity.md) for what "stable
    channel" does and doesn't promise.

---

## Rolling Back

Constraints files bound a channel's versions, but they don't record what *you* actually had
installed before an upgrade. Before you upgrade anything that you care about, freeze the working set:

```bash
sudo install -d -o "$USER" /etc/ovos          # once per device
uv pip freeze > /etc/ovos/known-good-$(date +%F).txt
```

One dated file per freeze, at one absolute path, on every device — the same convention
[Staged Upgrades and Rollback](staged-upgrades.md#staged-upgrades-and-rollback) uses for a
fleet. Keep it out of your home directory: a rollback is often needed exactly when the
account, the venv, or the whole home directory is what went wrong.

To go back to the frozen set, install the frozen file. `--force-reinstall` installs each
listed package again, which also repairs damaged files:

```bash
env -u UV_CONSTRAINT uv pip install --force-reinstall -r /etc/ovos/known-good-<date>.txt
```

This command does not remove a package that the upgrade added. To remove those packages too,
sync the venv to the file. `sync` uninstalls each package that the file does not list:

```bash
env -u UV_CONSTRAINT uv pip sync /etc/ovos/known-good-<date>.txt
```

See [Staged Upgrades and Rollback](staged-upgrades.md#staged-upgrades-and-rollback)
for the same pattern applied across a fleet of devices rather than one machine. If the
rollback needs more than package versions, for example your device's `mycroft.conf` or a
skill's `settings.json` was also damaged, see the [backup and restore
recipe](backup-restore.md#backup-recipe) instead.

!!! tip "Moving to a newer OS image"
    Flashing a fresh OS image (a [raspOVOS](https://github.com/OpenVoiceOS/raspOVOS) release,
    a Raspberry Pi OS build) wipes the disk. Back up first with the
    [backup and restore recipe](backup-restore.md#backup-recipe). The recipe writes to your
    home directory, so copy the backup directory to a different machine or drive before you
    flash. If you use `/etc/mycroft/mycroft.conf`, copy that file too. Then restore onto the
    new image.

---

## Rolling back a container install

Each channel image also has a dated tag, `<channel>-YYYYMMDD`. The
[ovos-docker tag table](https://github.com/OpenVoiceOS/ovos-docker#tags) describes it as an
immutable copy of a channel tag, for rollbacks.

A build can rebuild only some images, so not every image has a tag for every date. A weekly
rebuild starts on Monday (UTC) for each channel and builds all the OpenVoiceOS images, so
start with a Monday date.

The installer puts the compose files in `/tmp/ovos-docker/compose` and runs them as the
project `ovos`. A `satellite` install is different: it runs
[hivemind-docker](https://github.com/JarbasHiveMind/hivemind-docker) as the project
`hivemind`, from `/tmp/hivemind-docker/compose`.

The steps below are for the other profiles, with Docker. They do not cover a Podman install.

List the compose files of the project, then set the dated tag in `.env`:

```bash
docker compose ls
cd /tmp/ovos-docker/compose
sudo sed -i "s/^VERSION=.*/VERSION='testing-YYYYMMDD'/" .env
docker compose -p ovos -f docker-compose.yml -f docker-compose.skills.yml pull
docker compose -p ovos -f docker-compose.yml -f docker-compose.skills.yml up -d
```

Replace `testing-YYYYMMDD` with your channel and date. In both `docker compose -p` commands,
give one `-f` for each file that `docker compose ls` shows. If `pull` reports a missing tag,
use a different date.

A `server` or `listener` install also runs
[HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) images,
`hivemind-listener` and `hivemind-cli`. Their dated tags do not always match the dates of the
OpenVoiceOS images, so pick a date that both sets of images have.

A plain `up -d` starts every service in the files that you give. The installer can start only
a part of `docker-compose.skills-extra.yml`: the Home Assistant skill, or the other extra
skills. If you give that file, remove each container that you did not have before with
`docker rm -f <container>`.

A re-run of the installer is not a rollback. It sets `VERSION` back to the channel and pulls
the newest images. If `/tmp` was cleared, for example by a reboot, re-run the installer to get
the compose files back. Then set the dated tag again.

---
**Read next:** [Release Channels](release-channels.md)
**Related:** [Production Operations](production-operations.md) · [Maturity Scale](maturity.md) · [Offline and mirrored installs](release-channels.md#offline-and-mirrored-installs) · [Docker deployment](docker-deployment.md) · [ovos-installer](ovos-installer.md) ([repository](https://github.com/OpenVoiceOS/ovos-installer)) · [Updating from older OVOS: config changes](updating-deployers.md)
