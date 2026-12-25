# Running OVOS in Production

<!-- agent-hint
covers: systemd units, readiness probe, logs, fleet configuration and metrics for OVOS in production
source: OpenVoiceOS/raspOVOS:overlays/base_ovos/home/ovos/.config/systemd/user/ovos.service, OpenVoiceOS/ovos-installer:ansible/roles/ovos_services/templates/virtualenv/ovos-core.service.j2, OpenVoiceOS/ovos-skill-boot-finished:__init__.py, OpenVoiceOS/ovos-utils:ovos_utils/process_utils.py, OpenVoiceOS/ovos-utils:ovos_utils/log.py, OpenVoiceOS/ovos-utils:ovos_utils/log_parser.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py, OpenVoiceOS/ovos-config:ovos_config/config.py, OpenVoiceOS/ovos-core:ovos_core/__main__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: observability.md
-->

!!! abstract "In a nutshell"
    A single OVOS assistant on your desk needs almost no care and feeding. Running many of
    them (a fleet of kiosks, a house full of satellite devices, a product built on top of
    OVOS) is a different job. You need services that restart themselves when they crash,
    a way to know the assistant is actually ready before you rely on it, logs you can ship
    somewhere central, and a safe way to upgrade a device (and undo the upgrade if it goes
    wrong) without physically touching it. The pieces for that job are: systemd units, a readiness probe, log locations, staged upgrades with
    rollback, and how to run one shared speech backend for many thin clients. It assumes you
    are already comfortable with [installing OVOS](ovos-installer.md) and the
    [release channels](release-channels.md).

!!! tip "When to read this"
    One assistant on your desk needs almost none of this. Read
    [Privacy & Security](privacy-security.md) instead. Several devices, a shared backend, or
    an assistant you don't sit next to: keep reading here.

---

## Keep services running: systemd units

