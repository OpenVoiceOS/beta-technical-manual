# Screens on OVOS {#screens-on-ovos-today}

!!! abstract "In a nutshell"
    OVOS is voice-first, but some devices (notably the **Mark 2**) also have a screen.
    The screen software that exists is old, deprecated, and best described as
    "just barely working". It stays alive only so existing Mark 2 devices don't go dark. A
    ground-up replacement is in the alpha releases, and no screen uses it out of the box.
    Every other GUI page links here for the state of GUI on OVOS.

## The honest verdict

There is **no generally usable OVOS GUI**. The only screen stack that actually
runs is the **legacy Qt5 stack**: [`ovos-shell`](ovos-shell.md) wrapping
[`mycroft-gui-qt5`](qt5-gui.md), talking over the [legacy GUI protocol](gui-protocol.md) to
[`ovos-gui`](gui-service.md). That stack is **deprecated upstream** (Qt5 itself gets no
updates) and treated as **broken**, in the sense that no active development happens
on it. It stays around solely so devices that already have it (Mark 2s shipped via the
[`ovos-installer`](ovos-installer.md)) keep a working screen.

A ground-up replacement, the **GUI adapter rework**, follows the spec **OVOS-GUI-1**. Its
service runs in the alpha releases: `ovos-gui` 1.6.1a1 and later start, load adapters and send
display events to them. The adapters that draw on a screen are not ready. Neither is on PyPI,
and each has a dependency problem. No stable release contains the rework, so do not
plan a product around it. See [GUI Adapter Plugins](gui-adapters.md) for the technical design.

## Practical recommendation

If you are shipping a device with a screen:

- Voice must remain the primary interface. Treat any screen as a bonus, never a
  requirement, since the display stack can vanish or be swapped without warning.
- If you need a screen, use the legacy Mark 2 path: `ovos-shell` +
  `mycroft-gui-qt5`, installed automatically by the [`ovos-installer`](ovos-installer.md).
  Do not invest in new QML pages against this stack — it will not gain new capability.
- Do not ship a product on the adapter/rework APIs. They are in alpha releases only, and their
  shape can change before a stable release. To try them, write an adapter as
  [GUI Adapter Plugins](gui-adapters.md#writing-a-custom-adapter) shows.
- Do not install the `ovos-gui` 1.6.x alphas on a device that needs its Qt screen. They do not
  contain the server that the screen connects to.
- If a screen is not a hard requirement, skip the GUI entirely. OVOS works fully
  voice-only, and this sidesteps the whole legacy/rework transition.

## Tracked rework

The GUI adapter rework spans several repositories:

| Part | State | What is missing |
|---|---|---|
| Router (`ovos-gui`) | In the alphas from 1.6.0a1 | A stable release |
| Base class and loader (`ovos-plugin-manager`) | In the alphas from 3.3.0a1 | A stable release, and a handler for the `SYSTEM_input` template |
| Template API (`ovos-gui-api-client`) | Stable from 0.1.0 | Skills do not use it by default. See [GUI Skills](skill-gui.md) |
| Qt adapter (`ovos-legacy-mycroft-gui-plugin`) | Source only | A PyPI release, [the `ovos-date-parser` dependency](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin/issues/10), a Qt client that can find the pages of the adapter, and [one display stack for each session](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin/issues/12) |
| ag-ui adapter (`ovos-gui-plugin-ag-ui`) | Source only | A PyPI release, [one display state for each session](https://github.com/OpenVoiceOS/ovos-gui-plugin-ag-ui/issues/9) and [support for the current `ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-gui-plugin-ag-ui/issues/6) |

## GUI generations at a glance

| Generation | Status | What it is | Page |
|---|---|---|---|
| Legacy GUI service | Deprecated, the one in stable releases | The `ovos-gui` daemon that tracks GUI state and speaks the legacy protocol | [GUI Service](gui-service.md) |
| Legacy protocol | Deprecated | The Qt-WebSocket messages (`gui.value.set`, `gui.page.show`, …) between skills and screen clients | [GUI Protocol](gui-protocol.md) |
| Qt5/QML client | Deprecated upstream, the only runnable client | `mycroft-gui-qt5`, the Qt5/QML rendering toolkit | [Qt5 GUI](qt5-gui.md) |
| Shell application | Deprecated, in use on Mark 2 | `ovos-shell`, the full-screen Kirigami app wrapping the Qt5 client | [OVOS Shell](ovos-shell.md) |
| Home screen | Deprecated, in use on Mark 2 | The idle/resting screen skill shown when nothing else is displayed | [Home Screen](homescreen.md) |
| Skill GUI API | Legacy API, what skills use | `self.gui` / `GUIInterface`, the Python API a skill uses to push data to a screen | [GUI Skills](skill-gui.md) |
| Adapter rework (OVOS-GUI-1) | Alpha releases only, no adapter on PyPI | Planned replacement: skills declare `SYSTEM_*` templates, interchangeable render backends draw them | [GUI Adapter Plugins](gui-adapters.md) |

---
**Read next:** [GUI Service (legacy)](gui-service.md) · [PHAL](phal.md)
**Related:** [GUI Adapter Plugins](gui-adapters.md) · [OVOS Shell](ovos-shell.md) · [Home Screen](homescreen.md)
