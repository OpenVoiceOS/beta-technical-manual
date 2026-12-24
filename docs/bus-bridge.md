# Bus Bridges
<!-- agent-hint
covers: what a bus bridge must do, how it routes and translates sessions, and how policy applies at the boundary
source: OpenVoiceOS/architecture:bridge-1.md, OpenVoiceOS/architecture:intent-4.md, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/transformer_services.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/opm.py, OpenVoiceOS/ovos-adapt-pipeline-plugin:ovos_adapt/opm.py, JarbasHiveMind/HiveMind-core:hivemind_core/protocol.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: session.md
-->

!!! abstract "In a nutshell"
    A bridge is whatever component sits between the internal messagebus and
    an external channel, a satellite connection, a chat gateway, a link to
    another deployment, and makes messages on one side reach the other. It
    does two jobs and nothing more: it gives every external participant a
    stable address on the bus, and it carries their traffic across without
    changing what it means. Everything else people associate with a
    bridge, access policy, per-participant preferences, multi-device
    topologies, falls out of composing that address and that unchanged
    traffic with the rest of the platform's specifications.

??? info "📐 Formal specification"
    **[OVOS-BRIDGE-1 — Bus Bridge & Opaque Relay](https://github.com/OpenVoiceOS/architecture/blob/dev/bridge-1.md)**. Builds on [OVOS-MSG-1](https://github.com/OpenVoiceOS/architecture/blob/dev/msg-1.md), [OVOS-SESSION-1/2](session.md), [OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md), [OVOS-TRANSFORM-1](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md), and [OVOS-CONTEXT-1](context.md). See also the [spec index](architecture-specs.md).

## What a bridge actually does

To the internal bus, a bridge looks like the source of every message its
external participants send. To an external participant, the bridge is
its entire connection to the rest of the platform. A bridge treats what
arrives from outside as opaque: it does not need to understand a
participant's protocol beyond turning it into conformant bus messages and
back.

Two obligations make this work:

- **Give every participant a stable address.** The bridge sets a unique
  identifier for the participant in `context.source` of every inbound
  message. It generates one if the participant has none of its own. The
  bridge relays to a participant every bus message whose
  `context.destination` names it, which is how a reply finds its way
  back. So two participants that share a session, the reserved
  device-local session included, are still told apart. The bridge can
  also match on `session.session_id`, or on `site_id` for a group. A
  match on `session_id` alone cannot separate participants that share
  one.
- **Carry context unchanged.** Everything in a message's context crosses
  the bridge exactly as it arrived, apart from the identifier fields: a
  bridge can translate identifiers as messages cross the boundary (see
  below). Anything a deployment wants to do beyond that, restrict a
  participant, prefer a pipeline, seed a context entry, is a separate
  layer sitting on top of a transparent bridge, not a change the bridge
  makes on its own initiative.

A bridge also names the group of a participant, for example a household
or a room. When it can determine the group, it writes `session.site_id`
and overrides the value that the client sent. If it cannot, it keeps the
client's value and adds no default. Group routing uses `site_id`.

On its own initiative, a bridge changes only a few things. It sets
`source` on inbound messages. It can set `site_id` and translate
`session_id`. It can replace `source` on outbound messages to hide the
topology. It adds a session to an inbound message that has none. A bridge
that fabricates, drops or edits any other field impersonates the
participant or the platform.

The deployment sets a grace period for a participant that disconnects.
When the period ends, the bridge discards the messages that it cannot
deliver. It does not buffer them without limit.

## Identity translation (NAT)

A bridge may rewrite a participant's session identifier as it crosses the
boundary, translating between the participant's own naming and whatever
the server-side deployment expects. This is exactly Network Address
Translation applied to session identity: each side keeps its own
namespace, and the bridge maintains the mapping between them.

The mapping is keyed by **participant**, not by connection. A participant
that disconnects and reconnects later must get back the same server-side
identifier it held before, because state keyed on that identifier,
scheduler entries, skill registrations, a live intent context, depends
on the identifier staying stable across the gap. How the bridge
recognizes a returning participant as the same one is a deployment
concern outside the specification; that the mapping survives the
reconnect once recognized is not.

When a bridge maps `session_id`, the mapping is **total**. The bridge
maps every inbound `session_id`, including the reserved value
`"default"` and the forms that resolve to it: an empty or omitted
`session_id`, and an empty or absent `session`. The one exception is a
participant that a layer-2 grant authorises to act on the default
session. An unmapped `"default"` reaches the orchestrator's own
default-session store, not a server-side identifier.

## Two ways to carry a session

A bridge relates to the sessions it carries in one of two ways, chosen
per participant:

- **Relaying.** The external participant already speaks the session
  model and manages its own state. The bridge is a transparent pipe: it
  copies the session out of the external payload on the way in and back
  in on the way out, and never inspects or edits its content on its own.
  A satellite in a mesh, or a peer deployment across a federation link,
  works this way.
- **Managing.** The external participant has no concept of a session at
  all, a chat room, an SMS gateway, anything opaque. The bridge owns the
  session lifecycle on that participant's behalf: it assigns a session
  identifier per participant, builds a session object for messages that
  arrive without one, and folds the updates it observes back into its
  own store for the next message from that same participant.

A managing bridge fronting several concurrent participants must give
each one a distinct session identifier; that distinctness is what lets
the bridge correlate the platform's response events back to the
participant that triggered them.

## Where a bridge shows up

A bridge is not one component with one job description. The same
obligations underlie several shapes a deployment can take:

- **Satellite and server** — one or more lightweight satellites send
  utterances to a server that owns intent matching and skill dispatch,
  and receive spoken responses and the end-of-turn session back.
- **Cascading deployments** — a local deployment runs its own pipeline
  first and only forwards to a more capable remote deployment when
  nothing local matched, carrying what it already tried as context.
- **A satellite registering its own skills** on the server.
  [OVOS-INTENT-4](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-4.md)
  §11 scopes such a registration to the satellite's `session_id`. The
  Adapt and Padatious engines do not keep that scope: an intent that one
  satellite registers can match utterances from every session.
- **TTS as a service**, where a satellite with no local speech synthesis
  asks the server to render audio and ships it back across the bridge as
  encoded bytes instead of text.

None of these needs a protocol of its own. Each is what the bridge's two
obligations, addressing and unchanged relay, produce once combined with
the session, pipeline, and context mechanisms those pages already
describe.

## Policy at the boundary

Because a bridge carries session fields transparently, a deployment can
enforce policy simply by setting fields on the way in, no separate
protocol needed. A layer sitting at the bridge boundary can deny a
participant access to specific skills, intents, or pipeline stages by
populating the relevant denylist fields: `blacklisted_skills`,
`blacklisted_intents` and `blacklisted_pipelines`.
`blacklisted_skills` holds skill ids. `blacklisted_intents` holds
`<skill_id>:<intent_name>` pairs. `blacklisted_pipelines` holds pipeline
plugin ids, and one id denies all confidence tiers of the plugin. See
[Permissions](permissions.md#per-session-exclusions). OVOS-SESSION-1 also
registers six `blacklisted_*_transformers` fields.

There is no matching allowlist, so policy can only narrow what a
participant reaches, never grant it something the platform would not
otherwise offer. A gate that refuses a field that the client supplied MAY
emit `ovos.policy.denied` to make the refusal observable. The topic is
part of the specification, and no OpenVoiceOS component emits it. A
participant can likewise express a pipeline preference, and policy always
wins over preference where the two conflict.

!!! warning "Transformer fields have no effect"
    No OpenVoiceOS transformer runner reads the six
    `session.blacklisted_*_transformers` denylists or the six
    `session.*_transformers` lists. A bridge cannot deny or select a
    transformer for one participant. The `*_transformers` sections of
    `mycroft.conf` select the transformers for every session.

!!! warning "Alpha channel only"
    [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) 2.6.0a1 and
    later read `session.blacklisted_pipelines`. In 3.0.10a2 and later, one
    plugin id denies all confidence tiers of the plugin. Earlier alphas deny
    only the exact `session.pipeline` entry, for example
    `ovos-adapt-pipeline-plugin-high`. A stable `ovos-core` ignores the
    field.
    [`hivemind-core`](https://github.com/JarbasHiveMind/HiveMind-core)
    4.3.0a1 and later tell a client that they refused its message, with
    `hive.policy.denied`. A stable `hivemind-core` does not send it.

The one rule this depends on: a boundary component that injects policy
this way must reapply it on **every** message from the governed
participant, not once at connect time. A participant is the authority
over its own session content and may legitimately send a session that
omits the injected fields on a later message; a gate that only checks
once at the start has silently stopped gating the moment that happens.

---
**Related:** [Sessions](session.md) · [Scheduled Events](scheduler-service.md) · [Bus Service](bus-service.md) · [Intent Context](context.md) · [Permissions](permissions.md) · [Satellites](satellites.md) · [HiveMind](hivemind-agents.md) · [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/) · [hivemind-core](https://github.com/JarbasHiveMind/HiveMind-core)
