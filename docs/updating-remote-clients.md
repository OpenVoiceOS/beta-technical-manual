# Updating Remote Bus Clients From Older OVOS

<!-- agent-hint
covers: Changes to the bus package, topics, sessions and GUI messages that affect a remote bus client.
source: OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/session.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/gui.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/session.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/messages.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/stop_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/stop_service_legacy.py, OpenVoiceOS/ovos-audio:ovos_audio/audio.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-simple-listener:ovos_simple_listener/__main__.py, OpenVoiceOS/ovos-gui:ovos_gui/namespace.py, OpenVoiceOS/ovos-messagebus-chat-plugin:ovos_messagebus_chat_plugin/__init__.py, JarbasHiveMind/hivemind-ovos-agent-plugin:pyproject.toml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: updating-from-older-ovos.md
-->

## In a nutshell

The entries below are for code that connects to the bus as a separate process:
[HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellites, custom dashboards, external automation, or any code
that parses raw wire messages instead of going through a skill. Entries
are in date order: start at the version you run and
read forward to your target version. For the big-ticket migrations (the
changes with the widest blast radius, including the bus-client dual-emit
bridge), see
[Updating from Older OVOS](updating-from-older-ovos.md#big-ticket-migrations).

## If you consume the message bus remotely (HiveMind and other clients)

### `mycroft-messagebus-client` package retirement (package-level, not wire-level)

Every repo in the org switched its dependency and imports from the
upstream `mycroft-messagebus-client` package, which provides
`mycroft_bus_client`, to
[`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client). This is a
Python import change, not a wire change: listed here because it is the
package-level ancestor of the topic-level migration below.

- Migration: `from mycroft_bus_client import Message` →
  `from ovos_bus_client.message import Message` (or
  `from ovos_bus_client import Message`). Replace
  `from mycroft_bus_client import MessageBusClient` with
  `from ovos_bus_client import MessageBusClient`.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before 2023-04 | |
| Deprecated but functional | the `isinstance` compatibility of `04def5d` | removed in `1.0.3a1` (`68147ad`) |
| Dropped | starting `9396c71` (2023-04-05) | ovos-bus-client's own extraction |

The ecosystem-wide dependency swap landed at `b1a9d39e16` (2023-04-11) in
`ovos-core`, and matching one-line swaps in `ovos-audio` (`426a48b`) and
`ovos-messagebus` (`a1bc1c1`), all within the same week.

### HiveMind agent protocol and messagebus-solver removed from ovos-bus-client

`ovos_bus_client/hpm.py` (`OVOSProtocol`) and
`ovos_bus_client/opm.py` (the `neon.plugin.solver`-based chat class) were
deleted, along with the `hivemind.agent.protocol` entry point.

- Migration: replace `from ovos_bus_client.hpm import OVOSProtocol` with
  `from hivemind_ovos_agent_plugin import OVOSAgentProtocol`, from
  [`hivemind-ovos-agent-plugin`](https://github.com/JarbasHiveMind/hivemind-ovos-agent-plugin)
  (`OVOSProtocol` is an alias of it). The entry-point name
  `hivemind-ovos-agent-plugin` is the same, so the `hivemind-core`
  configuration needs no change.

    !!! warning "Alpha channel only"
        `pip install -U --pre hivemind-ovos-agent-plugin`. The stable 0.1.0 requires
        `ovos-bus-client<2.0.0`. `hivemind-core` 4.6.2a1 and later prereleases install
        this package as a dependency.

- Migration: replace `ovos_bus_client.opm` (QuestionSolver-based chat) with
  [`ovos-messagebus-chat-plugin`](https://github.com/OpenVoiceOS/ovos-messagebus-chat-plugin).
  It implements `ChatEngine` and keeps the session of each chat for multi-turn state. The entry
  point changes from `ovos-solver-bus-plugin` (group `neon.plugin.solver`) to `ovos-messagebus`
  (group `opm.agents.chat`). Change each persona file that names the old plugin. See
  [ovos-messagebus-chat-plugin](agent-plugins-reference.md#ovos-messagebus-chat-plugin).

    !!! warning "Alpha channel only"
        `pip install -U --pre ovos-messagebus-chat-plugin`. The plugin has no stable release.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `d526e99` | |
| Deprecated but functional | none: no release has a deprecation shim | |
| Dropped | `2.0.0a1` | (ovos-bus-client `d526e99`, #207, 2026-05-18) |

### Per-service legacy topic migrations (spec-bus adoption, 2026-06)

The listener, audio and core services use
[`ovos_spec_tools.SpecMessage`](https://github.com/OpenVoiceOS/ovos-spec-tools) constants for most
of the topics in the table below. Some subscriptions and emits keep the legacy name, for example
`recognizer_loop:record_begin` in `ovos-audio` and `mycroft.stop` in `ovos-dinkum-listener`. Wire
compatibility with legacy producers and consumers comes from the `ovos-bus-client` bridge
(receive-side re-dispatch plus marked legacy wire twins for canonical emits).

!!! warning "Alpha channel only"
    `pip install -U --pre ovos-core ovos-audio`. A raw client has no bridge of its own. Use
    `ovos.utterance.handle` only against `ovos-core` 2.2.0a2 or later. Use `ovos.utterance.speak`
    only against `ovos-audio` 2.0.0a1 or later. The stable `ovos-core` 2.1.1 listens on
    `recognizer_loop:utterance`, and the stable `ovos-audio` 1.2.0 listens on `speak`. The stable
    `ovos-bus-client` 1.5.0 does not translate.

    Two listeners also have a flag in some prereleases: `ovos-simple-listener` 0.3.x and
    `ovos-dinkum-listener` 0.7.x emit the legacy utterance topic unless `legacy_namespace` is
    `false`.

| Legacy topic | Spec topic | Landed in |
|---|---|---|
| `recognizer_loop:utterance` | `ovos.utterance.handle` (`SpecMessage.UTTERANCE`) | [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) `1672e35ed0` (#772/#775) · ovos-dinkum-listener `d9dc04e` (#232) · ovos-simple-listener `af77ef6` (#30, first tag `0.4.0a1`) · mycroft-classic-listener `4458a3f` (#23, `1.0.0a1`) |
| `speak` | `ovos.utterance.speak` (`SpecMessage.SPEAK`) | ovos-audio `d730aef` (#165, `2.0.0a1`) |
| `mycroft.awoken` | `SpecMessage.LISTENER_AWOKEN` | ovos-dinkum-listener `d9dc04e` · mycroft-classic-listener `4458a3f` |
| `recognizer_loop:record_begin` / `record_end` | `SpecMessage.LISTENER_RECORD_STARTED` / `_ENDED` | ovos-dinkum-listener `d9dc04e` · mycroft-classic-listener `4458a3f` |
| `mycroft.mic.listen` | `SpecMessage.MIC_LISTEN` | ovos-dinkum-listener `d9dc04e` · mycroft-classic-listener `4458a3f` · ovos-audio `d730aef` (#165, `2.0.0a1`) |
| `recognizer_loop:audio_output_start` / `_end` | `SpecMessage.AUDIO_OUTPUT_STARTED` / `_ENDED` | ovos-audio `d730aef` (#165, `2.0.0a1`, the emit side) · ovos-dinkum-listener `d9dc04e` · mycroft-classic-listener `4458a3f` |
| `recognizer_loop:sleep` | `SpecMessage.LISTENER_SLEEP` | ovos-dinkum-listener `d9dc04e` · mycroft-classic-listener `4458a3f` |
| `mycroft.stop` | `ovos.stop` | ovos-core `690cb42` (#802, first tag `3.0.0a1`) |
| `<skill_id>.stop.ping` | `ovos.stop.ping` | ovos-core `d33849758f` (#932, first tag `3.2.9a1`). The bus client does not bridge this pair: ovos-core sends both until 4.0.0 |
| `complete_intent_failure` | `ovos.intent.unmatched` | ovos-core `2178788d97` (#788, first tag `2.3.0a1`) |
| `stop.openvoiceos.stop.response` | removed, not replaced | ovos-core `2178788d97` (#788, first tag `2.3.0a1`): the stop plugin is not a skill. Do not count it as a participating skill in a global stop. Until ovos-core 4.0.0, a legacy bridge in the plugin emits `stop.openvoiceos.activate` with the skill id `stop.openvoiceos` |

This table is not complete. See the [legacy to spec table](bus-events.md#legacy-spec-migration).
For the stop topics, see [Stop Pipeline](stop-pipeline.md).

- Migration: subscribe to the `ovos.*` spec topics; the bus-client bridge keeps
  legacy producers and consumers working in the meantime (its own flags are
  `OVOS_BUS_MODERNIZE` / `OVOS_BUS_EMIT_LEGACY` / `OVOS_BUS_WIRE_LEGACY_TWINS`,
  see [Bus Namespace Migration](bus-namespace-migration.md)). Prefer
  `ovos_spec_tools.SpecMessage.*` constants over hardcoded topic strings,
  because their literal values are not always the same as
  the legacy strings they replace.
- A sender on `ovos-bus-client` 2.8.3a1 or later puts two frames on the wire for one canonical
  emit of a mapped topic. A raw client receives both. The second frame is on the legacy topic and has
  `context._namespace_compat_twin: true`. If you handle the `ovos.*` topic, drop this frame when
  you already received the matching `ovos.*` frame. An old client can copy the marker into a
  reply, so do not drop a frame on the marker alone. The `.intent` copy of an intent dispatch has
  `context._intent_compat_twin: true`.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | legacy-only, before the per-service SpecMessage migrations (2026-06) | |
| Deprecated but functional | bridged: receive-side re-dispatch everywhere, plus wire twins for canonical emits since bus-client `2.8.3a1` | |
| Dropped | no release removes the bridge | The removal of the bridge from `ovos-bus-client` is planned |

`ovos-core` has no `legacy_namespace` flag. From `ovos-core` 2.2.0a2, the utterance entry
subscribes only to `ovos.utterance.handle`. A legacy `recognizer_loop:utterance` from an old
satellite reaches it through the bus-client bridge, not through a core-side compatibility flag.

### SESSION-1 spec adoption: shipped

!!! warning "Alpha channel only"
    This entry applies from `ovos-bus-client` 2.11.4a1 (`pip install -U --pre ovos-bus-client`). The
    `SessionManager` of the stable 1.5.0 also stores named sessions.

`SessionManager` stores only the `"default"` session, as one live object. Code that holds a
reference to that object sees the changes that other code makes to it. The client owns a named
session: its full state is on each Message, and `SessionManager` keeps no copy. Do not expect a
change to a named `Session` object to persist to the next utterance. Keep the session that the
replies carry, and send it with your next Message. See [Session](session.md).

`SessionManager` is the `ovos-spec-tools` session registry, with the bus handlers of
`ovos-bus-client` added to it. Session TTL and pruning are deprecated (`prune_sessions` logs a
deprecation warning).

`serialize()` omits an empty override field (SESSION-1 §3.4). On the wire, an absent override key
means "deployment default". A `Session` of `ovos-bus-client` fills `pipeline`, `blacklisted_skills`,
`blacklisted_intents` and `blacklisted_pipelines` from the local configuration when the message has
none, so it can send these keys.

- Migration: read sessions through `Session.deserialize()`/the `Session`
  class, not by holding raw references or indexing the raw wire dict.

### GUI wire protocol: template rework in the alpha releases

No stable release of `ovos-gui` contains the template rework. The `PageTemplates` enum and the
matching `show_*` helpers are in the separate package
[`ovos-gui-api-client`](https://github.com/OpenVoiceOS/ovos-gui-api-client), which has a stable
release.

!!! warning "Alpha channel only"
    From `ovos-gui` 1.6.0a1, the WebSocket server for Qt clients on port `18181` is in the adapter
    `ovos-legacy-mycroft-gui-plugin`, and not in `ovos-gui`. A Qt client needs this adapter in the
    environment of `ovos-gui`. The adapter has no PyPI release. An `ovos-gui` version below 1.6
    has the server built in. See [GUI Adapter Plugins](gui-adapters.md#built-in-adapters).

    On the messagebus, an application names a `SYSTEM_*` template in `gui.page.show` instead of a
    QML page.

    From `ovos-bus-client` 2.11.21a1, the image helpers of `GUIInterface` send a local image file
    as a `data:` URI, not as a file path. A `gui.value.set` message can carry `null`, and `ovos-gui`
    1.6.0a1 or later removes that key. A remote GUI client must accept both.

    From `ovos-bus-client` 2.11.30a1, each `gui.*` message of its `GUIInterface` carries `skill_id`
    in its context. If the interface sends it while a message is handled, it also carries the
    context of that message. The `ovos.notification.api.*` messages do not carry this context. A
    client that ignores the context needs no change.

### Legacy `mycroft.*`/`recognizer_loop:*` topic bridge scheduled for removal

!!! warning "Alpha channel only"
    `pip install -U --pre ovos-bus-client`. The bridge is on by default from `ovos-bus-client` 2.3.0a1.
    The stable 1.5.0 has no bridge.

The removal of the bridge is planned. No release removes it. Without the bridge,
`MessageBusClient` does not translate between the legacy topics and the `ovos.*` topics. Move each
HiveMind satellite to the `ovos.*` topics while the bridge translates the two spellings. See
[Migrating Bus Topics Off the Legacy Namespace](migration-bus-dual-emit.md).

---

**Read next:** [Version-Compatible Skills & Plugins](version-compat-guide.md)
**Related:** [Updating from Older OVOS](updating-from-older-ovos.md) · [Bus Service](bus-service.md) · [Satellites](satellites.md)
