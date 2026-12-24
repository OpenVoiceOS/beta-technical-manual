# Bus recipes

<!-- agent-hint
covers: worked bus message exchanges and the bus command-line tools
source: OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/scripts.py, OpenVoiceOS/ovos-busmon:ovos_busmon/service.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-adapt-pipeline-plugin:ovos_adapt/opm.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/bus-recipes.md
see: bus-service.md
-->

!!! abstract "In a nutshell"
    A few small, runnable patterns for talking to a live bus directly, without going through a
    skill: connect and wait for a response, drive it from the command line, and watch traffic
    live.

## Bus recipes

A few small, runnable patterns for talking to a live bus directly, without going through a skill.

!!! warning "Alpha channel only"
    The topics `ovos.utterance.handle`, `ovos.utterance.speak`, `ovos.utterance.speak.b64`,
    `ovos.audio.speech` and `ovos.mic.listen` need a prerelease install. A stable
    `ovos-core` listens for `recognizer_loop:utterance`, not `ovos.utterance.handle`. A stable skill
    sends its reply only as `speak`. A stable `ovos-audio` takes `speak:b64_audio` and answers with
    `speak:b64_audio.response`. It does not emit `mycroft.mic.listen` afterwards.

### Connect, emit, and wait for a response

```python
from ovos_bus_client import MessageBusClient, Message

bus = MessageBusClient()
bus.run_in_thread()  # connects on a background daemon thread

# fire-and-forget
bus.emit(Message("ovos.utterance.handle", {"utterances": ["what time is it"], "lang": "en-US"}))

# request/response: send a message, then wait for a specific reply type
response = bus.wait_for_response(
    Message("intent.service.adapt.manifest.get"),
    reply_type="intent.service.adapt.manifest",
    timeout=3.0,
)
if response is not None:
    print(response.data)  # {"intents": [...]} — the registered Adapt intent manifest

bus.close()
```

!!! warning "Alpha channel only"
    With a prerelease install, `ovos.session.sync` can't be used this way. A tempting-looking
    request/response pair is `Message("ovos.session.sync")` replying with
    `ovos.session.update_default`. But `MessageBusClient.emit()` always auto-injects a
    `session` object into `message.context` before sending if one isn't already present. That
    turns every `ovos.session.sync` this client emits into a *session sync* (carrying context),
    not the legacy *bare default-session request* that triggers an echo. So it never gets a
    reply this way. `intent.service.adapt.manifest.get` above is a plain request/response pair
    with no such caveat.

