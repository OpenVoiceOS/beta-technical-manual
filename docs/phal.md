# PHAL — Platform/Hardware Abstraction Layer

<!-- agent-hint
covers: the PHAL and AdminPHAL services, their install extras, plugin loading rules, PHAL config and a selection of PHAL plugins
source: OpenVoiceOS/ovos-PHAL:ovos_PHAL/service.py, OpenVoiceOS/ovos-PHAL:ovos_PHAL/admin.py, OpenVoiceOS/ovos-PHAL:pyproject.toml, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/phal.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/phal.py, OpenVoiceOS/ovos-utils:ovos_utils/process_utils.py, OpenVoiceOS/ovos-utils:ovos_utils/skill_installer.py, OpenVoiceOS/ovos-config:ovos_config/locations.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: phal-authoring.md
-->

!!! info "Maturity — Stable ⬤⬤⬤⬤◯"
    Established and production-ready, actively maintained. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    PHAL is how OpenVoiceOS talks to the physical device it runs on: things like volume controls, Wi-Fi setup, buttons, LEDs, and other hardware. It works through small add-ons (plugins) that each handle one piece of hardware and quietly run in the background, so the assistant can adjust the speaker volume or set up a network connection without you saying a word. Some hardware needs extra system permissions, so PHAL comes in a regular version and a privileged "admin" version. If you're building your own hardware and want to write a PHAL plugin for it, see [Building Hardware on OVOS](hardware-integrators.md). New to the terms? See the [Glossary](glossary.md).

PHAL (Platform/Hardware Abstraction Layer) provides a plugin-based system for integrating
hardware-specific and platform-level functionality into OVOS. PHAL plugins run inside a PHAL
service process, and the plugin base class is a thread. Each plugin receives the service's
OVOS [messagebus](bus-service.md) client at construction, and may listen to or emit any bus event.

---

