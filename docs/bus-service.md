# Bus Service

<!-- agent-hint
covers: the messagebus server, its websocket configuration, message shape and main topics
source: OpenVoiceOS/ovos-messagebus:ovos_messagebus/event_handler.py, OpenVoiceOS/ovos-messagebus:ovos_messagebus/__main__.py, OpenVoiceOS/ovos-messagebus:ovos_messagebus/load_config.py, OpenVoiceOS/ovos-messagebus:ovos_messagebus/ssl_utils.py, OpenVoiceOS/ovos-messagebus:ovos_messagebus/backends/webrockets_backend.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/ocp.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/gui.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: bus-reconnect.md
-->

!!! success "Maturity — Mature ⬤⬤⬤⬤⬤"
    Long-lived and actively maintained. Depend on it freely. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    The messagebus is the shared channel that lets all the separate parts of OpenVoiceOS talk to one another. Picture a group radio frequency: whatever one part says is heard by everyone tuned in, and each part simply pays attention to the messages meant for it and ignores the rest. There's no traffic controller deciding who gets what. Every message goes to everybody. It's how the listener, the brain, the audio, and the screen all stay in sync. See the [Architecture Overview](architecture-overview.md) for how the pieces fit together, or the [Glossary](glossary.md) for unfamiliar terms.

