# Screens on OVOS {#screens-on-ovos-today}

<!-- agent-hint
covers: the state of the OVOS screen stack, the Mark 2 screen on the alpha channel and the GUI adapter rework.
source: OpenVoiceOS/ovos-gui:ovos_gui/service.py, OpenVoiceOS/ovos-gui:pyproject.toml, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/gui.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/gui.py, OpenVoiceOS/ovos-legacy-mycroft-gui-plugin:ovos_legacy_mycroft_gui/page.py, OpenVoiceOS/ovos-legacy-mycroft-gui-plugin:pyproject.toml, OpenVoiceOS/ovos-installer:utils/common.sh, OpenVoiceOS/ovos-installer:ansible/roles/ovos_virtualenv/tasks/gui.yml, OpenVoiceOS/ovos-installer:ansible/roles/ovos_virtualenv/templates/pip.conf.j2, OpenVoiceOS/ovos-installer:ansible/roles/ovos_installer/defaults/main.yml, OpenVoiceOS/ovos-releases:constraints-alpha.txt
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: gui-adapters.md
-->

!!! abstract "In a nutshell"
    OVOS is voice-first, but some devices (notably the [**Mark 2**](mark2.md)) also have a screen.
    The screen software that exists is old, deprecated, and best described as
    "just barely working". It stays only for devices that have it, such as the Mark 2. A
    ground-up replacement is in the [alpha releases](release-channels.md).

## The honest verdict

There is **no generally usable OVOS GUI**. The only screen stack that actually
runs is the **legacy Qt5 stack**: [`ovos-shell`](ovos-shell.md) wrapping
[`mycroft-gui-qt5`](qt5-gui.md), talking over the [legacy GUI protocol](gui-protocol.md) to
[`ovos-gui`](gui-service.md). That stack is **deprecated upstream** (Qt5 itself gets no
updates) and treated as **broken**, in the sense that no active development happens
on it. It stays only for devices that have it, such as a Mark 2.

