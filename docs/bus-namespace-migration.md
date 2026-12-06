# Bus namespace migration

!!! abstract "In a nutshell"
    The [Formal Specifications](architecture-specs.md) renamed many legacy bus topics into the
    `ovos.*` namespace. `ovos-bus-client` bridges old and new names automatically, so producers
    and consumers can each switch at their own pace. The bridge is a pending removal. See the
    warning below.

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

The canonical legacy to spec topic map lives in the `NamespaceTranslator` from
[`ovos-spec-tools`](spec-tooling.md), and each `MessageBusClient` applies it in two
directions. On the **receive** side, an incoming message re-dispatches to local listeners
under the other spelling (`modernize`). On the **emit** side, a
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

- A legacy-spelled or unmapped `emit()` sends exactly **one** message over the websocket: the
  topic the caller chose. A canonical emit of a mapped topic sends **two** on current defaults:
  the canonical frame plus its marked legacy twin (see above).
- When a frame arrives back over the websocket (to every connected client, including the
  sender), each client's `on_message` handler locally re-dispatches it under its counterpart
  topic(s) too, using the translator to reshape the payload where the shape changed. This
  re-dispatch is a listener-delivery convenience *inside each process*, not a wire frame. The
  broadcast server itself never creates counterpart frames; any twin on the wire came from the
  emitting client.
- **listen**: subscribing to *either* name (`bus.on(...)`) also delivers the counterpart, with
  **de-duplication** so a handler that would match both fires exactly once.

The result: a producer and a consumer can each switch from a legacy topic to its `ovos.*`
spec name **in any order, with no coordination**, without every component switching at once.

### Turning the bridges off

Each direction is independently controllable (default `true`), via environment
variable or bus configuration:

| Direction | Env var | Config key | Effect |
|---|---|---|---|
| modernize | `OVOS_BUS_MODERNIZE` | `websocket.modernize` | a received **legacy** topic is also locally re-dispatched under its `ovos.*` counterpart |
| emit_legacy | `OVOS_BUS_EMIT_LEGACY` | `websocket.emit_legacy` | a received **`ovos.*`** topic is also locally re-dispatched under its legacy counterpart. When it is off, the client also sends no legacy wire twin and no `.intent` wire twin |
| wire_legacy_twins | `OVOS_BUS_WIRE_LEGACY_TWINS` | `websocket.wire_legacy_twins` | a canonical emit of a mapped topic also sends its legacy wire twin. It has an effect only when `emit_legacy` is on, and it does not gate the `.intent` wire twin |

`modernize` acts only on receive, in the process that sets it. `emit_legacy` also controls
the wire twins, so `emit_legacy=false` stops legacy listeners on other processes from getting
the legacy topic. A deployment whose components all speak `ovos.*` can set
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
spelling. Config-gated, on by default. Test rigs get the same behavior from `FakeBus` in `ovos-utils`.

Two practical rules for authors:

- Code and tests should **compute** the canonical topic with
  `ovos_spec_tools.intent_topics.canonical_intent_topic(...)`, rather than hard-coding either
  spelling. Literal `.intent` listeners are deprecated but not broken.
- The spelling goes canonical when **either** side modernizes: the skill registers canonical
  (`ovos-workshop`) **or** the matcher canonicalizes (`ovos-padatious` strips the suffix at
  registration. Adapt is unaffected: its intent names come from `IntentBuilder`, never from
  filenames, so there was no suffix to strip). Pinning one side back does **not** restore the
  old spelling.

!!! warning "The bridge is scheduled for removal"
    [ovos-bus-client#272](https://github.com/OpenVoiceOS/ovos-bus-client/pull/272) is an
    open kill-switch pull request that deletes the bridge entirely: after it merges,
    clients speak `ovos.*` spec topics and nothing else, and a client that starts with the
    `modernize` or `emit_legacy` flag explicitly enabled raises `RuntimeError`. Its stated merge condition is a fleet
    already upgraded to spec topics. Migrate remote consumers to the spec names ahead of
    it.

!!! note "Bridged is not the same as conformant"
    [`ovos-test-harness`](spec-tooling.md) asserts spec behavior on the
    canonical `ovos.*` topics. A component becomes *spec-conformant* once it
    speaks `ovos.*` directly. The bridge keeps it **interoperable** in the
    meantime, but it does not make it conformant.

---
**Read next:** [messagebus Service](bus-service.md)
**Related:** [Bus Events Reference](bus-events.md) · [Bus-Client Dual-Emit Bridge (migration checklist)](migration-bus-dual-emit.md) · [Spec Tooling](spec-tooling.md)
