# GUI Protocol Messages

<!-- agent-hint
covers: the messages of the legacy Qt GUI protocol, in both directions, as ovos-gui below 1.6 and the legacy adapter send them.
source: OpenVoiceOS/ovos-gui:ovos_gui/namespace.py, OpenVoiceOS/ovos-gui:ovos_gui/gui1.py, OpenVoiceOS/ovos-legacy-mycroft-gui-plugin:ovos_legacy_mycroft_gui/__init__.py, OpenVoiceOS/ovos-legacy-mycroft-gui-plugin:ovos_legacy_mycroft_gui/websocket.py, OpenVoiceOS/ovos-legacy-mycroft-gui-plugin:ovos_legacy_mycroft_gui/page.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/gui.py, OpenVoiceOS/mycroft-gui-qt5:import/abstractskillview.cpp, OpenVoiceOS/mycroft-gui-qt5:import/abstractdelegate.cpp, OpenVoiceOS/architecture:gui-1.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: gui-protocol.md
-->

!!! abstract "In a nutshell"
    The wire-level message catalog for the **legacy** Qt WebSocket GUI protocol: every `mycroft.session.*`, `mycroft.gui.list.*`, and `mycroft.events.triggered` message shape, with JSON examples. For the conceptual picture (what the protocol is for, the messagebus messages skills send, and the client architecture), see [GUI Protocol](gui-protocol.md). For terms, see the [Glossary](glossary.md).

!!! danger "The OVOS GUI is deprecated: see [Screens on OVOS](gui-status.md) for the full picture"
    The legacy protocol follows. There is no generally usable OVOS GUI,
    and no stable release contains the replacement. Building a remote client for a stable release?
    This protocol is the only one that `ovos-gui` 1.3.x serves. Read [Screens on OVOS](gui-status.md) before you start.

---

## Qt WebSocket Protocol (Legacy Adapter)