Source repositories: [ovos-gui](https://github.com/OpenVoiceOS/ovos-gui),
[ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager),
[ovos-gui-api-client](https://github.com/OpenVoiceOS/ovos-gui-api-client),
[ovos-installer](https://github.com/OpenVoiceOS/ovos-installer), and the archived
[ovos-shell](https://github.com/OpenVoiceOS/ovos-shell) and
[mycroft-gui-qt5](https://github.com/OpenVoiceOS/mycroft-gui-qt5).

A ground-up replacement, the **GUI adapter rework**, follows the spec **OVOS-GUI-1**. No stable
release contains the rework, so do not plan a product around it. See
[GUI Adapter Plugins](gui-adapters.md) for the technical design.

!!! warning "Alpha channel only"
    The service of the rework runs in the alpha releases: `ovos-gui` 1.6.1a1 and later start, load
    adapters and send display events to them. Neither OVOS adapter is on PyPI.

## Practical recommendation

If you are shipping a device with a screen:

- Voice must remain the primary interface. Treat any screen as a bonus, never a
  requirement, since the display stack can vanish or be swapped without warning.
- If you need a screen, use the legacy path: `ovos-shell` + `mycroft-gui-qt5`. The
  [`ovos-installer`](ovos-installer.md) builds both on a Mark 2 or a DevKit with Debian Trixie,
  when you keep its GUI feature selected. Do not invest in new QML pages against this stack — it
  will not gain new capability.
- Do not ship a product on the adapter/rework APIs. They are in alpha releases only, and their
  shape can change before a stable release. To try them, write an adapter as
  [GUI Adapter Plugins](gui-adapters.md#writing-a-custom-adapter) shows.
- If a screen is not a hard requirement, skip the GUI entirely. OVOS works fully
  voice-only, and this sidesteps the whole legacy/rework transition.

!!! warning "Alpha channel only"
    With `ovos-gui` 1.6.0a1 or later, a Qt screen uses the adapter
    `ovos-legacy-mycroft-gui-plugin`. The installer puts a Mark 2 or a DevKit on the alpha
    channel. There it installs `ovos-gui` 1.6.x, which has no display server, and it does not
    install the adapter. Do the steps in
    [A Mark 2 on the alpha channel](#a-mark-2-on-the-alpha-channel).

## A Mark 2 on the alpha channel

The stable `ovos-gui` release has the Qt WebSocket server built in.

!!! warning "Alpha channel only"
    The [`ovos-installer`](ovos-installer.md) puts a Mark 2 on the alpha channel, where `ovos-gui`
    is version 1.6.x. This `ovos-gui` keeps the display state and sends each display event to
    the installed [adapter plugins](gui-adapters.md). It has no display server: the code for
    each display type is in an adapter. Voice does not depend on a display.

    To show the installed version on the device, run this command:

    ```bash
    ~/.venvs/ovos/bin/pip show ovos-gui
    ```

    `ovos-gui` versions below 1.6 have the Qt WebSocket server built in. The installer sets a
    constraints file in the virtual environment. On the alpha channel, this file requires
    `ovos-gui` 1.6.0a3 or later. The command below ignores the pip configuration files for one run
    and installs the newest version below 1.6. An installer run can install 1.6.x again.

    ```bash
    env -u PIP_CONSTRAINT PIP_CONFIG_FILE=/dev/null ~/.venvs/ovos/bin/pip install -U --pre "ovos-gui<1.6"
    ```

    From `ovos-gui` 1.6.0a1, the Qt screen uses the adapter `ovos-legacy-mycroft-gui-plugin`.
    This adapter has the WebSocket server on port 18181 that `ovos-shell` connects to. It does
    not show a [homescreen](homescreen.md) skill. The adapter has no PyPI release. Install the `dev` branch of its
    [source repository](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin) into the
    environment of `ovos-gui` (`~/.venvs/ovos`). The default branch, `master`, requires
    `ovos-plugin-manager<3.0.0`, so do not install it.

    After you change the packages, restart OVOS:

    ```bash
    systemctl --user restart ovos.service
    ```

    With performance tuning on a Raspberry Pi, the installer makes system services instead. Then
    run `sudo systemctl restart ovos.service`.

    With the adapter installed, the log of the GUI service shows
    `Loaded GUI adapter plugin: ovos-legacy-mycroft-gui`.

    The adapter sends page addresses such as `SYSTEM:Text.qml`. The default branches of
    `mycroft-gui-qt5` (which the installer builds),
    [`mycroft-gui-qt6`](https://github.com/OpenVoiceOS/mycroft-gui-qt6) and `ovos-shell` have no
    code for them. Thus these clients cannot show the pages of the adapter. For a screen that
    shows pages, use `ovos-gui` below 1.6, as the command above shows. See
    [Built-in adapters](gui-adapters.md#built-in-adapters).

## Tracked rework

No stable release contains the GUI adapter rework.

!!! warning "Alpha channel only"
    | Part | State | What is missing |
    |---|---|---|
    | Router (`ovos-gui`) | In the alphas from 1.6.0a1 | A stable release |
    | Base class and loader (`ovos-plugin-manager`) | In the alphas from 3.3.0a1 | A stable release, and a handler for the `SYSTEM_input` template |
    | Template API (`ovos-gui-api-client`) | Stable from 0.1.0 | Skills do not use it by default. See [GUI Skills](skill-gui.md) |
    | Qt adapter (`ovos-legacy-mycroft-gui-plugin`) | Source only | A PyPI release, and a Qt client that can find the pages of the adapter |
    | ag-ui adapter (`ovos-gui-plugin-ag-ui`) for browser frontends | Not public | A public source and a PyPI release |

## GUI generations at a glance

| Generation | Status | What it is | Page |
|---|---|---|---|
| Legacy GUI service | Deprecated, the one in stable releases | The `ovos-gui` daemon that tracks GUI state and speaks the legacy protocol | [GUI Service](gui-service.md) |
| Legacy protocol | Deprecated | The Qt WebSocket messages (`mycroft.session.set`, `mycroft.gui.list.insert`, …) between the GUI server and screen clients. Skills send bus messages such as `gui.value.set` and `gui.page.show` | [GUI Protocol](gui-protocol.md) |
| Qt5/QML client | Deprecated upstream, the only runnable client | `mycroft-gui-qt5`, the Qt5/QML rendering toolkit | [Qt5 GUI](qt5-gui.md) |
| Shell application | Deprecated, in use on Mark 2 | `ovos-shell`, the full-screen Kirigami app wrapping the Qt5 client | [OVOS Shell](ovos-shell.md) |
| Home screen | Deprecated, in use on Mark 2 | The idle/resting screen skill shown when nothing else is displayed | [Home Screen](homescreen.md) |
| Skill GUI API | Legacy API, what skills use | `self.gui` / `GUIInterface`, the Python API a skill uses to push data to a screen | [GUI Skills](skill-gui.md) |
| Adapter rework (OVOS-GUI-1) | Alpha releases only, no OVOS adapter on PyPI | Planned replacement: skills declare `SYSTEM_*` templates, interchangeable render backends draw them | [GUI Adapter Plugins](gui-adapters.md) |

---
**Read next:** [GUI Service (legacy)](gui-service.md) · [PHAL](phal.md)
**Related:** [GUI Adapter Plugins](gui-adapters.md) · [OVOS Shell](ovos-shell.md) · [Home Screen](homescreen.md)
