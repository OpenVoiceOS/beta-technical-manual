# Bus namespace migration
<!-- agent-hint
covers: the legacy to ovos.* topic bridge, wire twins, bridge flags and .intent suffix compatibility
source: OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/async_client.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/messages.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/intent_topics.py, OpenVoiceOS/ovos-utils:ovos_utils/fakebus.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/opm.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: bus-events.md
-->

!!! abstract "In a nutshell"
    The [Formal Specifications](architecture-specs.md) renamed many legacy bus topics into the
    `ovos.*` namespace. [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client)
    bridges legacy and spec names automatically, so producers and consumers can each switch at
    their own pace. The bridge is a pending removal. See the warning below.

!!! warning "Alpha channel only"
    The bridge is in the `ovos-bus-client` 2.x prereleases. The stable release 1.5.0 has no
    bridge. The `.intent` intent bridge needs 2.8.0a1 or later. The legacy wire twin of a
    namespace topic needs 2.8.3a1 or later. The `wire_legacy_twins` flag needs 2.8.4a1 or later.
    A client before 2.11.11a1 also sends a `.intent` twin to its `message` listeners. A client
    from 2.8.3a1 to 2.11.22a1 drops each marked namespace twin, also when it did not see the
    canonical frame.
    [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) 9.3.11a2 and later registers
    only the canonical intent topic. The intent bridge of `FakeBus` needs
    [`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils) 0.13.10a1 or later.

    Clients from 2.6.3a1 to 2.8.2a1 do not know the namespace twin marker. Such a client runs a
    handler twice for a canonical emit of a migrated topic from a 2.8.3a1 or later client.

    ```bash
    pip install -U --pre "ovos-bus-client>=2.11.23a1" "ovos-utils>=0.13.10a1"
    ```

## Namespace migration

The [Formal Specifications](architecture-specs.md) rename many bus topics into
the `ovos.*` namespace, for example `recognizer_loop:utterance` →
`ovos.utterance.handle` and `complete_intent_failure` → `ovos.intent.unmatched`
(the full list is the [legacy ↔ spec table](bus-events.md#legacy-spec-migration)).
A few families, such as the `mycroft.skill.handler.*` / `ovos.intent.handler.*`
trio, are deliberately **not** bridged. See that page's "Not bridged" note.
Renaming a topic across an
ecosystem of independently-released repos cannot happen in one coordinated step.
So **`ovos-bus-client` migrates automatically and incrementally**. The legacy
and the spec names interoperate while components move over.

The legacy to spec topic map is `MIGRATION_MAP` in `ovos_spec_tools.messages`, from
[`ovos-spec-tools`](spec-tools-lib.md). The `NamespaceTranslator` in the same module reads the
map, and each `MessageBusClient` applies it in two directions. The translator also maps one
topic that is built at run time. The targeted stop `<skill_id>:stop` has the legacy counterpart
`<skill_id>.stop`. The reverse direction is not mapped.

On the **receive** side, an incoming message re-dispatches to local listeners under the other
spelling. A legacy topic re-dispatches under its `ovos.*` name (`modernize`). An `ovos.*` topic
re-dispatches under its legacy name (`emit_legacy`). On the **emit** side, a
canonical emit of any mapped topic also puts a real, marked legacy-spelled twin frame on
the wire (gated on `emit_legacy`; escape hatch `OVOS_BUS_WIRE_LEGACY_TWINS` env var /
`websocket.wire_legacy_twins` config key, default on). Legacy-spelled
emits are not twinned — their canonical counterpart is delivered receive-side only. Intent
topics go through the separate intent bridge instead:

```mermaid
sequenceDiagram
    participant Producer
    participant Bus as ovos-messagebus
    participant Client as BusClient<br/>(any process)
    participant LegacyHandler as legacy topic<br/>handler
    participant SpecHandler as ovos.* topic<br/>handler

    Producer->>Bus: emit(recognizer_loop:utterance)
    Bus->>Client: broadcast<br/>recognizer_loop:utterance
    Client->>Client: on_message:<br/>NamespaceTranslator lookup
    Client->>LegacyHandler: dispatch<br/>recognizer_loop:utterance
    Client->>SpecHandler: locally re-dispatch<br/>ovos.utterance.handle
```

*Diagram: a producer emits the legacy recognizer_loop:utterance topic, the bus broadcasts it unchanged, and each receiving MessageBusClient uses the NamespaceTranslator to dispatch it to both the legacy handler and, re-dispatched locally, the spec ovos.utterance.handle handler.*

- An `emit()` of a legacy topic, or of a topic that neither bridge covers, sends **one** message
  over the websocket: the topic that the caller chose. With the default flags, two kinds of
  `emit()` send **two** messages. A canonical emit of a mapped topic sends the canonical frame,
  then its marked legacy twin. A canonical intent dispatch `<skill_id>:<intent_name>` sends the
  canonical frame, then its marked `.intent` twin.
- When a frame arrives back over the websocket (to every connected client, including the
  sender), each client's `on_message` handler locally re-dispatches it under its counterpart
  topic(s) too, using the translator to reshape the payload where the shape changed. This
  re-dispatch is a listener-delivery convenience *inside each process*, not a wire frame. The
  broadcast server itself never creates counterpart frames; any twin on the wire came from the
  emitting client.
- A twin frame carries a context marker: `_namespace_compat_twin` on a legacy namespace twin,
  `_intent_compat_twin` on a `.intent` twin. `MessageBusClient` removes the marker before it
  calls a topic handler. It does not send a twin to its `message` listeners. It delivers a
  `.intent` twin only to the listeners of the suffixed topic. It drops a namespace twin, because
  the canonical frame already delivered both names. If the client did not see that canonical
  frame, it treats the twin as an ordinary message. A program that reads the websocket directly
  gets both frames. It must not count the marked frame as a second event.
- **listen**: subscribing to *either* name (`bus.on(...)`) also delivers the counterpart, with
  **de-duplication** so a handler that would match both fires exactly once.

The result: a producer and a consumer can each switch from a legacy topic to its `ovos.*`
spec name **in any order, with no coordination**, without every component switching at once.

### Turning the bridges off

Each flag has the default `true`. Set it with the environment variable, or with the key in the
`websocket` section of `mycroft.conf`. The environment variable overrides the key. For the
environment variable, the values `1`, `true`, `yes` and `on` turn the flag on, and any other
value turns it off. For the key, use a JSON boolean. A client reads the flags when you construct
it, so restart the process after a change.

```json
{
  "websocket": {
    "modernize": true,
    "emit_legacy": true,
    "wire_legacy_twins": true
  }
}
```

| Direction | Env var | Config key | Effect |
|---|---|---|---|
| modernize | `OVOS_BUS_MODERNIZE` | `websocket.modernize` | a received **legacy** topic is also locally re-dispatched under its `ovos.*` counterpart. A received `.intent` intent topic with no twin marker is also re-dispatched under its canonical name |
| emit_legacy | `OVOS_BUS_EMIT_LEGACY` | `websocket.emit_legacy` | a received **`ovos.*`** topic is also locally re-dispatched under its legacy counterpart. When it is off, the client also sends no legacy wire twin and no `.intent` wire twin |
| wire_legacy_twins | `OVOS_BUS_WIRE_LEGACY_TWINS` | `websocket.wire_legacy_twins` | a canonical emit of a mapped topic also sends its legacy wire twin. It has an effect only when `emit_legacy` is on, and it does not gate the `.intent` wire twin |

`modernize` and `emit_legacy` each act in the process that sets them. `modernize` acts only on
receive. With `emit_legacy=false`, a process sends no legacy wire twin and no `.intent` wire
twin. It also does not re-dispatch a received `ovos.*` topic to its own legacy listeners.

A legacy listener in another process still gets a namespace topic if the bus client of that
process has `emit_legacy` on. It does not get the topic if its bus client has no bridge
(`ovos-bus-client` 1.x). A `.intent` listener in another process does not get an intent dispatch
from a process that has the flag off.

A deployment whose components all speak `ovos.*` can set
`emit_legacy=false` once no handler on any process still needs the legacy topic, and disable `modernize` once no legacy producers remain.

!!! warning "`modernize` is required, not cosmetic, on a canonical-only skill container"
    A skill container that only registers `ovos.*` handlers is not automatically safe from an
    older producer still emitting legacy topics. The wire frame it receives may be legacy-only.
    That skill hears it at all *because* its own `MessageBusClient`
    re-dispatches the legacy arrival under its `ovos.*` counterpart on receive, per `modernize`
    being on. Disabling `modernize` on such a container does not just drop a redundant delivery.
    It silently stops that container from ever hearing a legacy producer again. Never disable
    `modernize` on a skill container while any producer in the fleet may still be on legacy
    topics. Treat the default `true` as the safe choice everywhere except a deployment that has
    fully verified every producer speaks `ovos.*`.

### Intent dispatch topics: the `.intent` suffix is gone

A related, separately-bridged rename: per-intent dispatch topics use the canonical
`<skill_id>:<intent_name>` with **no `.intent` suffix**. Older `ovos-workshop` releases build
the topic from the Padatious resource *filename*, so the extension leaked onto the wire. A
skill with `food.order.intent` listens on `<skill_id>:food.order.intent` there. `ovos-workshop`
registers `<skill_id>:food.order` (OVOS-MSG-1 §2.1.1).

`ovos-bus-client` bridges the skew with two stateless rules: every canonical intent topic
emitted also goes out as its `.intent`-suffixed twin (marked as a twin, so nothing double-fires),
and every *unmarked* suffixed topic received is locally re-dispatched under its canonical
spelling. Config-gated, on by default. Test rigs get the same behavior from `FakeBus` in
[`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils).

