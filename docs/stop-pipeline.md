# Stop Pipeline

<!-- agent-hint
covers: The stop pipeline plugin in ovos-core: confidence tiers, targeted and global stop, ping-pong, stop vocabulary, session changes, bus topics and configuration.
source: OpenVoiceOS/ovos-core:ovos_core/intent_services/stop_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/stop_service_legacy.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/pipeline.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/architecture:stop-1.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: pipelines-overview.md
-->

!!! success "Maturity — Mature ⬤⬤⬤⬤⬤"
    Long-lived and actively maintained. Depend on it freely. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    This is the part of OVOS that listens for "stop", "stop everything", or the same words in your language and makes the assistant quit whatever it is doing: interrupting a spoken reply, ending a question, or halting a task a skill started. Because being able to stop is so essential to a voice assistant, OVOS treats it as a built-in, always-on feature rather than an optional add-on. It works in any language that ships the right word list. For the wider system this fits into, see the [Fallback Pipeline](fallback-pipeline.md) or the [Glossary](glossary.md).

This is a flow stage: part of every standard pipeline rather than a matcher you choose between.

The sections below are for people who deploy or customize OVOS.

!!! warning "Alpha channel only"
    This page describes the `ovos-core` 3.x prereleases. `ovos-core` 2.1.1, which the testing channel installs, dispatches `stop:skill` and `stop:global`, and broadcasts `mycroft.stop`. It pings each skill only on `{skill_id}.stop.ping`, and it puts no time limit on a match call. It does not use the candidate order of this page: it asks the skills in `session.active_skills`, and stops the first one to answer yes. When none answers yes, it stops the first skill in that list.

