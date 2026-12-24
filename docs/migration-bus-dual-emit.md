# Migrating Bus Topics Off the Legacy Namespace

<!-- agent-hint
covers: how to move bus producers and consumers from the legacy topic names to the ovos.* spec topics
source: OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/async_client.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/messages.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/intent_topics.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: bus-namespace-migration.md
-->

!!! abstract "In a nutshell"
    This page affects remote operators of a
    [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) network and anyone who
    produces or consumes bus messages.
    [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client) 2.x has a transitional
    bridge between the legacy topics and the `ovos.*` spec topics. The removal of the bridge is
    **Upcoming**. Move every producer and consumer to the `ovos.*` spec topics. Both spellings
    of a bridged topic work while the bridge is present.

    Follow the [migration checklist](#migration-checklist). For how the bridge works and its
    flags, see [Bus Namespace Migration](bus-namespace-migration.md).

!!! warning "Alpha channel only"
    The stable `ovos-bus-client` releases (1.x) have no bridge and do not translate topics. A
    1.x consumer that subscribes to an `ovos.*` topic does not receive the messages of a legacy
    producer. Upgrade a process before you move it to the `ovos.*` topics:

    ```bash
    pip install -U --pre "ovos-bus-client>=2.8.4a1"
    ```

!!! warning "A canonical emit sends two frames"
    The bridge translates an incoming legacy message on the **receive** side (`modernize`).
    From `ovos-bus-client` 2.8.3a1, an emit of a mapped `ovos.*` topic also sends a marked
    legacy twin frame. Listeners without the bridge receive that frame. One such `emit()` is
    two websocket messages by default. An emit of a legacy topic has no twin.

    To stop the twin, set the `OVOS_BUS_WIRE_LEGACY_TWINS=false` environment variable or
    `websocket.wire_legacy_twins: false` (2.8.4a1 or later). Do this only when every listener
    on the bus has the bridge or uses the `ovos.*` topics. This setting does not stop the
    `.intent` twin of an intent dispatch. `emit_legacy` controls that twin.

### The bus-client legacy-topic dual-emit and its removal

`MessageBusClient` bridges the legacy topic names (such as `mycroft.*` and
`recognizer_loop:*`) and the `ovos.*` spec names. Thus you can move one process at a time.

The two flags of the bridge, `modernize` and `emit_legacy`, are on by default. They are not
`MessageBusClient` constructor arguments. Set them with the environment variables
`OVOS_BUS_MODERNIZE` and `OVOS_BUS_EMIT_LEGACY`, or with the configuration keys
`websocket.modernize` and `websocket.emit_legacy`.

The bridge covers the topics in the `MIGRATION_MAP` table of
[`ovos-spec-tools`](https://github.com/OpenVoiceOS/ovos-spec-tools). See the
[Legacy ↔ spec table](bus-events.md#legacy-spec-migration). It also covers the
`<skill_id>:stop` dispatch, in one direction only: to the legacy `<skill_id>.stop` topic.
Intent registration (`register_vocab`, `register_intent`), the three `mycroft.skill.handler.*`
topics and `<skill_id>.stop.ping` are
[not bridged](bus-events.md#not-bridged-adopt-the-spec-directly).

The same flags also bridge the `.intent` suffix of intent dispatch topics. Subscribe to
`<skill_id>:<intent_name>`, not to `<skill_id>:<intent_name>.intent`. In code, compute the
topic with `ovos_spec_tools.intent_topics.canonical_intent_topic()`. See
[Intent dispatch topics](bus-namespace-migration.md#intent-dispatch-topics-the-intent-suffix-is-gone).

Three topics also change their payload, so a rename is not sufficient for them:

| Legacy topic and payload | Spec topic and payload |
|---|---|
| `detach_intent` `{"intent_name": "<skill_id>:<name>"}` | `ovos.intent.deregister` `{"skill_id", "intent_name", "lang" (optional)}` |
| `mycroft.skill.enable_intent` `{"intent_name"}` | `ovos.intent.enable` `{"skill_id", "intent_name", "lang" (optional)}` |
| `mycroft.skill.disable_intent` `{"intent_name"}` | `ovos.intent.disable` `{"skill_id", "intent_name", "lang" (optional)}` |

The bridge reshapes these payloads, but it cannot supply every field. A legacy enable or
disable message arrives on the spec topic without `skill_id`. A spec enable or disable message
arrives on the legacy topic with `intent_name` only.

## Migration checklist

1. Upgrade `ovos-bus-client` to 2.8.4a1 or later in every process that connects to the bus.
2. Rename each legacy topic that your code emits or subscribes to. Use the
   [Legacy ↔ spec table](bus-events.md#legacy-spec-migration).
3. Change the payload of `detach_intent`, `mycroft.skill.enable_intent` and
   `mycroft.skill.disable_intent` to the spec shape.
4. Adopt the spec directly for the topics that are
   [not bridged](bus-events.md#not-bridged-adopt-the-spec-directly).
5. Remove the `.intent` suffix from intent dispatch topics.
6. Delete each setting that sets `modernize` or `emit_legacy` to true. True is the default.
   Keep a `false` setting unless you want that direction on again.

For migration tooling, `ovos_spec_tools` exports the mapping tables `MIGRATION_MAP` and
`SPEC_TO_LEGACY`.

Lifecycle:

| Change | Active | Deprecated but functional | Dropped |
|---|---|---|---|
| Legacy topic names | `ovos-bus-client` before 2.2.0a1 | bridged, with both directions on by default from 2.3.0a1 | **Upcoming** |

---
**Read next:** [Updating From Older OVOS](updating-from-older-ovos.md)
**Related:** [For Remote Clients](updating-remote-clients.md) · [Version-Compatible Skills & Plugins](version-compat-guide.md) · [Bus Events Reference](bus-events.md) · [messagebus Service](bus-service.md) · [Spec Tooling](spec-tooling.md)