Two practical rules for authors:

- Code and tests should **compute** the canonical topic with
  `ovos_spec_tools.intent_topics.canonical_intent_topic(...)`, rather than hard-coding either
  spelling. Literal `.intent` listeners are deprecated. For a canonical dispatch, such a listener
  gets the message only when the same client (or the same `FakeBus`) has no listener on the
  canonical topic. The two spellings share one de-duplication guard, so the guard drops the second
  delivery.
- The spelling goes canonical when **either** side modernizes: the skill registers canonical
  (`ovos-workshop`) **or** the matcher canonicalizes
  ([`ovos-padatious`](https://github.com/OpenVoiceOS/ovos-padatious-pipeline-plugin) strips the suffix at
  registration. Adapt is unaffected: its intent names come from `IntentBuilder`, never from
  filenames, so there was no suffix to strip). Pinning one side back does **not** restore the
  old spelling.

!!! warning "The removal of the bridge is planned"
    The bridge is a transition layer. Its removal is planned, and no release removes it. Move
    remote producers and consumers to the `ovos.*` spec names while both spellings work.

!!! note "Bridged is not the same as conformant"
    [`ovos-test-harness`](spec-test-harness.md) asserts spec behavior on the
    canonical `ovos.*` topics. A component must speak `ovos.*` directly to be
    *spec-conformant*. The topic names are not sufficient: the specs also have
    rules for payloads, context and lifecycle. The bridge keeps a legacy
    component **interoperable**, but it does not make it conformant.

---
**Read next:** [messagebus Service](bus-service.md)
**Related:** [Bus Events Reference](bus-events.md) · [Bus-Client Dual-Emit Bridge (migration checklist)](migration-bus-dual-emit.md) · [For Remote Clients](updating-remote-clients.md) · [Spec Tooling](spec-tooling.md) · [ovos-test-harness](spec-test-harness.md)
