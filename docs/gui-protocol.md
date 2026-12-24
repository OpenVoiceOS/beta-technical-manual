# GUI Protocol

<!-- agent-hint
covers: the legacy GUI bus messages, how ovos-gui handles them, the status events it forwards, and the enclosure protocol
source: OpenVoiceOS/ovos-gui:ovos_gui/namespace.py, OpenVoiceOS/ovos-gui:ovos_gui/gui1.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/gui.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/phal.py, OpenVoiceOS/ovos-ui-enclosure-protocol:ovos_ui_enclosure_protocol/listener.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: gui-protocol-messages.md
-->

!!! abstract "In a nutshell"
    A developer reference for the **legacy**, deprecated way OVOS puts things on a screen. It lists the behind-the-scenes messages that a skill, the screen service, and the on-device display use to stay in sync about what to show. Think of it as the agreed "language" two parts of the system speak so the right page and data appear. OVOS has no generally usable screen. The protocol stays mainly for **Mark 2** devices and reference. For the replacement, which only alpha releases contain, see [GUI Adapter Plugins](gui-adapters.md). For terms, see the [Glossary](glossary.md).

!!! danger "The OVOS GUI is deprecated: see [Screens on OVOS](gui-status.md) for the full picture"
    The protocol below is legacy. OVOS has no generally usable GUI,
    and no stable release contains the replacement. Building a remote client for a stable release?
    The protocol below is the only one that `ovos-gui` 1.3.x serves. Read
    [Screens on OVOS](gui-status.md) before you start, because this protocol gets no new features.

??? info "Formal specification"
    The **forward** model for the display subsystem is **[OVOS-GUI-1: GUI Display Subsystem](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md)** (a formal [architecture spec](architecture-specs.md)). It replaces the legacy protocol below with a clean separation: an application declares *what* to show by naming a template from a **closed `SYSTEM_*` vocabulary** and pushing flat session-data. Interchangeable **render backends (adapters)** decide *how* to draw it, fanned out to every installed adapter. The wire messages stay `gui.value.set` / `gui.page.show` / `gui.clear.namespace`, but a `gui.page.show` whose first page is **not** a `SYSTEM_*` template is never dispatched to adapters as a template: the service may reject it or route it to a legacy path. A GUI message is routed **solely by its `session_id`**. The sections below document the legacy Qt-WebSocket protocol that the OVOS-GUI-1 adapter model supersedes. Where they differ, the spec is the canonical target (see [GUI Adapter Plugins](gui-adapters.md)).

    The spec also adds wire messages, for example `gui.value.replace` and `gui.page.focus`.

    !!! warning "Alpha channel only"
        `ovos-gui` 1.6.x handles `gui.page.focus`. It has no handler for `gui.value.replace`.

In `ovos-gui` versions below 1.6, the service exposes two communication channels:

1. **OVOS [messagebus](bus-service.md)**: used by skills and core components to set GUI state.


2. **Qt WebSocket** (default port 18181, served by `ovos-gui` itself): used by Qt5/Qt6
   GUI clients (`mycroft-gui-qt5`, `ovos-shell`) to receive display commands and send
   back user interaction events.