`MessageBusClient()` with no arguments reads `host`/`port`/`route` from `mycroft.conf`'s
`websocket` section (see [messagebus Configuration](bus-service.md#configuration)).
`run_in_thread()` starts the WebSocket loop on a daemon thread so the call returns immediately.
`wait_for_response` blocks the calling thread until a message of `reply_type` arrives or the
timeout elapses, and returns `None` on timeout. Before the client connects for the first time,
`emit()` (which `wait_for_response` calls to send the request) waits for a connection.

!!! warning "Alpha channel only"
    A prerelease `emit()` waits up to about 20 seconds for a connection, then drops the message.
    For a topic with a legacy copy, such as `ovos.utterance.handle`, it sends two frames, so the
    wait can be about 40 seconds. For the manifest request, `wait_for_response` returns `None`
    after about 20 seconds plus `timeout=3.0`. Before the first connection,
    the `emit()` of the stable `ovos-bus-client` 1.5.0 waits without a limit. After a lost
    connection it does not wait: it drops the message and logs the failure.

Before you run this recipe, start the messagebus service and `ovos-core` with the Adapt pipeline
plugin installed. With only the messagebus, no component answers the manifest request and
`response` is `None`.

### From the command line

The [CLI tools](cli-tools.md#talking-to-a-running-ovos-ovos-bus-client) of
[`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client) wrap
the same client for quick, no-code interaction with a running assistant:

- `ovos-say-to "what time is it"`: inject an utterance as if spoken.
- `ovos-listen`: trigger listening, as if the wake word fired.
- `ovos-speak "hello"`: make OVOS speak a phrase.

### Watching the bus live

For interactively inspecting every message flowing across the bus (useful when a recipe above
isn't behaving as expected), run [`ovos-busmon`](https://github.com/OpenVoiceOS/ovos-busmon), a
browser-based web UI (FastAPI + Server-Sent Events) for live bus traffic. It subscribes like any
other client and streams each message to the browser as it is broadcast. It does not show the marked
legacy copies that [Bus namespace migration](bus-namespace-migration.md) describes.

The PyPI packages of `ovos-busmon` do not contain the web page, so `GET /` answers 404 after
`pip install ovos-busmon`
([ovos-busmon#65](https://github.com/OpenVoiceOS/ovos-busmon/issues/65)). Install it from a clone
in editable mode:

```bash
git clone https://github.com/OpenVoiceOS/ovos-busmon
cd ovos-busmon
pip install -e .
ovos-busmon
```

Then open `http://127.0.0.1:8005`. For configuration and security notes, see
[Watching the Bus: ovos-busmon](troubleshooting-bus.md).

!!! warning "Alpha channel only"
    `ovos-bus-client` ships an async/await-native `AsyncMessageBusClient` beside the
    threaded `MessageBusClient` used in the recipes above. Use it when the caller already runs an
    asyncio event loop (e.g. FastAPI servers) and must avoid a background thread. It needs the
    `async` extra: `pip install -U --pre "ovos-bus-client[async]"`.

## From a non-Python client: the JSON round trip

The bus speaks plain JSON frames over a WebSocket, so any language works: Dart, Kotlin,
JavaScript, anything with a WebSocket client. This is the full loop a companion app needs.
(Reminder: the raw bus has no auth. On anything beyond localhost, connect through
[HiveMind](hivemind-agents.md) instead. The frames below stay the same, and HiveMind wraps them.)
The [HiveMind docs](https://jarbashivemind.github.io/HiveMind-community-docs/) describe the protocol
and the client libraries.

!!! warning "Alpha channel only"
    Install `hivemind-core` with `pip install -U --pre hivemind-core`. A prerelease `hivemind-core`
    denies each message type that you did not allow for the client.

Grant each type that the client sends. In this example, `CLIENT_ID` is the node ID that
`hivemind-core add-client` prints:

```bash
hivemind-core allow-msg ovos.utterance.handle CLIENT_ID
```

Send an utterance (text in, as if the user had spoken it):

```json
{"type": "ovos.utterance.handle",
 "data": {"utterances": ["what time is it"], "lang": "en-US"},
 "context": {"session": {"session_id": "my-app"}}}
```

The reply arrives on the spec topic `ovos.utterance.speak`:

```json
{"type": "ovos.utterance.speak",
 "data": {"utterance": "It is quarter past six", "expect_response": false, "lang": "en-US"},
 "context": {"session": {"session_id": "my-app"}}}
```

With the default settings, the sender's bus client also puts a copy of the reply on the wire under
the legacy topic `speak`. The copy has `context._namespace_compat_twin` set to `true`. A component
that uses the legacy topic sends only `speak`. Subscribe to both topics. Ignore a frame that has
that key only when you already received the same message on the `ovos.*` topic. A legacy component
can copy the key into its only reply. The same rule applies to `ovos.audio.speech` (legacy
`speak:b64_audio.response`) and `ovos.mic.listen` (legacy `mycroft.mic.listen`). See
[Bus namespace migration](bus-namespace-migration.md).

When the work for an utterance ends, `ovos.utterance.handled` arrives with your session in
`context.session`. Zero, one or more reply frames can come before it.

!!! warning "Alpha channel only"
    A prerelease `ovos-core` emits `ovos.utterance.handled` for each utterance. On a stable install,
    the skill emits it when its intent, converse or fallback handler takes the utterance. A stable
    `ovos-core` emits it when no intent matches, when the utterance is cancelled, or for a global
    stop. A stable install does not emit it for an utterance that stops one skill.

[`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio) plays a reply on its own speakers only
for the `default` session. A client with its own `session_id` gets the text only. To receive the
synthesized **audio** over the same channel, send the remote-rendering request (spec topic
`ovos.utterance.speak.b64`, legacy `speak:b64_audio`). Set `listen` to the value of
`data.expect_response` from the reply frame:

```json
{"type": "ovos.utterance.speak.b64",
 "data": {"utterance": "It is quarter past six", "listen": false},
 "context": {"session": {"session_id": "my-app"}}}
```

`ovos-audio` answers with `ovos.audio.speech`: `data.audio` is the base64-encoded audio
file, alongside `tts_id` and the echoed `utterance`. With `"listen": true` the service also
emits `ovos.mic.listen` afterwards, re-opening the client's input channel.

Two things to keep straight for multi-turn state: the session travels **per message**.
Carry the full serialized session object in `context.session` on every frame and replay
what the server sends back, not just the `session_id` (see
[Session Aware Skills](session.md)). The
[OVOS-SESSION-1 specification](https://github.com/OpenVoiceOS/architecture/blob/dev/session-1.md)
defines the field list. Also filter incoming frames by your own `session_id`, since
the bus broadcasts each valid frame to every client.

---
**Read next:** [messagebus Service](bus-service.md)
**Related:** [CLI Tools](cli-tools.md) · [Bus Events Reference](bus-events.md)