??? info "📐 Formal specification"
    The stop plugin is specified by **[OVOS-STOP-1: Stop Pipeline Plugin](https://github.com/OpenVoiceOS/architecture/blob/dev/stop-1.md)**, built on **[OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**. See the [spec index](architecture-specs.md).

The **stop pipeline** is a core component of the OpenVoiceOS (OVOS) [pipeline architecture](pipelines-overview.md). It defines the logic responsible for stopping ongoing interactions with active skills. This includes aborting responses, halting speech, and terminating background tasks that skills may be performing.

Because stopping is a **fundamental feature of a voice assistant**, it is implemented as a **dedicated pipeline plugin**, rather than a fallback or intent handler. STOP-1 §3 defines the stop plugin as an ordinary **pipeline plugin**. `skill-ovos-stop` is superseded. PIPELINE-1's first-match-wins rule places a high-confidence stop stage *first* in `session.pipeline` (STOP-1 §7). That placement is why stop works: the stage intercepts "stop" before any other pipeline plugin claims the bare word.

!!! note "Spec model and topic names"
    STOP-1 distinguishes two outcomes: the reserved `intent_name` `stop`, and the plugin's own `global_stop`. A generic **stop** cascades to the handler with the strongest claim on the session: the plugin builds its candidate list from `session.response_mode` and `session.active_handlers` (the recency record, PIPELINE-1 §7.1), pings them with `ovos.stop.ping`, collects `ovos.stop.pong` (`can_handle`) within a window (STOP-1 recommends 0.5 s and no more than 1 s; `ovos-core` waits 0.5 s), and returns a `Match` on the reserved `stop` name targeting the first positive responder in candidate order, dispatched on `<skill_id>:stop`. A handler that does not answer within the timeout counts as `can_handle: false`.

    `global_stop` covers two cases (STOP-1 §5.1): explicit "stop everything" vocabulary, and a generic stop with `active_handlers` empty (or containing only the stop plugin itself). When a ping round produces **no positive responder** and `active_handlers` is not empty, STOP-1 §4.1 says that the plugin MUST select the first candidate: the skill that holds `response_mode`, or else the most recent `active_handlers` entry, and MUST NOT escalate to `global_stop`. The `global_stop` `Match` clears `active_handlers`, `converse_handlers` and `response_mode` atomically, and its handler broadcasts `ovos.stop`, which every active component subscribes to.

    | Spec topic (STOP-1 §8) | Legacy name |
    |---|---|
    | `ovos.stop.ping` / `ovos.stop.pong` | `{skill_id}.stop.ping` / `skill.stop.pong` |
    | `<skill_id>:stop` — targeted-stop dispatch (reserved name) | `stop:skill` → `{skill_id}.stop` |
    | `<pipeline_id>:global_stop` — global-stop dispatch | `stop:global` |
    | `ovos.stop` — global-stop broadcast | `mycroft.stop` |
    | `session.active_handlers` — recency input to the cascade | `Session.active_skills` |

---

## Implementation

**Module:** `ovos_core.intent_services.stop_service.StopService`
**Pipeline plugin ID:** `ovos-stop-pipeline-plugin`
**Stage names:** `ovos-stop-pipeline-plugin-high`, `ovos-stop-pipeline-plugin-medium`, `ovos-stop-pipeline-plugin-low` (deprecated aliases: `stop_high`, `stop_medium`, `stop_low`)

`StopService` subclasses `ConfidenceMatcherPipeline`. Its `pipeline_id` is `ovos-stop-pipeline-plugin`. A global-stop match has this id as its `skill_id`. A targeted-stop match has the `skill_id` of the skill that it stops. Because it is a `ConfidenceMatcherPipeline`, the single base plugin ID auto-expands into three confidence-tier matchers: `match_high`, `match_medium` and `match_low`. You reference these in the pipeline as `ovos-stop-pipeline-plugin-high`, `-medium`, and `-low`. It ships inside [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core):

```ini
[project.entry-points."opm.pipeline"]
ovos-stop-pipeline-plugin = "ovos_core.intent_services.stop_service:StopService"
```

---

## Purpose

A voice assistant must always be capable of responding to a "stop" command. Whether the user says *"stop," "stop everything,"* or another localized phrase, OVOS must quickly:

* Determine if a skill is actively responding


* Allow skills to confirm whether they can be stopped


* Abort conversations, questions, or spoken responses

The `stop` pipeline guarantees this behavior through a flexible plugin system and localized vocab matching.

A skill takes part with the method `stop()` or `stop_session(session)`, and with `can_stop(message)`. A skill that implements `stop()` or `stop_session()` must also implement `can_stop()`. See [Skill Classes](skill-classes.md).

!!! info "There is no barge-in"
    Nothing interrupts the assistant just because you start talking. A stop command is an
    ordinary utterance. In the default configuration, say the wake word first, then *"stop"*.
    No wake word is necessary while a skill waits for your reply, with
    `listener.continuous_listen`, or after a first command with
    `listener.hybrid_listen` (both `false` by default).
    `listener.mute_during_output`
    (default `false`) only controls whether the microphone keeps listening for the wake word
    while audio plays, and `listener.fake_barge_in` only lowers playback volume while a
    recording is in progress. Neither cancels speech on its own.

---

## How it works

The stop pipeline exposes three confidence tiers.

### High-confidence (`ovos-stop-pipeline-plugin-high`)

Triggered when a user says an **exact** match (`voc_match(..., exact=True)`) for the `stop` or `global_stop` vocab, e.g.:

* "Stop"


* "Stop that"


* "Stop everything" (`global_stop` vocabulary)


* "Pára" or "Pare" (in Portuguese)


* "Stopp" (in German)

The plugin:

1. Collects the session's stop candidates, skipping session-blacklisted ones and the stop plugin itself. A skill holding the session's `response_mode` window comes first, ahead of the recency list; the session's active handlers follow in recency order.


2. Emits the `ovos.stop.ping` broadcast STOP-1 defines, and also pings each active handler on its per-skill topic `{skill_id}.stop.ping`. Both go out on every targeted stop round; a global stop sends no ping. The `ovos-workshop` base class listens to both forms and sends one pong for each round. The per-skill form serves skills that subscribe only to their own topic, and `ovos-core` logs a warning that names the release that removes it (`ovos-core` 4.0.0) and tells skill authors to subscribe to `ovos.stop.ping`. The plugin then waits up to `0.5s` for `ovos.stop.pong` (legacy: `skill.stop.pong`) replies carrying `can_handle`.


3. Dispatches `<skill_id>:stop` (legacy: `{skill_id}.stop`) to the first positive responder in candidate order. Pongs are re-sorted into that order before the winner is picked, so the answer that arrived first does not decide the round.


4. If no skill is active, or the utterance matched `global_stop`, emits a **global stop**: `ovos.stop` (legacy: `mycroft.stop`). If skills are active but no responder answered positively, the plugin dispatches `<skill_id>:stop` to the first candidate: the skill that holds the `response_mode` window, or else the most recent active handler (STOP-1 §4.1 step 5). It does not escalate to a global stop.


If the session blacklists remove every candidate of a `stop` utterance, the plugin returns no match.

### Medium-confidence (`ovos-stop-pipeline-plugin-medium`)

A containment match (`exact=False`) of the same `stop` / `global_stop` vocabulary: a whole vocabulary entry must be in the utterance, with other words permitted around it. When it matches, it delegates to `match_low` to compute a confidence score. A phrase such as "can you please stop?" reaches this tier.

### Low-confidence (`ovos-stop-pipeline-plugin-low`)

Scores the utterance against the `stop` vocab list via fuzzy matching (`match_one`), adds a small bonus when active skills are present, and rejects anything below `min_conf` (default `0.5`). It is a permissive catch-all for phrases that contain no full vocabulary entry.

The default [pipeline](pipelines-overview.md) has `ovos-stop-pipeline-plugin-high` and `ovos-stop-pipeline-plugin-medium` only. To use the low tier, add `ovos-stop-pipeline-plugin-low` to `intents.pipeline`.

```mermaid
flowchart TD
    U[Utterance] --> V{Matches stop /\nglobal_stop vocab?}
    V -->|no| N[No match]
    V -->|global_stop, or stop with\nno active skill| G[Global stop\nbroadcast ovos.stop]
    V -->|stop, skills active| C{Candidate left after\nthe blacklist?}
    C -->|no| N
    C -->|yes| P[Ping the candidates\novos.stop.ping]
    P --> W{Any skill replies\ncan_handle: true?}
    W -->|yes| D[Dispatch stop to the first\npositive responder]
    W -->|no| R[Dispatch stop to the\nfirst candidate]
```

*Diagram: an utterance that matches the stop vocabulary either targets the highest-ranked candidate skill that confirms it can stop, or gives a global stop broadcast. The global stop applies to the "stop everything" vocabulary, and to a stop with no active skill. When no skill confirms, the stop goes to the first candidate, which is a skill that waits for a reply, or else the most recent one.*

---

## Localization

The plugin supports stop commands in multiple languages using `.voc` files bundled in `ovos-core` under `ovos_core/intent_services/locale/<lang>/`:

```text
ovos_core/intent_services/locale/
  en-us/
    stop.voc
    global_stop.voc
  pt-pt/
    stop.voc
    global_stop.voc

```

`match_high` and `match_medium` use the `stop` and `global_stop` vocabularies. `match_low` computes the score from the `stop` list only, and then uses the `global_stop` vocabulary to select a global stop. Not every language ships both files. In a language that has no `stop.voc`, `match_medium` and `match_low` do not match.

---

## Session Integration

The stop plugin interfaces with the OVOS [session system](session.md):

* A targeted stop removes only the target skill from `session.active_handlers`, and ends the `response_mode` of that skill. The match of a global stop empties `active_handlers`, `converse_handlers` and `response_mode`. At the dispatch, the orchestrator adds the stop plugin itself to `active_handlers` and `converse_handlers`, so each list then holds only that entry


* A skill in `session.blacklisted_skills` is never the stop target and gets no per-skill ping. The `ovos.stop.ping` broadcast still reaches it, and the plugin ignores its reply


* `session.blacklisted_intents` can refuse one target (`<skill_id>:stop`) or the global stop (`ovos-stop-pipeline-plugin:global_stop`)


* The stop match carries the updated session. The orchestrator commits it before the dispatch, so the change stays also when the stop handler fails

---

## Bus Events

| Event | Direction | Purpose |
|---|---|---|
| `<pipeline_id>:global_stop` (legacy: `stop:global`) | in | Global-stop dispatch. Its handler emits the `ovos.stop` broadcast, and the orchestrator then emits `ovos.utterance.handled` |
| `<skill_id>:stop` (legacy: `stop:skill` → `{skill_id}.stop`) | out | Targeted stop dispatch to one skill |
| `ovos.stop.ping` | out | Broadcast asking active handlers whether they can stop, per STOP-1. The `ovos-workshop` base class answers it |
| `{skill_id}.stop.ping` | out | The same question addressed to one skill, emitted alongside the broadcast. A compatibility form for skills that subscribe only to their own topic. `ovos-core` 4.0.0 removes it. The base class answers it too |
| `ovos.stop.pong` (legacy: `skill.stop.pong`) | in | Handler's `can_handle` reply |
| `ovos.stop` (legacy: `mycroft.stop`) | out | Universal stop broadcast |
| `ovos.audio.stop` (legacy: `mycroft.audio.speech.stop`) | out | Stops speech. The plugin sends it before the dispatch of a targeted stop, whether or not speech plays |
| `{skill_id}.stop.response` | in | Result of the skill's stop (`result`, and `error` on failure) |
| `mycroft.skills.abort_question` | out | Ends a waiting `get_response()` after the skill confirms the stop |
| `ovos.skills.converse.force_timeout` | out | Ends a running `converse()` after the skill confirms the stop |

`<skill_id>:stop` and `<pipeline_id>:global_stop` are dispatch topics and fire the handler-lifecycle trio. The `ovos.stop.*` topics and `ovos.stop` do not.

## Configuration

The plugin reads its configuration from `intents.ovos-stop-pipeline-plugin` in `mycroft.conf`. When that section is absent or empty, it reads `skills.stop`. It reads one key, `min_conf` (default `0.5`), the floor of the score in the medium and low tiers. If you set any key in `intents.ovos-stop-pipeline-plugin`, `match_timeout` included, put `min_conf` in that section too, because the plugin then ignores `skills.stop`.

```json
{
  "intents": {
    "ovos-stop-pipeline-plugin": {
      "min_conf": 0.5
    }
  }
}
```

The orchestrator bounds each match call of the plugin with `intents.ovos-stop-pipeline-plugin.match_timeout` (else `intents.match_timeout`, default 10 s; see [Core](core.md)). PIPELINE-1 §4.4 says that a deployment MUST set a plugin's match bound at or above any collection wait that the plugin runs internally. For this plugin, that wait is the 0.5 s pong window of STOP-1 §4.1 step 2, so with a bound below 0.5 s, the orchestrator can discard the stop match of each round in which a candidate does not answer before the bound ends.

## Design Philosophy

* **Low latency**: skills are pinged with a 0.5s wait, so stop resolves quickly


* **Extensible**: other plugins can extend or override this pipeline


* **Localized**: matching is language-aware via per-language vocab


* **Resilient**: falls back to a global `ovos.stop` broadcast when there is nothing to target. When no handler responds positively, it stops the first candidate: the skill that waits for a reply, or else the most recent one

---

## Summary

The `stop` pipeline ensures that OVOS is always in control. It handles interrupting a skill, canceling a conversation, or shutting down all interactions, with a language-aware foundation built into `StopService`.

It is **not considered optional**. All OVOS installations should include this pipeline by default.

---
**Read next:** [Fallback Pipeline](fallback-pipeline.md)
**Related:** [Pipelines Overview](pipelines-overview.md) · [Persona Pipeline](persona-pipeline.md) · [Converse Pipeline](converse-pipeline.md) · [OCP Pipeline](ocp-pipeline.md) · [Bus Events](bus-events.md#stop-pipeline) · [Session](session.md) · [Skill Classes](skill-classes.md)

*Source code: [OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core), [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*