In `ovos-gui` versions below 1.6, the Qt WebSocket server runs inside `ovos-gui`
(`ovos_gui/bus.py`, Tornado). The client-side transport is implemented in the
[mycroft-gui-qt5](https://github.com/OpenVoiceOS/mycroft-gui-qt5) library.

Clients of this protocol:

- [`mycroft-gui-qt5`](https://github.com/OpenVoiceOS/mycroft-gui-qt5) ([Qt5 GUI](qt5-gui.md)) with
  [`ovos-shell`](ovos-shell.md): Qt5. Both repositories are archived.
- [`mycroft-gui-qt6`](https://github.com/OpenVoiceOS/mycroft-gui-qt6): Qt6.
- [`pyhtmx-gui-client`](https://github.com/OpenVoiceOS/pyhtmx-gui-client): web.
- `ovos-gui-debug-tui`: a terminal client that is part of
  [`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui).

---

## OVOS messagebus Messages

### Messages emitted by skills (via `GUIInterface`)

Skills use `GUIInterface` from [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client).
See [GUI Skills](skill-gui.md) for the Python API.

#### `gui.value.set`

Sent by `GUIInterface.__setitem__` / `_sync_data()` to write session variables into
the skill's namespace.

```json
{
  "type": "gui.value.set",
  "data": {
    "current_temp": 22,
    "condition": "Sunny",
    "__from": "ovos-skill-weather"
  }
}
```

| Field | Description |
|---|---|
| `__from` | [Skill](skill-design-guidelines.md) ID (namespace owner) |
| All other keys | Skill-defined session variables |

In `ovos-gui` versions below 1.6, `NamespaceManager` drops the reserved keys
(`RESERVED_KEYS = ['__from', '__idle']`). It stores the other keys in `namespace.data` and sends
the stored values to clients as `mycroft.session.set`.

!!! warning "Alpha channel only"
    `ovos-gui` 1.6.0a1 and later handle the GUI messages in a different way:

    - The namespace of `gui.value.set`, `gui.page.show` and `gui.clear.namespace` is
      `context.skill_id`. The service reads `data.__from` only when the context names no skill.
      It ignores a message that has neither.
    - The service routes each message by `context.session.session_id` (default `"default"`).
    - In `gui.value.set`, a `null` value removes the key.
    - `gui.page.show` gives the persistence in `data.persist`. The service reads `__idle` only
      when `persist` is absent.
    - `NamespaceManager` gives the data to the [adapters](gui-adapters.md), and the adapters send
      it to clients.

---

#### `gui.page.show`

Sent by `GUIInterface.show_page()` / `show_pages()` to request one or more pages be shown.

```json
{
  "type": "gui.page.show",
  "data": {
    "page_names": ["SYSTEM_TextFrame"],
    "index": 0,
    "__from": "ovos-skill-weather",
    "__idle": null
  }
}
```

| Field | Description |
|---|---|
| `page_names` | List of page names, without a file extension. Required |
| `index` | Position of the page to show. Default `0` |
| `__from` | Skill ID (namespace owner). Required by `ovos-gui` versions below 1.6 |
| `__idle` | How long the namespace stays. `true`: until removed. A number: that many seconds. `null`: 30 seconds. `ovos-gui` versions below 1.6 require the key |

In `ovos-gui` versions below 1.6, the namespace of the `gui.idle_display_skill` skill stays until
removed, whatever `__idle` says.

`page_names` are page resource identifiers. The built-in pages use `SYSTEM_*` names (e.g.
`SYSTEM_TextFrame`, `SYSTEM_ImageFrame`, `SYSTEM_Face`). Skills may also ship their own
`.qml` pages and reference them by name. `NamespaceManager` records the page list against
the namespace and mirrors it to clients as `mycroft.gui.list.insert` with the resolved
page URIs.

---

!!! warning "Alpha channel only"
    `ovos-gui` 1.6.0a1 and later have no handler for `gui.page.delete`, `gui.page.delete.all` or
    `gui.event.send`. These messages have no effect on `ovos-gui` there. See
    [Bus Events](bus-events.md).

#### `gui.page.delete`

Removes a specific page from a skill's namespace page list.

```json
{
  "type": "gui.page.delete",
  "data": {
    "page_names": ["Weather"],
    "__from": "ovos-skill-weather"
  }
}
```

---

#### `gui.page.delete.all`

Clears all pages from a skill's namespace.

```json
{
  "type": "gui.page.delete.all",
  "data": {
    "except": [],
    "__from": "ovos-skill-weather"
  }
}
```

`except` is an optional list of page names to keep.

---

#### `gui.event.send`

Sends an arbitrary event into a skill's namespace. `NamespaceManager` forwards it to
clients as `mycroft.events.triggered` with `namespace = __from`.

```json
{
  "type": "gui.event.send",
  "data": {
    "__from": "ovos-skill-weather",
    "event_name": "my.gui.event",
    "params": {"item": 3}
  }
}
```

---

### Messages consumed by `NamespaceManager` (from skills / core)

#### `gui.clear.namespace`

Removes a skill's namespace from the active display stack and discards its session data (the
values that `gui.value.set` wrote).

```json
{
  "type": "gui.clear.namespace",
  "data": {
    "__from": "ovos-skill-weather"
  }
}
```

---

#### `mycroft.gui.screen.close`

A "back" request. With no payload, it is a global "back". `GUIInterface.release()` sends it with
`data.skill_id`.

```json
{
  "type": "mycroft.gui.screen.close",
  "data": {}
}
```

In `ovos-gui` versions below 1.6, this request does not remove a namespace, and the service does
not read the payload. If the top namespace shows a page with an index above 0,
`NamespaceManager.handle_namespace_global_back()` removes that page and focuses the page before
it. If not, it emits `homescreen.manager.show_active`.

!!! warning "Alpha channel only"
    With `ovos-gui` 1.6.0a1 and later, the service removes the namespace at the top of the stack
    of the message's session. If `data.skill_id` is present, it removes that namespace instead.

---

#### `gui.status.request`

Asks if a display client is connected. `ovos-gui` replies with `gui.status.request.response` and
the payload `{"connected": true}` or `{"connected": false}`.

!!! warning "Alpha channel only"
    With `ovos-gui` 1.6.0a1 and later, the value is `true` when the `any_client_connected()`
    method of at least one adapter returns `True`. The `ovos-legacy-mycroft-gui-plugin` adapter
    has no such method
    ([issue 11](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin/issues/11)). See
    [Connection status](gui-adapters.md#connection-status).

---

### Messages emitted by `ovos-gui` service

#### `gui.namespace.removed`

Emitted by `NamespaceManager` when it removes a namespace from the active display stack.

```json
{
  "type": "gui.namespace.removed",
  "data": {
    "skill_id": "ovos-skill-weather"
  }
}
```

#### `gui.namespace.displayed`

Emitted when a namespace moves to the top of the active display stack.

```json
{
  "type": "gui.namespace.displayed",
  "data": {
    "skill_id": "ovos-skill-weather"
  }
}
```

---

### Status events forwarded to GUI clients

In `ovos-gui` 1.3.x, `NamespaceManager` subscribes to the following core bus messages. It
re-emits each one to connected Qt clients (via `forward_to_gui` → `mycroft.events.triggered` in
the `system` namespace), so the UI can react to listening/speaking state:

| Bus message type | Meaning |
|---|---|
| `recognizer_loop:wakeword` | Wake word detected |
| `recognizer_loop:record_begin` | Microphone opened |
| `recognizer_loop:record_end` | Microphone closed |
| `recognizer_loop:utterance` | [Utterance](life-of-an-utterance.md) recognized |
| `recognizer_loop:recognition_unknown` | Intended STT-empty forward; the listener actually emits `recognizer_loop:speech.recognition.unknown`, so in `ovos-gui` 1.3.x this subscription never fires |
| `speak` | [TTS](tts-plugins.md) about to speak |
| `recognizer_loop:audio_output_start` | Audio playback started |
| `recognizer_loop:audio_output_end` | Audio playback ended |
| `recognizer_loop:sleep` | Device going to sleep |
| `recognizer_loop:wake_up` | Device waking up |
| `mycroft.awoken` | Wake-up acknowledged |
| `mycroft.skill.handler.start` | A skill handler started |
| `mycroft.skill.handler.complete` | A skill handler completed |
| `complete_intent_failure` | No intent/fallback matched the utterance |
| `ovos.utterance.handled` | End of the utterance. Sent after a handler, after no match and after a cancel |
| `ovos.utterance.cancelled` | Utterance canceled |

`NamespaceManager` also forwards a set of legacy `enclosure.eyes.*` / `enclosure.mouth.*` /
`enclosure.weather.display` messages, kept for [Mark 1](mark1.md)-style enclosure animations.

!!! warning "Alpha channel only"
    The list is different in the alpha releases:

    - `ovos-gui` 1.4.0a1 to 1.5.x forward the record, sleep and awoken events as
      `ovos.listener.record.started`, `ovos.listener.record.ended`, `ovos.listener.sleep` and
      `ovos.listener.awoken`.
    - `ovos-gui` 1.6.0a1 and later give status events to the `on_status_event` method of each
      adapter. They also forward the `ovos.*` status topics of OVOS-GUI-1 and the
      `gui.ambient.*` topics.
    - `ovos-gui` 1.6.0a1 and later do not forward `recognizer_loop:sleep`, `mycroft.awoken` or
      `recognizer_loop:recognition_unknown`. They forward
      `recognizer_loop:speech.recognition.unknown`.
    - `ovos-gui` 1.6.0a2 and later also forward `ovos.notification.set` and
      `ovos.notification.clear`.

    The full list is in
    [`gui1.py`](https://github.com/OpenVoiceOS/ovos-gui/blob/dev/ovos_gui/gui1.py) and
    [`namespace.py`](https://github.com/OpenVoiceOS/ovos-gui/blob/dev/ovos_gui/namespace.py).

!!! note "Producer/consumer split for `enclosure.*`"
    The `enclosure.*` protocol has two independent halves in separate packages: `EnclosureAPI`
    (the skill-facing producer that emits `enclosure.*`, in
    [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client) alongside
    `GUIInterface`) and `EnclosureProtocolListener` (the consumer mix-in that wires those
    messages to overridable no-op handlers, in
    [`ovos-ui-enclosure-protocol`](https://github.com/OpenVoiceOS/ovos-ui-enclosure-protocol)).
    A hardware enclosure plugin can inherit `EnclosureProtocolListener` to receive the commands.
    [`ovos-PHAL-plugin-mk1`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1) does not use it.
    It is a `PHALPlugin`, and the `PHALPlugin` base class of
    [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) subscribes to the
    `enclosure.*` topics. The plugin overrides the handler methods.

!!! warning "Alpha channel only"
    In `ovos-ui-enclosure-protocol` 1.0.0a1 and later, `EnclosureProtocolListener` is not a
    mix-in. A plugin creates an instance and passes it the bus and one callback for each event
    that it needs.

    `ovos-workshop` 9.2.6a2 and later take `EnclosureAPI` from
    [`ovos-gui-api-client`](https://github.com/OpenVoiceOS/ovos-gui-api-client). In
    `ovos-bus-client` 2.1.2a2 and later, the `EnclosureAPI` class is deprecated.

---

## Qt WebSocket Protocol (Legacy Adapter)

> In `ovos-gui` versions below 1.6, `ovos-gui` itself serves this protocol on port 18181.

!!! warning "Alpha channel only"
    `ovos-gui` 1.6.0a1 and later do not serve this protocol. The
    `ovos-legacy-mycroft-gui-plugin` adapter serves it. See
    [Built-in adapters](gui-adapters.md#built-in-adapters) for how to install the adapter.

The messagebus messages above are mirrored to Qt clients as a separate set of
`mycroft.session.*` / `mycroft.gui.list.*` / `mycroft.events.triggered` wire messages over a
WebSocket connection. The full message catalog, with JSON examples for the connection
handshake, namespace stack management, session data sync, page management, and events, is
in **[GUI Protocol Messages](gui-protocol-messages.md)**.

---
**Read next:** [GUI Protocol Messages](gui-protocol-messages.md)
**Related:** [GUI Service (legacy)](gui-service.md) · [Screens on OVOS](gui-status.md) · [GUI Adapters](gui-adapters.md) · [GUI Skills](skill-gui.md) · [Bus Events](bus-events.md)
