# GUI Service (ovos-gui)

!!! danger "Maturity: Beta ⬤⬤⬤◯◯ — but the stack is deprecated"
    The `ovos-gui` repository is active, but the GUI **stack it runs is legacy** and being superseded. There is no generally usable OVOS GUI, and no stable release contains the replacement. See [Screens on OVOS](gui-status.md) for the full picture and what to use. The badge rates [repository health](maturity.md), not the stack's status.

!!! abstract "In a nutshell"
    `ovos-gui` is the part of OpenVoiceOS that decides what shows up on a screen: text, images, a music player, or an idle home screen. Skills never draw to the display themselves. They send a request to this service, which keeps track of what each skill wants shown and passes it on to whatever screen is connected. Think of it as a stage manager that decides which scene is in front of the audience at any moment. To learn more, see the [Home Screen](homescreen.md) and the [Glossary](glossary.md).

??? info "Formal specification"
    The **forward** model for the display layer is
    **[OVOS-GUI-1: GUI Display Subsystem](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md)**.
    It reframes the GUI as a *voice-OS peripheral*: an application declares
    **what** to show using a **closed `SYSTEM_*` template vocabulary**, and any
    number of interchangeable **render backends** decide **how** to draw it
    (pixels, a character grid, a synthesized face…), each routed solely by the
    message's `session_id`. The `ovos-gui` daemon described below is the
    "legacy" implementation. Read GUI-1 for the target contract this
    subsystem is converging on. For the full set see the
    **[spec index](architecture-specs.md)**.

`ovos-gui` is the GUI orchestration daemon for OpenVoiceOS. It tracks display state and
manages the **namespace stack** that determines what is currently visible on screen.

## How a skill draws on screen (beginner view)

A skill never talks to the display directly. It calls methods on `self.gui` (a
`GUIInterface`), which emit messages on the OVOS [messagebus](bus-service.md). `ovos-gui`
receives those messages, keeps track of what each skill wants shown, and forwards the
result to whatever GUI client is connected (typically [ovos-shell](ovos-shell.md) running
the Qt/[Kirigami](qt5-gui.md) UI).

A minimal example that displays some text:

```python
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler

class HelloSkill(OVOSSkill):
    @intent_handler("hello.intent")
    def handle_hello(self, message):
        self.speak("Here is your message")
        self.gui.show_text("Hello from OVOS", title="Greeting")
```

`show_text()` writes the text into the skill's namespace and tells the GUI client to load
the built-in text page. When the skill is done, the namespace is removed and the screen
returns to the previous view or the idle/homescreen.

---

## Architecture (current)

This section describes the stable `ovos-gui` 1.3.x release and the 1.5.x alphas.

`self.gui` is a `SkillGUI` (subclass of `GUIInterface` from
`ovos_bus_client.apis.gui`). It emits these bus messages:

| Bus message | Emitted by | Purpose |
|---|---|---|
| `gui.value.set` | `GUIInterface.__setitem__` / `_sync_data()` | Write session variables into the skill's namespace |
| `gui.page.show` | `GUIInterface.show_page()` / `show_pages()` | Request one or more QML pages be shown |
| `gui.page.delete` / `gui.page.delete.all` | `remove_page()` / `remove_all_pages()` | Remove pages from the namespace |
| `gui.event.send` | `send_event()` | Send a custom event into the namespace |
| `gui.clear.namespace` | `clear()` | Remove the skill's namespace from the active stack |

