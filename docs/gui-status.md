# Screens on OVOS {#screens-on-ovos-today}

!!! abstract "In a nutshell"
    OVOS is voice-first, but some devices (notably the **Mark 2**) also have a screen.
    The screen software that exists is old, deprecated, and best described as
    "just barely working". It stays alive only so existing Mark 2 devices don't go dark. A
    ground-up replacement is in design, and it is not usable.
    Every other GUI page links here for the state of GUI on OVOS.

## The honest verdict

There is **no generally usable OVOS GUI**. The only screen stack that actually
runs is the **legacy Qt5 stack**: [`ovos-shell`](ovos-shell.md) wrapping
[`mycroft-gui-qt5`](qt5-gui.md), talking over the [legacy GUI protocol](gui-protocol.md) to
[`ovos-gui`](gui-service.md). That stack is **deprecated upstream** (Qt5 itself gets no
updates) and treated as **broken**, in the sense that no active development happens
on it. It stays around solely so devices that already have it (Mark 2s shipped via the
[`ovos-installer`](ovos-installer.md)) keep a working screen.

A ground-up replacement, the **GUI adapter rework**, formalized as spec
**OVOS-GUI-1**, fixes this. The `ovos-gui` part is merged to `dev` and ships in the
`ovos-gui` 1.6.0a1 alpha. That alpha fails at import, because it imports
`OVOSGUIAdapterFactory` from `ovos-plugin-manager`, and no release of that package
contains it ([ovos-gui#145](https://github.com/OpenVoiceOS/ovos-gui/issues/145)). The OPM
base class is not merged. The legacy adapter subclasses that base class, and its
`session_id` conformance is not merged. No stable release contains the rework, so do not
plan a product around it. See
[GUI Adapter Plugins](gui-adapters.md) for the technical design.

## Practical recommendation

If you are shipping a device with a screen:

- Voice must remain the primary interface. Treat any screen as a bonus, never a
  requirement, since the display stack can vanish or be swapped without warning.
- If you need a screen, use the legacy Mark 2 path: `ovos-shell` +
  `mycroft-gui-qt5`, installed automatically by the [`ovos-installer`](ovos-installer.md).
  Do not invest in new QML pages against this stack — it will not gain new capability.
- Do not build against the adapter/rework APIs; they are unreleased and their
  shape can change before release.
- If a screen is not a hard requirement, skip the GUI entirely. OVOS works fully
  voice-only, and this sidesteps the whole legacy/rework transition.

## Tracked rework

The GUI adapter rework spans several repositories. The rework is not usable until the
base class and the router ship:

- [ovos-plugin-manager#377](https://github.com/OpenVoiceOS/ovos-plugin-manager/pull/377): `AbstractGUIPlugin` base class (open)
- [ovos-plugin-manager#475](https://github.com/OpenVoiceOS/ovos-plugin-manager/pull/475): GUI-1 adapter hooks (open)
- [ovos-gui#145](https://github.com/OpenVoiceOS/ovos-gui/issues/145): `ovos-gui` 1.6.0a1 imports `OVOSGUIAdapterFactory`, which no `ovos-plugin-manager` contains (open)
- [ovos-gui#112](https://github.com/OpenVoiceOS/ovos-gui/pull/112): adapter/template rework (merged, in alphas)
- [ovos-bus-client#238](https://github.com/OpenVoiceOS/ovos-bus-client/pull/238): GUI-1-conformant wire shapes (merged)
- [ovos-legacy-mycroft-gui-plugin#3](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin/pull/3): legacy adapter conforming to the session_id-only contract (open)

## GUI generations at a glance

| Generation | Status | What it is | Page |
|---|---|---|---|
| Legacy GUI service | Deprecated, only thing that runs | The `ovos-gui` daemon that tracks GUI state and speaks the legacy protocol | [GUI Service](gui-service.md) |
| Legacy protocol | Deprecated | The Qt-WebSocket messages (`gui.value.set`, `gui.page.show`, …) between skills and screen clients | [GUI Protocol](gui-protocol.md) |
| Qt5/QML client | Deprecated upstream, the only runnable client | `mycroft-gui-qt5`, the Qt5/QML rendering toolkit | [Qt5 GUI](qt5-gui.md) |
| Shell application | Deprecated, in use on Mark 2 | `ovos-shell`, the full-screen Kirigami app wrapping the Qt5 client | [OVOS Shell](ovos-shell.md) |
| Home screen | Deprecated, in use on Mark 2 | The idle/resting screen skill shown when nothing else is displayed | [Home Screen](homescreen.md) |
| Skill GUI API | Legacy API, what skills use | `self.gui` / `GUIInterface`, the Python API a skill uses to push data to a screen | [GUI Skills](skill-gui.md) |
| Adapter rework (OVOS-GUI-1) | Not in a stable release | Planned replacement: skills declare `SYSTEM_*` templates, interchangeable render backends draw them | [GUI Adapter Plugins](gui-adapters.md) |

---
**Read next:** [GUI Service (legacy)](gui-service.md) · [PHAL](phal.md)
**Related:** [GUI Adapter Plugins](gui-adapters.md) · [OVOS Shell](ovos-shell.md) · [Home Screen](homescreen.md)