OVOS itself does not manage process supervision. That is left to the OS. On Linux, the virtualenv
method of [`ovos-installer`](ovos-installer.md)
([repository](https://github.com/OpenVoiceOS/ovos-installer)) and the
[raspOVOS](install-raspovos.md) image use **systemd user units** for this. On a Raspberry Pi
with performance tuning, `ovos-installer` writes system units instead. On macOS, it uses
`launchd`. The examples below follow
the layout raspOVOS uses (`overlays/base_ovos/home/ovos/.config/systemd/user/` in the
[raspOVOS](https://github.com/OpenVoiceOS/raspOVOS) repository), rewritten for an install
built from PyPI. The core service units of raspOVOS call files that exist only inside its image
(a Rust messagebus and `/usr/libexec` wrapper scripts). For this reason, they are not copied here
verbatim.

A top-level dummy target groups all the OVOS services so you can start/stop/enable the whole
stack as one unit:

```ini title="~/.config/systemd/user/ovos.service"
[Unit]
Description=OVOS A.I. Software stack.

[Service]
Type=oneshot
ExecStart=/bin/true
RemainAfterExit=yes

[Install]
WantedBy=default.target
```

Each real service is `PartOf=ovos.service` and `WantedBy=ovos.service`, so `systemctl --user
restart ovos.service` cascades to all of them, but each can also be restarted individually. One
restart has a side effect: `ovos-core.service` below has `Requires=ovos-messagebus.service`, so a
restart of the messagebus unit also restarts `ovos-core`:

```ini title="~/.config/systemd/user/ovos-messagebus.service"
[Unit]
Description=OVOS Messagebus
PartOf=ovos.service
After=ovos.service

[Service]
UMask=002
ExecStart=%h/.venvs/ovos/bin/ovos-messagebus
Restart=on-failure

[Install]
WantedBy=ovos.service
```

The [`ovos-messagebus`](https://github.com/OpenVoiceOS/ovos-messagebus) package installs that
console script. raspOVOS runs a Rust
reimplementation from `/usr/local/bin/ovos_rust_messagebus` instead, which is built into the
image and is not on PyPI, so a from-scratch deployment uses the Python one above.

```ini title="~/.config/systemd/user/ovos-core.service"
[Unit]
Description=Open Voice OS - Core (skills)
PartOf=ovos.service
Requires=ovos.service ovos-messagebus.service
After=ovos.service ovos-messagebus.service

[Service]
WorkingDirectory=%h/.venvs/ovos
ExecStart=%h/.venvs/ovos/bin/ovos-core
Restart=on-failure
RestartSec=5s

[Install]
WantedBy=ovos.service
```

[`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) has no reload signal. To apply a change
that needs a restart, use `systemctl --user restart ovos-core.service`.

For a device with a microphone and a speaker, add three more units. Give each one
`PartOf=ovos.service`, `After=ovos-messagebus.service`, `Restart=on-failure` and
`WantedBy=ovos.service`:

| Unit | `ExecStart=` |
|---|---|
| `ovos-audio.service` | `%h/.venvs/ovos/bin/ovos-audio` |
| `ovos-listener.service` | `%h/.venvs/ovos/bin/ovos-dinkum-listener` |
| `ovos-phal.service` | `%h/.venvs/ovos/bin/ovos_PHAL` |

Except for `ovos.service`, the service units above set no `Type=`, so systemd uses `Type=simple`. With
`Type=simple`, systemd calls a unit active as soon as the process starts, which is
well before the skills finish loading. raspOVOS avoids that with a `Type=notify` unit running
an image-specific wrapper that signals readiness once skills are actually up. Without such a
wrapper, treat "active" as "the process started" and use a readiness probe for anything that
must wait for the stack to answer.

If you are writing your own unit for a custom service (a skill runner, a persona server, a
thin-client bridge), the pattern worth keeping is:

- `Restart=on-failure`: restart on crash, not on a clean stop.
- `StartLimitInterval=` / `StartLimitBurst=`: give up (rather than loop forever) after
  repeated failures in a short window, so a broken deploy doesn't spin your CPU.
- `PartOf=`/`After=` the messagebus unit for anything that needs a live bus connection at
  startup.

`After=` only orders unit *start*. It says nothing about whether the messagebus is actually
accepting connections yet, and it says nothing about what happens when the bus unit *restarts*
later. See [Bus restart / reconnect behavior](bus-reconnect.md#bus-restart-reconnect-behavior) for
what a dependent service's existing bus connection does when that happens (short version: it
reconnects on its own with backoff, so `Restart=on-failure` on the messagebus unit is enough.
You do not need to also restart every dependent service).

```bash
systemctl --user daemon-reload
systemctl --user enable ovos.service ovos-messagebus.service ovos-core.service
systemctl --user start ovos.service
systemctl --user status ovos-core.service
journalctl --user -u ovos-core.service -f
```

Enable each service unit by name. `WantedBy=ovos.service` takes effect only when you enable the
unit itself. If you add the audio, listener and PHAL units, enable them too.

!!! note "System vs user units"
    The units above are **user** units (`~/.config/systemd/user/`). raspOVOS runs its user units
    as the `ovos` user. `ovos-installer` runs its user units as the user who started the
    installer. Both also install the admin PHAL service as a system unit that runs as root.
    `ovos-installer` does this only for the `ovos` and `listener` profiles. To start OVOS before
    any user logs in, keep the user units and run `loginctl enable-linger <user>`. raspOVOS and
    the user units of `ovos-installer` use this setting.

    System units in `/etc/systemd/system/` need changes to the files above. Add `User=<user>`
    and `Environment=HOME=/home/<user>` to each service. Replace every `%h` with `/home/<user>`.
    For a service that plays or records audio, also set
    `Environment=XDG_RUNTIME_DIR=/run/user/<uid>`. Then use `systemctl enable` without `--user`.

!!! warning "Start one copy of each service"
    OVOS services have no single-instance guard. A second copy does not stop the first one. A
    second messagebus cannot use the port that the first one holds. A second copy of another
    service connects to the same bus and answers the same messages again. Stop the systemd unit
    before you start that service by hand:

    ```bash
    systemctl --user stop ovos-core.service
    ```

---

## Knowing when the assistant is actually ready

Each service except the messagebus keeps a status (started, alive, ready, error or stopping) and
answers queries about it. The status does not send a message when it changes. The one exception is
`ovos-core`, which sends `mycroft.skills.initialized` one time, immediately before its `skills`
status becomes ready. Send `mycroft.<name>.is_alive` or `mycroft.<name>.is_ready`. The reply topic
adds `.response`, and its data is `{"status": true}` or `{"status": false}`. Names include `skills`
(`ovos-core`), `voice`, `audio`, `PHAL`, `gui_service` and `media`.

The [`ovos-skill-boot-finished`](https://github.com/OpenVoiceOS/ovos-skill-boot-finished) skill
asks each service that it is configured to wait on. It emits `mycroft.ready` when all of them
report ready. It emits the message again after each later `mycroft.ready.check`. This is the
signal to use in health checks, readiness probes, or an `ExecStartPost` step. "Is the process
running" says nothing about whether the voice pipeline can hear and answer you.

!!! note "Requires the boot-finished skill to be installed"
    `mycroft.ready` is emitted by a skill, not by `ovos-core` itself. It is pulled in by the
    `skills-audio` [extra](release-channels.md#what-are-ovos-extras)
    (`ovos-core[skills-audio]`) and is installed by default on most full setups, but a from-scratch,
    headless, or minimal install must include it explicitly for the readiness probe below to
    ever get a response.

A minimal readiness probe using
[`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client) (see
[Bus Service](bus-service.md)):

```python
#!/home/ovos/.venvs/ovos/bin/python
from ovos_bus_client import MessageBusClient
from ovos_bus_client.message import Message

bus = MessageBusClient()
bus.run_in_thread()
response = bus.wait_for_response(
    Message("mycroft.ready.check"), reply_type="mycroft.ready", timeout=30
)
bus.close()
if response is None:
    raise SystemExit("OVOS did not report ready within 30s")
print("OVOS is ready")
```

Save that as `/usr/local/bin/ovos-ready-probe`. Change the path in the first line to the Python of
your OVOS venv. Then make the file executable with
`sudo chmod +x /usr/local/bin/ovos-ready-probe`.

Each check that succeeds makes the skill play the ready sound and say that it is ready. Set
`speak_ready` and `ready_sound` to `false` on a device that you probe. To probe without this side
effect, ask one service:
`bus.wait_for_response(Message("mycroft.skills.is_ready"), timeout=30)`. The reply data is
`{"status": true}` when `ovos-core` is ready.

To run the probe as a post-start check, add this line to a unit:

```ini
ExecStartPost=-/usr/local/bin/ovos-ready-probe
```

A failed `ExecStartPost=` command without the `-` prefix makes the unit fail, and systemd stops
the service. The skills can take longer than 30 s to load. With the `-` prefix, a failed probe
does not stop the service. You can also run the probe from a timer (see
[Observability](observability.md)).

!!! warning "Timeout, not certainty"
    `wait_for_response` returns `None` on timeout. It does not raise. Always check for `None`.
    A bare `response.data` on a timed-out call raises `AttributeError`, not a clean failure.

!!! danger "The 30s timeout only applies once connected"
    `wait_for_response` calls `emit()` internally to send the request. In `ovos-bus-client`
    releases before 2.11.15a1 (stable 1.5.0 included), `emit()` waits with **no timeout** when the
    bus was never reachable. A probe that runs before the messagebus is up then hangs instead of
    failing after 30s. This can happen at `ExecStartPost`. `systemd` then waits until
    `TimeoutStartSec` (90 s by default) and fails the unit, also with the `-` prefix. Add a
    bus-reachability check (e.g. a plain socket connect) before calling `wait_for_response`.

!!! warning "Alpha channel only"
    From `ovos-bus-client` 2.11.15a1, `emit()` waits at most 20 s for the connection and then drops
    the message, so this probe can take about 50 s to fail.

### Headless devices: choosing what "ready" means

[`ovos-skill-boot-finished`](https://github.com/OpenVoiceOS/ovos-skill-boot-finished) is the
skill that actually answers `mycroft.ready.check` and decides what to wait for, via its
`ready_settings` setting. By default it waits for `skills` plus every installed skill to
report ready. For a server or a device with no GUI/audio you usually want to name only the
services that actually apply:

```json title="~/.config/mycroft/skills/ovos-skill-boot-finished.openvoiceos/settings.json"
{
  "ready_settings": ["skills", "voice", "audio"],
  "speak_ready": false,
  "ready_sound": false
}
```

- `skills` is the skill loader of `ovos-core`.
- `voice` is `ovos-dinkum-listener`. Leave it out on a text-only or server node.
- `audio` is `ovos-audio`. Leave it out if there is no speaker.
- `speak_ready` and `ready_sound` control the spoken "ready" message and the sound. Both default
  to `true`.

!!! warning "Alpha channel only"
    The default list of `ovos-skill-boot-finished` 0.9.5a1 and later does not have the skills in
    `skills.blacklisted_skills`.

`network` and `internet` are also accepted `ready_settings` entries. Any service with an OVOS
`ProcessStatus` can be named by its status key, for example `PHAL`, `gui_service` (ovos-gui) or
`media` (ovos-media). `gui_connected` waits for the `mycroft.gui.available` message. See
[Skill Runtime Requirements](skill-runtime-requirements.md) for more about readiness.

!!! warning "Alpha channel only"
    From `ovos-gui` 1.6.0a1, no component sends `mycroft.gui.available`. With such a release,
    `gui_connected` needs `ovos-skill-boot-finished` 0.9.5a1 or later, which also asks `ovos-gui`
    if a GUI client is connected. With an older skill, the device never reports ready. The entry
    also needs a GUI adapter that reports its clients. The Qt adapter
    `ovos-legacy-mycroft-gui-plugin` does not report them (see
    [Connection status](gui-adapters.md#connection-status)). The stable
    `ovos-gui` sends the message when a GUI client connects, or at start when its GUI extension
    preloads.

!!! warning "`mycroft.ready` only covers what you list"
    `mycroft.ready` only tracks the components named in `ready_settings`. By default that is `skills` and each
    installed skill (see [Headless devices](#headless-devices-choosing-what-ready-means)); `voice` and `audio` count only when listed. It does **not** track the GUI or the media daemon unless you add
    `gui_service` or `media` yourself. That means a fleet can report "ready"
    while the screen is stuck (see [GUI status](gui-status.md)) or the media daemon
    (see [ovos-media](ovos-media.md)) is non-functional. The health check simply never asked
    about them.

---

## Log locations and shipping them out

OVOS services write rotating log files under `$XDG_STATE_HOME/mycroft/<service>.log`
(typically `~/.local/state/mycroft/`) by default — even with no `logging` section in
`mycroft.conf`. Check that directory first if you can't find a log file. A `logging`
section overrides the location and rotation:

```json
{
  "logging": {
    "logs": {
      "max_bytes": 50000000,
      "backup_count": 6
    }
  }
}
```

Leave `path` out of `logs` to keep the default directory. If you set `path`, write an absolute
path that the service user can write to, for example `/var/log/ovos`. OVOS does not expand `~` or
environment variables in this value.

Each service gets its own file named after it (`skills.log`, `bus.log`, `audio.log`,
`voice.log`, `gui.log`, ...).

[`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils) also ships a small CLI, `ovos-logs`,
for navigating those files without hunting through each one by hand:

```bash
ovos-logs show -l skills            # page through skills.log (uses $PAGER/less)
ovos-logs slice -l bus -l skills -f ~/incident.log   # extract bus+skills; add -s "<date time>" to set the start
ovos-logs slice -s "01-12-2023" -u "01-12-2023 17:00" # slice a specific window
ovos-logs list -e -x -l skills      # show errors and exceptions from skills.log
ovos-logs reduce -s 1000000         # trim every log down to ~1MB (keep the tail)
```

Without `-s`, `slice` starts at the last service start only when `skills.log` contains DEBUG
messages. At the default log level, it starts at the first line of `skills.log`. `list` does not
filter by time: it reads each log from its first line. It checks the values of `-s` and `-u`, but
does not use them to select lines. See
[CLI tools](cli-tools.md#reading-the-logs-ovos-logs) for more about these commands.

For centralized log shipping (many devices to one place), point a standard log-forwarding
agent (Vector, Fluent Bit, Promtail, `rsyslog`) at the log directory, or redirect the systemd
unit's stdout to the journal (the default) and ship `journalctl` output instead. OVOS itself
does not include a log-shipping client.

---

## Backup and restore

Two kinds of state matter on an OVOS device: the packages that are installed, and everything
under a user's config/data directories. The full backup recipe, the restore-onto-fresh-install
steps, and the exact config/data paths are on their own page:
**[Backup and Restore](backup-restore.md)**.

---

## Updating a device or a fleet

Upgrading safely means freezing the current package set before you touch anything, so you can
roll back with `--force-reinstall` if the upgrade misbehaves. The single-device recipe, the
fleet canary pattern, and how to detect a partially-failed rollback are on their own
page: **[Staged Upgrades and Rollback](staged-upgrades.md)**.

!!! warning "Check the breaking-change reference before any version jump"
    An upgrade that crosses release eras can hit renamed config keys, changed skill
    APIs, and removed bus topics. Before upgrading, go straight to
    [For Device & Fleet Operators](updating-deployers.md), the deployer page of the
    [Updating from Older OVOS](updating-from-older-ovos.md) hub, and read forward from
    your current era. If you maintain custom skills or plugins, see
    [Version-Compatible Skills & Plugins](version-compat-guide.md).

---

## One config for many devices: the system config layer

OVOS reads configuration from several layered files, [merged in order](config.md) so that a
more specific file overrides a more general one. The layer meant for fleet-wide, admin-managed
settings is the **system config**. Its default path is below. The environment variable
`MYCROFT_SYSTEM_CONFIG` changes the path:

```text
/etc/mycroft/mycroft.conf
```

This file sits below each user's own `~/.config/mycroft/mycroft.conf`, so per-device
overrides still win, but anything you don't override there comes from the system file. This
is the layer to drop settings into via configuration management (Ansible, a Debian package
postinst, a golden image) rather than hand-editing every device's user config. For example,
pin the same wake word and STT/TTS servers across an entire fleet.

`ready_settings` is not a `mycroft.conf` key. Put it in the `settings.json` of
`ovos-skill-boot-finished` on each device (see [Skill Settings](skill-settings.md)).

To stop a device from overriding a setting, list the key in `system.protected_keys.user` of the
system config. Write a nested key with `:`, for example `websocket:host`. A `system` section in the
distribution config takes priority over the one in the system config. See
[Protected Keys and System Restrictions](config.md#protected-keys-and-system-restrictions).

!!! warning "Alpha channel only"
    A prerelease `ovos-config` also reads `runtime.conf`, the file where OVOS saves its own runtime
    changes. The `user` list does not apply to that file. To stop it from overriding the setting,
    also list the key in `system.protected_keys.assistant` of the system config.

---

## Thin clients + a shared speech backend

Several low-power devices, each running a full `ovos-core`, all pointed at one shared
machine doing the heavy STT/TTS inference over HTTP: see
[Satellites: Thin clients + a shared speech backend](satellites.md#thin-clients-a-shared-speech-backend)
for the compose files, the config keys, and the container networking caveats.

---

## Security hardening

Which ports OVOS binds by default, what has auth, what needs a firewall rule before it
leaves localhost, and the [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/)
([hivemind-core](https://github.com/JarbasHiveMind/hivemind-core)) alternative to opening the bus
directly: see [Production Hardening](production-hardening.md).

---

## Observability

OVOS has no built-in dashboard. Day-to-day debugging leans on
[`ovos-busmon`](https://github.com/OpenVoiceOS/ovos-busmon) (a live bus monitor) and the logs
described above. Fleet-wide alerting is something you build yourself on top of the readiness
probe. The full picture, including a ready-to-adapt `systemd` timer for polling the readiness
probe, is on its own page: **[Observability](observability.md)**.

!!! warning "Alpha channel only"
    `ovos-core` has a Prometheus metrics endpoint that is off by default. Install the release that
    has it with `pip install -U --pre ovos-core`. Set `OVOS_METRICS_ENABLED=true` in the
    environment of the service. Then scrape `http://127.0.0.1:9474/metrics` for the latency of
    utterance processing and intent matching. `OVOS_METRICS_HOST` and `OVOS_METRICS_PORT` change
    the address.

---
**Read next:** [Privacy & Security](privacy-security.md)
**Related:** [Backup and Restore](backup-restore.md) · [Staged Upgrades and Rollback](staged-upgrades.md) · [Observability](observability.md) · [STT Server](stt-server.md) · [Updating from Older OVOS](updating-from-older-ovos.md) · [HiveMind](hivemind-agents.md) · [Release Channels](release-channels.md)