> [`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui) versions below 1.6 serve this protocol themselves.

!!! warning "Alpha channel only"
    With `ovos-gui` 1.6.0a1 and later, only the adapter
    [`ovos-legacy-mycroft-gui-plugin`](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin)
    serves this protocol. The adapter is not on PyPI. See
    [Built-in adapters](gui-adapters.md#built-in-adapters) for its install and its limits. Install
    the adapter before you do the raw client example on this page.

All messages are JSON objects. The two handshake messages use the OVOS messagebus. The other
messages between a client and the server use the WebSocket connection at
`ws://localhost:18181/gui`. The `gui_websocket` section of [`mycroft.conf`](config.md) sets the
host, the port and the route of this connection. See
[GUI Service configuration](gui-service.md#configuration).

### Connection handshake

**Qt client → `ovos-gui` (OVOS messagebus):**

```json
{
  "type": "mycroft.gui.connected",
  "data": {
    "gui_id": "unique_identifier_provided_by_client",
    "framework": "qt5"
  }
}
```

**`ovos-gui` → Qt client (OVOS messagebus reply):**

```json
{
  "type": "mycroft.gui.port",
  "data": {
    "port": 18181,
    "gui_id": "qt-client-1",
    "framework": "qt5"
  }
}
```

The Qt client then opens a WebSocket connection to `ws://localhost:18181/gui`.

!!! example "Try it: connect a raw WebSocket client to 18181"
    You don't need a Qt client to see this handshake happen. With `ovos-gui` running,
    connect any WebSocket client to `ws://localhost:18181/gui` (for
    example `websocat ws://localhost:18181/gui` or a short `websockets` Python script) and trigger
    a skill that shows a GUI page. You should observe `mycroft.session.list.insert` and
    `mycroft.gui.list.insert` messages for its namespace. A client that connects while a
    namespace is active gets these messages at once, from `synchronize()`.

When a client connects, the server sends the full state. In `ovos-gui` below 1.6 the method is
`GUIWebsocketHandler.synchronize()`. For each namespace in the active stack, in order, it sends:

1. `mycroft.session.list.insert` for the namespace.
2. `mycroft.gui.list.insert` with the [QML](qt5-gui.md) pages of the namespace.
3. One `mycroft.session.set` for each key of the session data.

!!! warning "Alpha channel only"
    In the adapter, the method is `LegacyMycoftGuiPlugin.synchronize()`. It sends one page for
    each namespace. It sends the whole stack, with the namespaces of all sessions.

---

### Namespace stack management (`mycroft.system.active_skills`)

The reserved namespace `mycroft.system.active_skills` defines the display priority.
The first item is always the namespace currently shown.

**Insert namespace** (skill becomes visible):

```json
{
  "type": "mycroft.session.list.insert",
  "namespace": "mycroft.system.active_skills",
  "position": 0,
  "data": [{"skill_id": "ovos-skill-weather"}]
}
```

**Move namespace** (existing skill re-activated):

```json
{
  "type": "mycroft.session.list.move",
  "namespace": "mycroft.system.active_skills",
  "from": 2,
  "to": 0,
  "items_number": 1
}
```

**Remove namespace** (skill cleared / idle):

```json
{
  "type": "mycroft.session.list.remove",
  "namespace": "mycroft.system.active_skills",
  "position": 0,
  "items_number": 1
}
```

---

### Session data sync (`mycroft.session.*`)

Session data is a key/value dictionary kept synchronized between `ovos-gui` and each
Qt client. Values may be strings, numbers, booleans, lists, or objects.

**Set / update a key:** the server sends one message for each key.

```json
{
  "type": "mycroft.session.set",
  "namespace": "ovos-skill-weather",
  "data": {
    "current_temp": 22
  }
}
```

**Delete a key:** `ovos-gui` below 1.6 sends this message for each key when it removes a
namespace.

```json
{
  "type": "mycroft.session.delete",
  "namespace": "ovos-skill-weather",
  "property": "current_temp"
}
```

!!! warning "Alpha channel only"
    The adapter does not send `mycroft.session.delete`. A key that a skill removes with `null`
    stays on the client while the namespace stays on the stack. The adapter sends a data change
    at once only when the namespace is at the top of the stack.

**List operations.** The server sends `mycroft.session.list.*` messages only for the reserved
`mycroft.system.active_skills` namespace stack. An `insert` message carries a `data` key. There
is no per-skill list-property protocol, and no server sends `mycroft.session.list.update`. A
namespace entering the active stack:

```json
{
  "type": "mycroft.session.list.insert",
  "namespace": "mycroft.system.active_skills",
  "position": 0,
  "data": [{"skill_id": "ovos-skill-weather.openvoiceos"}]
}
```

An already-active namespace moving to the front:

```json
{
  "type": "mycroft.session.list.move",
  "namespace": "mycroft.system.active_skills",
  "from": 2,
  "to": 0,
  "items_number": 1
}
```

A namespace leaving the stack:

```json
{
  "type": "mycroft.session.list.remove",
  "namespace": "mycroft.system.active_skills",
  "position": 2,
  "items_number": 1
}
```

---

### Page management (`mycroft.gui.list.*`)

Each active skill is associated with a list of page URIs. `ovos-gui` below 1.6 sends
`mycroft.gui.list.insert` and `mycroft.gui.list.remove`. It does not send
`mycroft.gui.list.move`, although the
[`mycroft-gui-qt5`](https://github.com/OpenVoiceOS/mycroft-gui-qt5) client accepts it.

**Insert new page at position:**

```json
{
  "type": "mycroft.gui.list.insert",
  "namespace": "ovos-skill-weather",
  "position": 0,
  "data": [{"url": "/home/ovos/.cache/ovos_gui/system/qt5/SYSTEM_TextFrame.qml", "page": "SYSTEM_TextFrame"}]
}
```

The `url` is an absolute path into the GUI resource cache, resolved server-side by
`ovos-gui` below 1.6 (pages whose name starts with `SYSTEM` resolve under the shared `system`
resource namespace instead of the skill's own). When the server cannot resolve a page,
`url` is `null` and the client is responsible for resolving the page from `namespace`
and `page` name.

!!! warning "Alpha channel only"
    The adapter sends the name of a QML file as `page`, and `SYSTEM:<file>` as `url`. The `url`
    is never `null`. The `mycroft-gui-qt5` client has no code for `SYSTEM:` addresses (see
    [Built-in adapters](gui-adapters.md#built-in-adapters)).

    ```json
    {
      "type": "mycroft.gui.list.insert",
      "namespace": "ovos-skill-weather",
      "position": 0,
      "data": [{"url": "SYSTEM:Text.qml", "page": "Text.qml"}]
    }
    ```

    The adapter always inserts one page at position 0. It sends no `mycroft.gui.list.remove`.
    After a template request, it also sends a `page_gained_focus` event.

**Move pages:**

```json
{
  "type": "mycroft.gui.list.move",
  "namespace": "ovos-skill-weather",
  "from": 0,
  "to": 2,
  "items_number": 1
}
```

**Remove pages:**

```json
{
  "type": "mycroft.gui.list.remove",
  "namespace": "ovos-skill-weather",
  "position": 0,
  "items_number": 1
}
```

---

### Events (`mycroft.events.triggered`)

The GUI client can emit an event (for example, the user tapped a button). With `ovos-gui`
below 1.6, a skill can also send one with `self.gui.send_event(event_name, params)`. `params`
becomes the `data` of the message.

!!! warning "Alpha channel only"
    `ovos-gui` 1.6.0a1 and later do not forward skill events, and the adapter does not forward
    them.

```json
{
  "type": "mycroft.events.triggered",
  "namespace": "ovos-skill-weather",
  "event_name": "my.gui.event",
  "data": {"item": 3}
}
```

In this core → client direction the payload key is `data`. The opposite direction (client →
core) carries the payload under `parameters` instead.

#### Page focus / interaction (client → core)

When the user swipes to a different page or interacts with one, the Qt client signals
core. `ovos-gui` listens for `gui.page_gained_focus` and `gui.page_interaction` on the
OVOS bus. Both carry `namespace`, `skill_id` and a zero-based `page_number`. The
`mycroft-gui-qt5` client sends no page number with an interaction, so `page_number` is `null`
there. The interaction event also resets the namespace's idle-removal timer.

```json
{
  "type": "gui.page_gained_focus",
  "data": {"namespace": "ovos-skill-weather", "skill_id": "ovos-skill-weather", "page_number": 0}
}
```

#### System status events

The server forwards some core bus messages to the clients. `event_name` is the bus message
type and `data` is its payload. See
[Status events forwarded to GUI clients](gui-protocol.md#status-events-forwarded-to-gui-clients)
for the list.

```json
{
  "type": "mycroft.events.triggered",
  "namespace": "system",
  "event_name": "recognizer_loop:wakeword",
  "data": {}
}
```

---

### Qt client → OVOS core bus

The server translates each WebSocket message from a client into a bus message. It adds
`gui_framework` to the message context. This lets Qt GUI interactions (button presses, text
input) reach skills as bus events.

| Client sends | Bus message | Bus `data` |
|---|---|---|
| `mycroft.events.triggered` with `event_name` `page_gained_focus` | `gui.page_gained_focus` | `namespace`, `page_number` (from `parameters.number`), `skill_id` (from `parameters.skillId`) |
| `mycroft.events.triggered` with `event_name` `system.gui.user.interaction` | `gui.page_interaction` | The same three keys |
| `mycroft.events.triggered` with any other `event_name` | `<namespace>.<event_name>` | The `parameters` object |
| `mycroft.session.set` | `<namespace>.set` | The `data` object |
| `mycroft.gui.connected` | `mycroft.gui.connected` | The fields of the message |

The server drops any other message type, for example `mycroft.session.delete`, and writes a
log line.

A client message keeps its fields at the top level, beside `type`:

```json
{
  "type": "mycroft.events.triggered",
  "namespace": "ovos-skill-weather",
  "event_name": "page_gained_focus",
  "parameters": {"number": 0, "skillId": "ovos-skill-weather"}
}
```

!!! warning "Alpha channel only"
    With the adapter, a client selects its session with the `site_id` field of a
    `mycroft.gui.connected` message on the WebSocket. The default is `"default"`.

    ```json
    {"type": "mycroft.gui.connected", "gui_id": "qt-client-1", "framework": "qt5", "site_id": "default"}
    ```

    The bus messages in the table carry no session from the client. `ovos-gui` applies them to
    the `default` session.

---

## Summary: message flow

This flow shows the first page request of a skill, with `ovos-gui` below 1.6:

```text
Skill call:   self.gui.show_text("Hello", title="Greeting")
  → bus:      gui.value.set            (skill namespace data)
  → bus:      gui.page.show            (SYSTEM_TextFrame)
  → ovos-gui: NamespaceManager records page + data on the namespace
  → WS:       mycroft.session.list.insert (namespace into active stack)
  → WS:       mycroft.session.set         (one message for each key)
  → WS:       mycroft.gui.list.insert     (page SYSTEM_TextFrame, resolved url)
  → WS:       mycroft.events.triggered    (event_name page_gained_focus)
  → Qt client renders the page

User swipes / taps on Qt:
  → WS → bus: gui.page_gained_focus / gui.page_interaction (skill_id, page_number)
  → ovos-gui: gui.page_gained_focus updates the focused page
  → ovos-gui: gui.page_interaction restarts the namespace timeout
```

!!! warning "Alpha channel only"
    With the adapter, the order of the WebSocket messages is different:

    1. `mycroft.session.set`, one message for each key.
    2. `mycroft.session.list.insert`.
    3. `mycroft.gui.list.insert`. `SYSTEM_TextFrame` shows as the page `Text.qml`.
    4. `mycroft.events.triggered` with the `event_name` `page_gained_focus`.

    With `ovos-gui` 1.6.0a1 and later, `gui.page_interaction` restarts the namespace timeout.
    `gui.page_gained_focus` does not change the page. A `gui.page.focus` message changes the
    page, and the adapter does not send it when the user swipes.

---

!!! warning "Alpha channel only"
    In the GUI-rework, specified by the
    [OVOS-GUI-1](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md) spec
    (see [GUI Service](gui-service.md)), the bus contract changes:

    - The first `page_names` entry of `gui.page.show` must be a `SYSTEM_*` template name. A
      `gui.page.show` with a different first entry is not a template request. The GUI
      service does not send it to adapters as a template. It MAY reject it or send it to a
      legacy path (GUI-1 §4.2).
    - The namespace is the `skill_id` of the Message context, never a `data` field
      (GUI-1 §4.1). The GUI service ignores a GUI Message with no `skill_id` in its context
      and logs a diagnostic.
    - `persist` is a field of `gui.page.show`: `true` (stays until cleared), `false` (same as
      omitted), or a number *N* (removed after *N* seconds). When it is omitted, a deployment
      default applies. The recommended default is `30`.
    - A render backend sends `gui.page.focus` through its adapter to ask for another entry of
      `page_names` or to touch the page. This message has the role of
      `gui.page_gained_focus` and `gui.page_interaction` in the legacy protocol.
    - `gui.value.replace` replaces all session data of a namespace in one step.
    - A JSON `null` on a key in `gui.value.set` removes that key.
    - Instead of mirroring to Qt clients directly, template events fan out to every loaded
      `opm.gui_adapter` plugin (see [GUI Adapter Plugins](gui-adapters.md)). The Qt WebSocket
      protocol becomes one such adapter.

    `ovos-gui` 1.6.0a1 and later implement these points, except `gui.value.replace`, which they
    ignore. They also accept the older fields: `data.__from` for the namespace and `data.__idle`
    for `persist`. A non-template first entry goes to the optional `on_legacy_page` hook of each
    adapter. See [GUI Adapter Plugins](gui-adapters.md) for the adapter side.

---
**Read next:** [OVOS Shell](ovos-shell.md)
**Related:** [GUI Protocol](gui-protocol.md) · [GUI Service (legacy)](gui-service.md) · [Screens on OVOS](gui-status.md) · [GUI Skills](skill-gui.md)