??? info "📐 Formal specification"
    The `{type, data, context}` envelope, the `source`/`destination` routing keys, the `forward`/`reply`/`response` derivations, and the session carrier that rides in every message are all normative. See **[OVOS-MSG-1 — Bus Message](https://github.com/OpenVoiceOS/architecture/blob/dev/msg-1.md)**, **[OVOS-SESSION-1 — Session Carrier](https://github.com/OpenVoiceOS/architecture/blob/dev/session-1.md)**, **[OVOS-SESSION-2 — Session Lifecycle](https://github.com/OpenVoiceOS/architecture/blob/dev/session-2.md)**, and **[OVOS-BRIDGE-1 — Bus Bridge & Opaque Relay](https://github.com/OpenVoiceOS/architecture/blob/dev/bridge-1.md)** (how satellites relay messages across a [HiveMind](hivemind-agents.md) mesh, see the [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/)), plus the [spec index](architecture-specs.md). The sections below describe the reference implementation. Where it diverges from the spec, the spec wins.

The **messagebus** is the central nervous system of the OVOS platform. All services communicate by publishing and subscribing to typed `Message` objects through this central WebSocket broker.

**In plain terms:** every OVOS service (core, audio, listener, GUI) connects to one shared WebSocket. Whatever any service emits, every other service receives. There is no central router deciding who gets what. Services just listen for the message types they care about and ignore the rest.

---

## Overview

`ovos-messagebus` is a fan-out WebSocket broker. Each message received from one client is broadcast verbatim to every connected client. The bus performs no routing and no transformation.

!!! warning "Alpha channel only"
    A prerelease `ovos-messagebus` drops three kinds of frame: a frame that is not JSON, a frame that is valid JSON but not an object, and a Message whose `context.session` is present, not null, and not an object. For the third kind, it broadcasts `ovos.session.rejected` to every client.

```mermaid
flowchart TD
    subgraph MB["ovos-messagebus"]
        IOLOOP["Tornado IOLoop (daemon thread)"]
        IOLOOP --- HANDLER["MessageBusEventHandler<br/>(Tornado WebSocketHandler)"]
        HANDLER --- CONN["client_connections: list<br/>Fan-out broadcast"]
    end
    MB --- CORE["ovos-core"]
    MB --- AUDIO["ovos-audio"]
    MB --- GUI["ovos-gui"]
```

*Diagram: ovos-messagebus's Tornado IOLoop drives a MessageBusEventHandler that fans out messages via client_connections, with ovos-core, ovos-audio, and ovos-gui connected as example clients.*

The clients above connect via `ovos-bus-client`.

The broker has little logic beyond fan-out: it holds a list of open WebSocket connections and,
for each message that one client sends, writes that same message to every open connection.
The Tornado I/O loop shown in the box runs this on its own daemon thread, so it does not block
whichever process embeds it.

`ovos-core`, `ovos-audio`, and `ovos-gui` above are just three
example clients. Anything speaking the same WebSocket protocol, including your own scripts, can
connect and take part with the same permissions as any other client.

The sequence below traces one client's connect handshake and one broadcast round-trip:

```mermaid
sequenceDiagram
    participant C1 as Client A
    participant Bus as ovos-messagebus
    participant C2 as Client B

    C1->>Bus: open WebSocket connection
    Bus->>C1: connected (session_id="default")
    Bus->>Bus: append client to client_connections
    C1->>Bus: emit Message
    Bus->>C1: broadcast Message (fan-out, includes sender)
    Bus->>C2: broadcast Message (fan-out)
```

*Diagram: Client A opens a WebSocket connection and gets a connected reply, then emits a Message that the bus broadcasts back to Client A and out to Client B.*

---

## Running the Server

```bash
ovos-messagebus

# or
python -m ovos_messagebus

```

The server reads connection parameters from `mycroft.conf` (`websocket` section) and starts listening on a daemon thread. On SIGTERM/SIGINT the daemon thread exits with the main process. No explicit cleanup is required.

---

## Configuration

All settings live under the `websocket` key in `mycroft.conf`:

```json
{
  "websocket": {
    "host": "127.0.0.1",
    "port": 8181,
    "route": "/core",
    "ssl": false,
    "shared_connection": true,
    "max_msg_size": 25,
    "async_sender": false
  }
}

```

| Key | Default | Description |
|---|---|---|
| `host` | `"127.0.0.1"` | Bind address. The shipped default restricts to localhost; set `"0.0.0.0"` to bind all interfaces. A `containers` install by [`ovos-installer`](ovos-installer.md) sets `0.0.0.0`; set `OVOS_INSTALLER_MESSAGEBUS_HOST=127.0.0.1` for the installer to keep the bus local. |
| `port` | `8181` | TCP port. The GUI service uses a separate port, `18181` by default (config key `gui_websocket.base_port`). |
| `route` | `"/core"` | WebSocket URL path. Full URL: `ws://host:port/core`. |
| `ssl` | `false` | Serve (and connect) over `wss://` instead of `ws://`. A prerelease Tornado `ovos-messagebus` terminates TLS itself — it uses `ssl_cert`/`ssl_key` if set, otherwise generates a self-signed pair on first start (needs the `ssl` extra). The stable server ignores this key and serves `ws://`. A prerelease `ovos-bus-client` (2.11.31a1 or later) builds its URL from this same key. The `MessageBusClient()` of the stable `ovos-bus-client` 1.5.0 ignores the key and connects to `ws://`, unless the code passes `ssl=True`. See the TLS note below; [HiveMind](hivemind-agents.md) is the other route to encrypted transport. |
| `shared_connection` | `true` | When `true`, all skills in ovos-core share one bus client. Set `false` to give each skill its own client. One skill then cannot remove or replace the handlers that another skill registered on a shared client. This does not isolate skills on the bus: each connection receives all messages and can emit any message. |
| `async_sender` | `false` | Prerelease `ovos-bus-client` only. Opt-in perf flag: move outbound socket writes onto one dedicated daemon thread reading a bounded queue, instead of every emitting thread serializing on the socket's send lock. Ordering is unchanged; a send error surfaces in the sender thread's log rather than the caller's. Also settable via the `OVOS_BUS_ASYNC_SENDER` env var. The queue holds 5000 frames. When it is full, `emit()` drops the frame and logs an error. The key and the variable act on the client (`ovos-bus-client`), not on the server. |
| `max_msg_size` | `25` | Max WebSocket frame size in megabytes. |

!!! warning "Alpha channel only"
    TLS on the server needs a prerelease: `pip install -U --pre "ovos-messagebus[ssl]>=0.2.7a1"`.
    The stable `ovos-messagebus` 0.0.10 ignores `websocket.ssl`, `ssl_cert` and `ssl_key`, and
    serves `ws://`. It also does not have the checks for malformed frames that this page
    describes. With `websocket.filter` on, it does not relay a frame that it cannot deserialize.

    A client verifies the server certificate against the system trust store. It rejects the
    generated self-signed certificate unless the machine trusts it. Add that certificate to the
    system trust store, or set `ssl_cert` and `ssl_key` to a certificate that the clients trust.
    The generated file is `ovos-messagebus.crt` in
    `$XDG_DATA_HOME/OpenVoiceOS/ovos-messagebus/certs/`. It names only `localhost`, the hostname
    of the machine and `127.0.0.1`.

    The `async_sender` key needs a prerelease of `ovos-bus-client`.

`filter` / `filter_logs` are also recognized (code-level defaults in the messagebus event
handler are `filter` off, `filter_logs` `["gui.status.request", "gui.page.upload"]`) but are not
part of the shipped `mycroft.conf` `websocket` section.

!!! danger "Security: the bus has no authentication, keep it local"
    The messagebus has **no authentication**, and **no encryption** by default (on a prerelease
    `ovos-messagebus`, `websocket.ssl` adds TLS, not access control; the stable server has no TLS). **Any** client that can connect gets control of everything installed skills and plugins expose over the bus, up
    to root-level system control (reboot, shutdown, factory-reset) **if** an AdminPHAL system
    plugin such as `ovos-PHAL-plugin-system` is installed and enabled (see
    [phal.md](phal.md#security-model)). Treat it like an open door to the whole assistant.

    - **Keep it bound to localhost** (`host: "127.0.0.1"`, the shipped default). Only set
      `"0.0.0.0"` if you fully control the network, and **never port-forward 8181** to the
      internet.
    - For **remote access** (satellites, phones, other rooms), do not expose the bus. Use
      [HiveMind](hivemind-agents.md), which adds authentication and encryption on top.
    - This is also why the bus is a trust boundary: a malicious skill or plugin on the device
      already has full access, so only install software you trust.
    - **The GUI WebSocket needs the same treatment.** `ovos-gui` serves a second, equally
      unauthenticated socket on port `18181`, and messages received there are translated into
      emits on this bus, so it carries the same authority. A stable install ships
      `gui_websocket.host` as `0.0.0.0`, so this unauthenticated socket listens on every
      interface. Set it to `127.0.0.1` unless a remote display needs it.

    !!! warning "Alpha channel only"
        The `ovos-config` prereleases ship `gui_websocket.host` as `127.0.0.1`, like the bus.
        Widen it to `0.0.0.0` only for a remote display. Without a remote display, make sure
        that your config does not carry a `0.0.0.0` value.
        `ovos-gui` 1.6.0a1 and later does not open this socket. Only the adapter
        `ovos-legacy-mycroft-gui-plugin` opens it.

    See [Privacy & Security](privacy-security.md) for the full trust model.

---

## Implementation: `MessageBusEventHandler`

**Module:** `ovos_messagebus.event_handler.MessageBusEventHandler`, in [`ovos_messagebus/event_handler.py`](https://github.com/OpenVoiceOS/ovos-messagebus/blob/dev/ovos_messagebus/event_handler.py)

Tornado `WebSocketHandler` subclass implementing the OVOS messagebus. All connected clients share a single module-level connection list (`client_connections`).

### Broadcast Behavior

The bus is a fan-out: no routing and no topic subscriptions at the server level. Each message that a client sends is forwarded to every client (including the sender):

```python

# ovos_messagebus/event_handler.py — broadcast loop
for client in client_connections:
    client.write_message(message)

```

!!! warning "Alpha channel only"
    A prerelease `ovos-messagebus` does not forward the three malformed frame kinds above.

Subscription filtering is handled entirely in the client library (`ovos-bus-client`).

---

??? abstract "Technical Reference"

    - `main()`, in [`ovos_messagebus/__main__.py`](https://github.com/OpenVoiceOS/ovos-messagebus/blob/dev/ovos_messagebus/__main__.py): entry point initializing the Tornado application and IOLoop.


    - `MessageBusEventHandler.on_message()`, in [`ovos_messagebus/event_handler.py`](https://github.com/OpenVoiceOS/ovos-messagebus/blob/dev/ovos_messagebus/event_handler.py): core broadcast logic.


    - `load_message_bus_config()`, in [`ovos_messagebus/load_config.py`](https://github.com/OpenVoiceOS/ovos-messagebus/blob/dev/ovos_messagebus/load_config.py): configuration loader using `ovos-config`.
    
    ### `open()`
    
    Called when a new WebSocket connection is established. Writes a `connected` message (with `context.session.session_id = "default"`) to the new client only, then appends `self` to `client_connections`.
    
    ### `on_message(message)`
    
    Called for each incoming WebSocket frame. Broadcasts the raw message string to **all** connections. When `filter: true`, the message type, source, destination, and session are logged before broadcast.

    !!! warning "Alpha channel only"
        A prerelease first drops a frame that is not JSON, a frame that is valid JSON but not an object, and a Message whose `context.session` is present, not null, and not an object (it then broadcasts `ovos.session.rejected`).
    
    ### `check_origin(origin) → bool`
    
    Always returns `True`. OVOS does not enforce CORS/origin checks.
    
    ### `max_message_size`
    
    ```python
    config.get("websocket", {}).get("max_msg_size", 10) * 1024 * 1024
    ```
    
    The shipped `mycroft.conf` sets `max_msg_size` to 25, so the effective default is
    25 MB (the code's hardcoded fallback of 10 only applies if the key is absent).
    Tornado closes the connection when a message exceeds this size.
    
    ---
    

## Message Structure

Every message on the bus is a JSON object with three fields:

```json
{
  "type": "recognizer_loop:utterance",
  "data": {"utterances": ["what time is it"], "lang": "en-US"},
  "context": {"session": {"session_id": "default"}, "source": "listener"}
}

```

- `type`: identifies the event


- `data`: arbitrary JSON payload


- `context`: routing/session metadata

The server itself creates one message type: it sends `connected` to a client when that client opens a connection. All other types come from clients.

!!! warning "Alpha channel only"
    A prerelease `ovos-messagebus` also broadcasts `ovos.session.rejected` when it drops a Message with a malformed session. The `data` of that message holds `msg_type` and `reason`.

!!! note "Colon vs. dot: what a topic's shape tells you"
    A `:` in a topic's `type` marks it as **runtime-assembled dispatch**, built from identifiers to address a specific handler rather than broadcast. The canonical, most common shape is `<skill_id>:<intent_name>` (intent dispatch), but a few pipeline-internal topics also use the colon form, such as the fixed names `stop:global`, `converse:skill` and `question:query`. The fixed names are literal names, not `<skill_id>` templates. `converse:skill` leads to the dotted `{skill_id}.converse.request`. `question:query` goes to all skills, and the pipeline then sends `question:action.<skill_id>` to the skill with the best answer. So a colon means "dispatch / pipeline-internal, addressed at runtime", not exclusively skill-intent. Some legacy names are exceptions: the `recognizer_loop:*` names (such as `recognizer_loop:utterance`), `speak:b64_audio`, and the registration topics `padatious:register_intent` and `padatious:register_entity`. They are broadcast events, not dispatch. Most other events, requests, responses, and lifecycle signals use the dotted `<x>.<y>.<verb>` form.

    !!! warning "Alpha channel only"
        A prerelease `ovos-core` matches the global stop on `<pipeline_id>:global_stop`.

See [Bus Client](core-libraries.md#ovos-bus-client) for the `Message` Python API.

---

## Sessions

Every message may carry a `session` object inside its `context`. Sessions enable:

- Per-user conversational context


- Independent pipeline configuration per client


- Site/device identification (`site_id`)


- [Skill](skill-design-guidelines.md) and intent blacklisting per session

The default session (`session_id="default"`) is used by the local microphone. HiveMind satellites each have their own session.

A `session` that is entirely absent is normal. It just means "use the default session." A `session` key that is present but isn't a JSON object is a different case, a producer bug. The stable `ovos-bus-client` 1.5.0 does not check for it: the error causes a reconnect. An explicit `null` also causes this error in that client.

!!! warning "Alpha channel only"
    A prerelease `ovos-bus-client` treats an explicit `null` as an absent `session`. It discards a message with any other non-object `session` and logs a warning, so one malformed producer cannot force every client on the bus into a reconnect loop.

See [Bus Session](session.md) for full `Session` and `SessionManager` documentation.

---

## Message Targeting and Routing

The bus itself performs no routing. Every client receives every message. However, `context["source"]` and `context["destination"]` allow applications (notably HiveMind) to implement their own routing logic.

The `Message` object provides the three derivations defined in [OVOS-MSG-1 §5](https://github.com/OpenVoiceOS/architecture/blob/dev/msg-1.md) (the spec mandates the resulting message *shape*, not the method names):

- `.reply(msg_type, data)`: swap `source`↔`destination`, preserving context (MSG-1 §5.2)


- `.forward(msg_type, data)`: copy context verbatim under a new type (MSG-1 §5.1)


- `.response(data)`: shorthand for `reply(self.msg_type + ".response", ...)` (MSG-1 §5.3)

There is **no** central correlation/in-reply-to mechanism. Messages are fully async and self-contained. An asker that wants to match a `.response` back to its request does so itself, keyed on the `session` (MSG-1 §5.4).

---

## Key Message Categories

### Core / Intent Pipeline

Topic names below are the canonical spec names ([OVOS-PIPELINE-1 §9](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)). The legacy name is shown where current code still emits it. On a stable install, use the legacy name where the table gives one: the stable `ovos-bus-client` 1.5.0 does not bridge the names. See [Namespace migration](#namespace-migration) below for the bridge.

| Message type | Publisher | Consumers |
|---|---|---|
| `ovos.utterance.handle` (legacy: `recognizer_loop:utterance`) | `ovos-dinkum-listener` | the orchestrator (`ovos-core`) |
| `ovos.utterance.speak` (legacy: `speak`) | handler / skill | `ovos-audio` |
| `ovos.intent.unmatched` (legacy: `complete_intent_failure`) | the orchestrator | observers, for example `ovos-gui` (status event). No pipeline stage, fallback included, claimed the utterance |
| `ovos.utterance.handled` | the orchestrator | GUI clients (universal end-marker, §9.5) |

### Skill Manager

| Message type | Publisher | Consumers |
|---|---|---|
| `mycroft.skills.initialized` | `ovos-core` | GUI clients, tools |
| `skillmanager.list` | * | `ovos-core` |
| `ovos.skills.install` | * | `ovos-core` |

### Session Sync

| Message type | Publisher | Consumers |
|---|---|---|
| `ovos.session.sync` (deprecated, pre-spec) | a bus client, on connect | `ovos-core` |
| `ovos.session.update_default` | `ovos-core` | all clients (legacy default-session echo, deprecated) |

!!! warning "Alpha channel only"
    A prerelease bus client does not send `ovos.session.sync` on connect. `ovos-core` and
    standalone skill processes handle the topic when a client sends it.

### Connectivity / [PHAL](phal.md)

| Message type | Publisher | Consumers |
|---|---|---|
| `mycroft.network.connected` | `ovos-core`, `ovos-PHAL-plugin-connectivity-events` | skills, PHAL plugins, `ovos-core` |
| `mycroft.internet.connected` | `ovos-core`, `ovos-PHAL-plugin-connectivity-events` | skills, PHAL plugins, `ovos-core` |

!!! warning "Alpha channel only"
    A prerelease `ovos-core` publishes and consumes these two topics only when
    `skills.use_deferred_loading` is `true`. The default is `false`.

---

## Namespace migration

The stable `ovos-bus-client` 1.5.0 does not bridge legacy and `ovos.*` topic names.

!!! warning "Alpha channel only"
    A prerelease `ovos-bus-client` bridges legacy and `ovos.*` spec topic names automatically, so
    producers and consumers can each switch at their own pace. See
    [Bus namespace migration](bus-namespace-migration.md) for the full mechanism, the on/off
    switches, and the pending removal of the bridge.

---

## High-level API wrappers

`ovos-bus-client` ships four wrapper classes that give plugin and skill authors a typed method
call instead of hand-building `Message` objects for common subsystems: `GUIInterface`,
`OCPInterface`, `EnclosureAPI`, and `EventSchedulerInterface` (in `ovos_bus_client/apis/`). Skills
reach these through properties such as `self.gui`, `self.audio_service` (OCP),
`self.event_scheduler` and `self.enclosure` rather than importing the classes directly.

`OCPInterface`, `EnclosureAPI` and `EventSchedulerInterface` derive the outgoing `Message` from
the `Message` that the current handler received, so the `session` goes with it. The methods of
`OCPInterface` also accept an optional `source_message` argument. `EnclosureAPI` and
`EventSchedulerInterface` take no such argument.

Pass `source_message` when you call from a thread or a timer that has no message on its call
stack. Without it, the request carries the
client's own session, normally the default session. OCP can then act on the wrong device in a
deployment with several satellites.

!!! warning "Alpha channel only"
    A prerelease `GUIInterface` also takes the session from the handled `Message`, except in its
    notification methods (`show_notification`, `show_controlled_notification`,
    `remove_controlled_notification`). The
    `GUIInterface` of the stable `ovos-bus-client` 1.5.0 does not, so its messages carry the
    client's own session. In prereleases, `EnclosureAPI` is in
    [`ovos-gui-api-client`](https://github.com/OpenVoiceOS/ovos-gui-api-client), and the copy in
    `ovos-bus-client` is deprecated.

---

## Services That Connect to the Bus

| Service | Role |
|---|---|
| [ovos-core](core.md) | Intent pipeline, skill orchestration |
| [ovos-audio](audio-service.md) | [TTS](tts-plugins.md) rendering and audio playback |
| [ovos-gui](gui-service.md) | GUI namespace management |
| [ovos-dinkum-listener](speech-service.md) | Wake-word detection and [STT](stt-plugins.md) transcription |
| [ovos-PHAL](phal.md) | Hardware abstraction layer |

Source code: [OpenVoiceOS/ovos-messagebus](https://github.com/OpenVoiceOS/ovos-messagebus) (server) and [OpenVoiceOS/ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client) (client).

On the stable and testing channels, GUI clients connect to `ovos-gui`'s own WebSocket (`ws://localhost:18181/gui`), not directly to the messagebus.

!!! warning "Alpha channel only"
    `ovos-gui` 1.6.0a1 and later has no WebSocket server. The adapter
    `ovos-legacy-mycroft-gui-plugin` serves this socket. See
    [GUI Adapter Plugins](gui-adapters.md#built-in-adapters).

---

## Bus restart / reconnect behavior

When `ovos-messagebus` restarts, every connected `MessageBusClient` detects the drop, backs off,
and reconnects on its own. The bus keeps no queue: a client does not receive the messages that
the bus broadcast while the client was disconnected. With the stable `ovos-bus-client` 1.5.0, an
`emit()` call during the outage drops the message and logs the failure. See
[Bus restart / reconnect behavior](bus-reconnect.md) for the full mechanics and for how to serve
the bus over TLS.

!!! warning "Alpha channel only"
    With a prerelease `ovos-bus-client`, an `emit()` call during the outage waits up to 20
    seconds for the connection for each frame that it sends. An intent topic, or an `ovos.*` topic
    with a legacy twin, has two frames, so the call can take about 40 seconds. The client sends a
    frame if it reconnects in that time. If not, it drops the frame with a warning.

---

## Alternative Implementations

`ovos-messagebus` is the reference **Tornado**-based server and is all you need for a normal install (`pip install ovos-messagebus`). The Tornado backend is the default. Because the wire protocol is just JSON frames over a WebSocket, the server is interchangeable. Any process that fans messages out to all connected clients on the same route will work, and a drop-in replacement can be swapped in without touching clients. The RaspOVOS image and a virtualenv install by [ovos-installer](ovos-installer.md), for example, run a separate Rust reimplementation of the messagebus by default. See [Production Operations](production-operations.md).

A separate, drop-in Rust implementation exists as its own project for deployments that want lower overhead:

- [OscillateLabsLLC/ovos-rust-messagebus](https://github.com/OscillateLabsLLC/ovos-rust-messagebus): speaks the same OVOS wire protocol. Build and run it in place of the Python server. See that project's README for build and configuration details.

**In plain terms:** on a stable install, run the default Python (Tornado) server. Only reach for the Rust build if profiling shows the bus is a bottleneck.

!!! warning "Alpha channel only"
    `ovos-messagebus` also bundles an optional, higher-throughput **webrockets** backend
    (Python). Only prereleases of `ovos-messagebus` have this extra, so install it from the
    prerelease channel. It runs in place of the Tornado server:

    ```bash
    pip install -U --pre "ovos-messagebus[webrockets]>=0.2.1a1"
    python -m ovos_messagebus.backends.webrockets_backend
    ```

    It is early/alpha and not the default: it does **not** terminate TLS and does not honour
    `websocket.max_msg_size` (it refuses to start when `websocket.ssl` is set), so serve
    `wss://` with the Tornado backend. The repo ships a benchmark (`benchmark/run_benchmark.py`,
    `--compare`) that pits Tornado, webrockets, and the Rust server against each other. Its
    numbers put webrockets ahead at higher concurrency. On a stable install, stay on the
    default Tornado server unless profiling shows the bus is a bottleneck.

    **Known limitations of webrockets:** no TLS termination at all (see above).
    `max_msg_size` is silently ignored rather than enforced, so an oversized frame is not
    rejected the way it would be on the Tornado backend. It also does not implement the
    `MessageBusEventHandler.on()` emitter hook that the Tornado backend exposes for embedding
    custom server-side handlers. Treat webrockets as a throughput experiment, not as a drop-in
    with the same features.

---

## Filter / Debug Mode

Set `websocket.filter: true` in `mycroft.conf` to log each message before the broadcast. The bus writes these lines at `DEBUG` level, so set the log level too. Use `"log_level": "DEBUG"` for all services, or `"logging": {"bus": {"log_level": "DEBUG"}}` for the bus only. The `filter` setting does not change the delivery of a valid message.

```text
DEBUG: <msg_type> source: [...] destination: [...]
       SESSION: {...}

```

Messages listed in `filter_logs` are excluded from the log to reduce noise (default: `["gui.status.request", "gui.page.upload"]`).

On the stable `ovos-messagebus` 0.0.10, the bus does not parse a frame when `filter` is off. When `filter` is on, it builds a `Message` object for the log line, and handlers registered with `MessageBusEventHandler.on()` run only then. With `filter` on, it does not relay a frame that fails to deserialize.

!!! warning "Alpha channel only"
    A prerelease parses the JSON of every frame to find the three malformed kinds, and relays the
    original frame without change. From `ovos-messagebus` 0.2.5a1, the bus also builds a `Message`
    object when code in the same process registered a handler with `MessageBusEventHandler.on()`,
    so the handler runs with `filter` off. A frame that passed the check can still fail to
    deserialize. The bus then skips the log line and the handlers, writes a "failed to
    deserialize" debug line, and still sends the frame to every client.

---

## Bus recipes

For runnable patterns (connecting and waiting for a response, the `ovos-bus-client` CLI tools,
and watching live traffic with `ovos-busmon`), see [Bus recipes](bus-recipes.md).

---

Further reading: [protocol interoperability between OVOS and other assistant frameworks](https://blog.openvoiceos.org/posts/2025-10-24-protocol_interoperability).

---
**Read next:** [Security & Trust Model](security-model.md) · [Concepts Overview](concepts-overview.md)
**Related:** [Bus Events Reference](bus-events.md) · [Bus Session](session.md) · [ovos-core Overview](core.md) · [Configuration Overview](config.md) · [Watching the Bus](troubleshooting-bus.md) · [Bus Bridges](bus-bridge.md) · [GUI Adapter Plugins](gui-adapters.md)