??? abstract "Technical Reference"

    - `PHAL.start()` ([`ovos_PHAL/service.py:107`](https://github.com/OpenVoiceOS/ovos-PHAL/blob/dev/ovos_PHAL/service.py)): loads user-level plugins and reports `ProcessStatus` ready. `PHAL` is a plain object, not a thread.


    - `AdminPHAL.load_plugins()` ([`ovos_PHAL/admin.py:45`](https://github.com/OpenVoiceOS/ovos-PHAL/blob/dev/ovos_PHAL/admin.py)): discovery/validation for privileged/root-level plugins (`find_admin_plugins`).


    - `PHAL.load_plugins()` ([`ovos_PHAL/service.py:77`](https://github.com/OpenVoiceOS/ovos-PHAL/blob/dev/ovos_PHAL/service.py)): discovery and validation of user plugins via the [OVOS Plugin Manager (OPM)](plugin-manager.md) (`find_phal_plugins`).
    
    ---
    

## Overview

Two services are provided. Each discovers plugins from its own OPM entry-point group
and is launched by its own console script (`ovos_PHAL` / `ovos_PHAL_admin`):

| Service | OPM group | Console script | Config section | Default enable | Privilege |
|---|---|---|---|---|---|
| `PHAL` | `opm.phal` | `ovos_PHAL` | `mycroft.conf["PHAL"]` | Auto (validator + not `enabled: false`) | Current user |
| `AdminPHAL` | `opm.phal.admin` | `ovos_PHAL_admin` | `mycroft.conf["PHAL"]["admin"]` | Opt-in (`"enabled": true` required) | Root / privileged |

Both services come from [ovos-PHAL](https://github.com/OpenVoiceOS/ovos-PHAL). The package
installs no plugin by itself. An extra adds a set of plugins:

```bash
pip install ovos-PHAL
pip install "ovos-PHAL[linux]"   # alsa, system, network-manager, wallpaper-manager
```

The other extras are `mac`, `mk1`, `mk2` (hotkeys), `mk2dev` (the archived fan control
plugin) and `extras` (ipgeo, connectivity-events, oauth).

```text
┌───────────────────────────────────────────────────────────────────────┐
│  ovos-core  /  ovos-audio  /  skills                                  │
│           (OVOS MessageBus)                                           │
└──────────────────┬─────────────────────────────────────┬──────────────┘
                   │                                     │
┌──────────────────┴───────────────────┐  ┌──────────────┴──────────────┐
│  PHAL  (user process)                │  │  AdminPHAL  (root process)  │
│    ovos-PHAL-plugin-alsa             │  │    ovos-PHAL-plugin-system  │
│    ovos-PHAL-plugin-network-manager  │  │                             │
│    …                                 │  │                             │
└──────────────────────────────────────┘  └─────────────────────────────┘
```

!!! tip "Building your own PHAL plugin?"
    See [Writing PHAL Plugins](phal-authoring.md).

---

## PHAL Service

**Module:** `ovos_PHAL.service.PHAL`

```python
from ovos_PHAL import PHAL

phal = PHAL(
    config=None,      # dict from mycroft.conf["PHAL"], or None to auto-read
    bus=None,         # MessageBusClient; created automatically if None
    skill_id="PHAL",
    ready_hook=...,   # on_ready= also works; ready_hook= wins when you give both
    error_hook=...,   # the other hooks follow the same rule
    stopping_hook=...,
    started_hook=...,
    alive_hook=...,
    watchdog=lambda: None   # accepted and stored; the service does not call it
)
phal.start()     # load_plugins(), set ProcessStatus to ready
phal.shutdown()  # set ProcessStatus to stopping

```

`shutdown()` does not call `shutdown()` on the loaded plugins, and the two console scripts
do not call it either. A plugin that restores hardware state in `shutdown()` does not run
that code. When you embed `PHAL` in your own code, call `shutdown()` on each object in
`phal.drivers` first.

### Plugin loading rules

`load_plugins()` iterates over all plugins discovered via `find_phal_plugins()` (entry
point group `opm.phal`) and applies these rules in order:

1. **Admin section check**: if the plugin name is a key under `PHAL.admin`, `PHAL` skips
    it, whatever its `enabled` value. `AdminPHAL` loads it only when that entry has
    `"enabled": true` and the name is not also a key under `PHAL`. Put each plugin in one
    section only. When both services read an entry in both sections, neither loads the
    plugin. For example, `ovos-PHAL-plugin-system` and `ovos-PHAL-plugin-network-manager`
    register in both entry-point groups.

2. **Explicit disable**: if `config.get("enabled") is False`, skip.

3. **Validator**: if the plugin class has a `validator` attribute, call
    `plug.validator.validate(config)`:

    - Returns `True` → load
    - Returns `False` → silently skip (hardware not present)
    - Raises exception → skip, log error

4. **No validator**: defaults to enabled. Only `enabled: false` can disable.
    Note: the `PHALPlugin` base sets `validator = PHALValidator` by default, so most
    plugins do take the validator path. The default validator just returns
   `config.get("enabled", True) is True`. A subclass overrides `validate()` to add a
   real hardware probe.


5. **Instantiation**: `plug(bus=self.bus, config=config)`, stored in `self.drivers[name]`.
    If the constructor raises, the service logs the error, skips that plugin and still
    becomes `ready`.

### ProcessStatus lifecycle

`start()` and `shutdown()` drive a `ProcessStatus` object (`ovos-utils`) that other
services can query over the bus:

| State | When |
|---|---|
| `started` | `start()` called (`set_started()`) |
| `ready` | `load_plugins()` returned without raising (`set_ready()`) |
| `error` | Exception during `load_plugins()` (`set_error()`) |
| `stopping` | `shutdown()` called (`set_stopping()`) |

The `alive` callback exists in the hook map but `PHAL.start()` does not call
`set_alive()`. The status goes straight to `started` then `ready`.

To read the status, send `mycroft.PHAL.is_ready` or `mycroft.PHAL.is_alive` on the bus.
For AdminPHAL, send `mycroft.PHAL.admin.is_ready` or `mycroft.PHAL.admin.is_alive`. The
service answers on the `.response` topic with `{"status": true}` or `{"status": false}`.

### Plugin installs over the bus

!!! warning "Alpha channel only"
    The service runs its own `ServiceInstaller` (service name `ovos_PHAL`, or
    `ovos_PHAL_admin` for AdminPHAL), so PHAL plugins can be pip-installed into the PHAL
    process's own environment over the bus. Gated by `skills.installer.allow_pip` (off by
    default). See [Skill Installer](skill-installer.md) for the topics and the other services
    that do this.

    This needs ovos-PHAL 0.3.0a1 or later, which is a prerelease:
    `pip install -U --pre "ovos-PHAL>=0.3.0a1"`.

### Configuration

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-alsa": {},
    "ovos-PHAL-plugin-dotstar": {
      "enabled": true
    },
    "ovos-phal-plugin-connectivity-events": {
      "enabled": false
    }
  }
}

```

The key is the entry-point name of the plugin, and it is case-sensitive. It is not always
the same as the repository name. Examples are `ovos-phal-plugin-connectivity-events`,
`ovos-phal-plugin-ipgeo`, `ovos-phal-plugin-gpsd` and `ovos-phal-mk1`.

| Config key | Effect |
|---|---|
| `"enabled": false` | Explicitly disable this plugin (skipped before the validator runs) |
| `"enabled": true` | Passed to the validator. The default validator treats it as enabled, but a custom `validate()` can still skip on missing hardware |
| Any other keys | Passed as `config` to the plugin constructor |

Plugins with a passing validator and no `enabled: false` are loaded automatically.
No config entry is needed just to enable a plugin.

---

## AdminPHAL Service

**Module:** `ovos_PHAL.admin.AdminPHAL`

A subclass of `PHAL` that loads admin-privilege plugins. Run as `root` or with the
hardware capabilities required by its plugins.

```python
from ovos_PHAL import AdminPHAL

admin = AdminPHAL(
    config=None,
    bus=None,
    skill_id="PHAL.admin",
    # same ready_hook / error_hook / stopping_hook / started_hook / alive_hook / watchdog
    # hooks as PHAL above
)

```

[ovos-installer](ovos-installer.md) provides the system unit `ovos-phal-admin.service`. The
`mycroft.conf` that it writes enables `ovos-PHAL-plugin-system` under `PHAL.admin`.
The `ovos-PHAL` package ships no unit.

```bash

# Run it via its systemd unit, not casually/interactively as root, and confirm the
# bus is bound to localhost (see bus-service.md) before enabling any admin plugin: this
# is a root, bus-reachable process, and the bus itself is unauthenticated.
sudo ovos_PHAL_admin

```

### Key differences from `PHAL`

| | `PHAL` (user) | `AdminPHAL` (admin) |
|---|---|---|
| Entry point group | `opm.phal` | `opm.phal.admin` |
| Config section | `PHAL` | `PHAL.admin` |
| Default enable | Yes (validator + not `enabled: false`) | **No, requires `"enabled": true`** |
| Skip logic | Skips plugins in `admin_config` | Skips plugins in `user_config` |

### Security model

Admin plugins are intended for hardware requiring elevated permissions: I²C, SPI, GPIO,
system power management, thermal control. The explicit `enabled: true` requirement is a
security boundary. Installed-but-unconfigured admin plugins never run accidentally.
Skills and the core pipeline never run as root.

!!! danger "AdminPHAL plugins run enabled bus actions with root privilege"
    `AdminPHAL` receives the same **unauthenticated** [messagebus](bus-service.md) client
    as every other service. Construction takes a plain `MessageBusClient`, with no
    separate credential or capability check. If the bus is reachable, anyone who can emit
    bus messages can trigger any *enabled* admin plugin's actions, and those actions run
    with root privilege: for example, `ovos-PHAL-plugin-system` exposes reboot, shutdown
    and factory-reset over the bus. This is a stronger consequence of the bus's lack of
    authentication than "skills aren't sandboxed." It is root-equivalent remote control,
    not just assistant control. See [Privacy & Security](privacy-security.md) for the full
    trust-boundary picture.

### Configuration

`AdminPHAL` runs as root. It reads the merged [configuration](config.md) with the
environment of its service, so the install decides whether it reads your
`~/.config/mycroft/mycroft.conf`. Put the `PHAL.admin` section in
`/etc/mycroft/mycroft.conf`, which the user service also reads.

```json
{
  "PHAL": {
    "admin": {
      "ovos-PHAL-plugin-system": {
        "enabled": true,
        "use_external_factory_reset": true
      }
    }
  }
}

```

## Choosing Between PHAL and a [Skill](skill-design-guidelines.md)

| Use PHAL when… | Use a Skill when… |
|---|---|
| Low-level system or hardware integration | Voice interactions and user-facing features |
| No voice trigger needed, reacts to hardware events | Responds to user utterances |
| Needs to run at startup regardless of voice activity | Should only activate when invoked |
| Requires root (`AdminPHAL`) | Always runs unprivileged |

In some cases both are appropriate: a PHAL plugin for backend hardware support and a
skill as a voice frontend.

![Should you use a skill or a PHAL plugin?](img/phal_or_skill.png)

---

## Available Plugins

This table is a selection. The [Ecosystem Index](ecosystem-index.md) lists more PHAL
plugins.

| Plugin | Description |
|--------|-------------|
| [ovos-PHAL-plugin-alsa](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-alsa) | Controls system volume with ALSA |
| [ovos-PHAL-plugin-pulseaudio](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-pulseaudio) | Controls system volume with PulseAudio |
| [ovos-PHAL-plugin-system](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-system) | Reboot, shutdown, factory reset, and other system commands (admin) |
| [ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1) | [Mycroft Mark 1](mark1.md) hardware integration |
| [ovos-PHAL-plugin-mk2-v6-fan-control](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk2-v6-fan-control) | Fan control for the Mycroft Mark 2 dev kit. Warning: archived. The kernel drivers in [mycroft-sj201-dkms](https://github.com/OpenVoiceOS/mycroft-sj201-dkms) control the fan. Uninstall this plugin before you install the drivers. The pip package is `ovos-PHAL-plugin-mk2-fan-control` (no `v6`) |
| [ovos-PHAL-plugin-dotstar](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-dotstar) | Dotstar/APA102 LED ring driver for Respeaker mic HATs and the Adafruit Voice Bonnet |
| [ovos-PHAL-plugin-respeaker-2mic](https://github.com/OVOSHatchery/ovos-PHAL-plugin-respeaker-2mic) | ReSpeaker 2-mic HAT support. **Warning**: archived, not on PyPI |
| [ovos-PHAL-plugin-respeaker-4mic](https://github.com/OVOSHatchery/ovos-PHAL-plugin-respeaker-4mic) | ReSpeaker 4-mic HAT support. **Warning**: archived, not on PyPI |
| [ovos-PHAL-plugin-wifi-setup](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-wifi-setup) | Central Wi-Fi setup. Warning: archived, deprecated. See [ovos-PHAL-plugin-network-manager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-network-manager) |
| [ovos-PHAL-plugin-gui-network-client](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-gui-network-client) | GUI-based Wi-Fi setup. Warning: archived, deprecated. See [ovos-PHAL-plugin-network-manager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-network-manager) |
| [ovos-PHAL-plugin-balena-wifi](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-balena-wifi) | Wi-Fi hotspot setup. Warning: archived, deprecated. See [ovos-PHAL-plugin-network-manager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-network-manager) |
| [ovos-PHAL-plugin-network-manager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-network-manager) | Provides the network manager interface for NetworkManager-based plugins |
| [ovos-PHAL-plugin-connectivity-events](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-connectivity-events) | Reports network connectivity changes to the messagebus |
| [ovos-PHAL-plugin-ipgeo](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-ipgeo) | Autoconfigure default location based on IP address via [ip-api.com](https://ip-api.com) |
| [ovos-PHAL-plugin-gpsd](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-gpsd) | Provides GPS location to OVOS via gpsd. All releases are prereleases: `pip install -U --pre ovos-PHAL-plugin-gpsd` |
| [ovos-PHAL-plugin-camera](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-camera) | Interact with cameras using OpenCV or libcamera: snapshots, video streams over HTTP, and messagebus control |
| [ovos-PHAL-plugin-wallpaper-manager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-wallpaper-manager) | Central wallpaper management interface for homescreens and other desktops |
| [ovos-PHAL-plugin-oauth](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-oauth) | Handles OAuth authentication flows for OVOS skills and services |
| [ovos-PHAL-plugin-hotkeys](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-hotkeys) | Keyboard hotkeys: define key combos to trigger bus events |
| [ovos-PHAL-sensors](https://github.com/OpenVoiceOS/ovos-PHAL-sensors) | Exposes the OVOS device and its sensors to [Home Assistant](home-assistant.md). It needs configuration: set `mqtt_config` for MQTT discovery (extra `mqtt`), or set `disable_ha` to `false` with `ha_host` and `ha_token` (extra `ha`). All releases are prereleases: `pip install -U --pre "ovos-PHAL-sensors[mqtt,ha]"` |

**Read next:** [Writing PHAL Plugins](phal-authoring.md) · [Concepts Overview](concepts-overview.md) · [Hardware Integrators](hardware-integrators.md)
**Related:** [Security & Trust Model](security-model.md) · [MessageBus Service](bus-service.md) · [Mark 2](mark2.md) · [i2c Sound & Audio Setup](i2c-sound.md) · [Plugins Index](plugins-index.md)