`ovos-gui` itself **is** the GUI WebSocket server. `ovos_gui/bus.py` runs a
[Tornado](https://www.tornadoweb.org/) WebSocket endpoint (default port `18181`) that Qt
clients connect to. `NamespaceManager` (`ovos_gui/namespace.py`) translates the bus
messages above into the Qt wire protocol (`mycroft.session.*`, `mycroft.gui.list.*`) and
pushes them to every connected client. See [GUI Protocol](gui-protocol.md) for the wire
format.

```text
┌──────────────────────────────────────────────────────────┐
│  Skill (OVOSSkill)                                        │
│  self.gui.show_text("Hello", title="Greeting")           │
└────────────────────┬─────────────────────────────────────┘
                     │  gui.value.set  +  gui.page.show
                     │  (OVOS MessageBus)
                     ▼
┌──────────────────────────────────────────────────────────┐
│  ovos-gui  —  NamespaceManager (namespace.py)            │
│              GUIWebsocketHandler (bus.py, Tornado)        │
│  Maintains the active namespace stack and per-namespace  │
│  session data + page list; mirrors it to every client    │
│  as mycroft.session.* / mycroft.gui.list.* messages      │
└────────────────────┬─────────────────────────────────────┘
                     │  WebSocket (port 18181)
                     ▼
            Qt5 / Qt6 GUI client (mycroft-gui / ovos-shell)
            resolves and renders the requested QML pages
```

In words: a skill calls `self.gui` (for example `show_text()`), which emits `gui.value.set`
and `gui.page.show` on the OVOS messagebus. `ovos-gui`'s `NamespaceManager` tracks the active
namespace stack and mirrors it out to every connected client as `mycroft.session.*` /
`mycroft.gui.list.*` messages over its WebSocket. The Qt client receives those messages and
renders the requested QML page.

### `GUIInterface` display methods

`self.gui` exposes these display methods (from `ovos_bus_client.apis.gui.GUIInterface`):

| Method | QML page shown |
|---|---|
| `show_page(name, ...)` / `show_pages(names, ...)` | arbitrary page resource(s) |
| `show_text(text, title=None, ...)` | `SYSTEM_TextFrame` |
| `show_image(url, caption=None, title=None, fill=None, ...)` | `SYSTEM_ImageFrame` |
| `show_animated_image(url, ...)` | `SYSTEM_AnimatedImageFrame` |
| `show_html(html, resource_url=None, ...)` | `SYSTEM_HtmlFrame` |
| `show_url(url, ...)` | `SYSTEM_UrlFrame` |
| `show_input_box(title=None, ...)` | `SYSTEM_InputBox` |
| `show_face(awake=True, ...)` | `SYSTEM_Face` |
| `show_loading_animation(text, ...)` | `SYSTEM_Loading` |
| `show_status_animation(text, success, ...)` | `SYSTEM_Status` |
| `show_notification(content, ...)` / `show_controlled_notification(content, ...)` | notification overlay |

Skills may also ship their own `.qml` pages and call `show_page("my_page.qml")`. Page
resources are resolved by the Qt client (see [GUI Protocol](gui-protocol.md)).

---

## Namespaces

GUI state is organized into **namespaces**, each corresponding to a `skill_id`. Each
namespace holds session data (key/value pairs) and an ordered list of displayed pages.

- `NamespaceManager` maintains an ordered **active stack** (mirrored to clients as the
  reserved `mycroft.system.active_skills` namespace). The namespace at position 0 is the
  one currently displayed.

- Skills display pages via `gui.show_*()`. Users interact with the rendered page.

- When a skill clears its namespace (`gui.clear()` → `gui.clear.namespace`), the namespace
  is removed from the active stack and the next namespace becomes visible.

- When the stack is empty, the GUI client shows its idle/homescreen view.

Example lifecycle:

```text
OVOS idle          → homescreen / idle view
"play music"       → music player namespace at position 0
"what time is it"  → clock skill namespace at position 0; music player at 1
clock times out    → music player namespace at position 0
music ends         → stack empty → idle view shown
```

> **Note:** The stable `ovos-gui` release (1.3.x) does not track namespaces per
> [Session](session.md). All clients share one global display stack.

!!! warning "Alpha channel only"
    The 1.6.x alphas keep one stack per `session_id`. See the description of the rework below.

---

## Configuration

The GUI WebSocket server is configured under `gui_websocket` in `mycroft.conf`:

```jsonc
{
  "gui_websocket": {
    "host": "127.0.0.1", // set this: the stable default is 0.0.0.0, all interfaces
    "base_port": 18181,
    "route": "/gui"
  }
}
```

| Key | Description |
|---|---|
| `host` | Interface the Tornado WebSocket server binds to. The default is `0.0.0.0` (all interfaces) in the stable `ovos-config` 2.1.1, and `127.0.0.1` (loopback only) from 2.3.8a2 |
| `base_port` | TCP port Qt clients connect to (default: `18181`) |
| `route` | WebSocket route path (default: `/gui`) |

!!! danger "The GUI WebSocket is unauthenticated, unencrypted, and reaches the core bus"
    Anything received on the GUI socket is translated into an emit on the core messagebus. So
    this socket carries the same authority as the bus itself. There is no authentication and no
    origin check. On top of that, there is no TLS option either. Unlike
    [`ovos-messagebus`](bus-service.md) (which can serve `wss://` itself), `ovos-gui`'s Tornado
    WebSocket server has no working `gui_websocket.ssl` server path. The `gui_websocket.ssl`
    key does exist in the default config (value `false`), but it is a no-op. `create_gui_service`
    in `ovos_gui/bus.py` reads only `route`, `base_port`, and `host`, so nothing turns this
    socket into `wss://`.

    **The stable release binds it to all interfaces.** With `ovos-config` 2.1.1 and no
    `gui_websocket` section in your configuration, `ovos-gui` listens on `0.0.0.0:18181`, and each
    device on the network can reach it. To see the address, run
    `ss -ltn | grep 18181`. Set `gui_websocket.host` to `127.0.0.1` in
    [`~/.config/mycroft/mycroft.conf`](config.md), as in the example above, and restart OVOS. A
    screen on the same device continues to work. Use `0.0.0.0` only if a remote display needs network access. Never leave it on an
    untrusted network, and never expose port `18181` beyond a trusted network. If a display
    really must run on another machine, put it behind a VPN or a reverse proxy that
    authenticates and terminates TLS. Or use
    [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) for authenticated remote
    transport.

---

!!! warning "Alpha channel only"
    The following describes a **plugin-based rendering rework**. It is specified by the
    [OVOS-GUI-1](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md) spec. The router
    is in `ovos-gui` 1.6.0a1 and later. It needs `ovos-plugin-manager` 3.3.0a1 or later, which
    `ovos-gui` 1.6.1a1 and later always install. No stable release contains either part.

    **A Qt screen needs an adapter.** `ovos-gui` 1.6.x has no WebSocket server, does not load
    `opm.gui` extensions, and has no `HomescreenManager`: the code for each display type is in an
    adapter plugin. The Qt WebSocket server and the `HomescreenManager` are in the adapter
    `ovos-legacy-mycroft-gui-plugin`. It has no PyPI release. Install the `dev` branch of its
    [source repository](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin) into the
    environment of `ovos-gui`. An `ovos-gui` version below 1.6 has the Qt WebSocket server built
    in. For a Mark 2, see [A Mark 2 on the alpha channel](gui-status.md#a-mark-2-on-the-alpha-channel).

    **What changes.** `ovos-gui` is a **pure state-and-dispatch service**. It renders nothing. It
    loads every installed **GUI adapter plugin** (`opm.gui_adapter` entry-point group) and sends
    each display event to all of them. This lets one device show the same content on a Qt screen,
    in a browser and in a terminal. A device with no adapter runs without a display and does not
    fail.

    **Templates instead of QML page names.** Skills display one of a **closed vocabulary of
    22 `SYSTEM_*` templates** (`SYSTEM_weather`, `SYSTEM_text`, `SYSTEM_list`, and more) defined by
    the spec. The router sends a custom QML page name to the adapter's `on_legacy_page` hook,
    with a warning. The adapter `ovos-legacy-mycroft-gui-plugin` does not have this hook, so it
    does not show custom QML pages. The
    router accepts the page names of `ovos_bus_client.apis.gui.GUIInterface`, for
    example `SYSTEM_TextFrame`, and maps them to the template names. The page of
    `show_input_box()` is the exception: the base class of the adapters drops it
    ([ovos-gui#159](https://github.com/OpenVoiceOS/ovos-gui/issues/159)). The standalone
    `ovos-gui-api-client` package has a `GUIInterface` with more templates.

    **Addressing is `session_id`-only.** The spec drops any separate site/room/location
    dimension. A GUI message is routed solely by its `session_id`, and a shared/multi-room
    screen is expressed by clients sharing one `session_id`.

    See [GUI Adapter Plugins](gui-adapters.md) for the adapter API, an example that
    you can run, and the known limits of the adapters, and the [OVOS-GUI-1 spec](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md) for the routing
    messages.

---

See [GUI Protocol](gui-protocol.md) for the full Qt WebSocket wire protocol. See
[OVOS Shell](ovos-shell.md) for the production Qt5/[Kirigami](qt5-gui.md) shell
application, and [Home Screen](homescreen.md) for idle-screen skills.

---
**Read next:** [PHAL](phal.md) · [Concepts Overview](concepts-overview.md)
**Related:** [Screens on OVOS](gui-status.md) · [GUI Adapter Plugins](gui-adapters.md) · [GUI Protocol](gui-protocol.md) · [Skill GUI Support](skill-gui.md)
