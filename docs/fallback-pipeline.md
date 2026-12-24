# Fallback Pipeline

<!-- agent-hint
covers: The fallback pipeline plugin of ovos-core, with its priority stages, skill integration, configuration and bus topics.
source: OpenVoiceOS/ovos-core:ovos_core/intent_services/fallback_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/fallback.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-workshop:ovos_workshop/permissions.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/pipeline.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-skill-fallback-unknown:ovos_skill_fallback_unknown/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: fallbacks.md
-->

!!! success "Maturity — Mature ⬤⬤⬤⬤⬤"
    Long-lived, battle-tested, and actively maintained. Depend on it freely. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    When you say something and none of your assistant's regular skills know how to respond, the fallback pipeline is the safety net. It tries one last set of "catch-all" skills so the assistant still says something instead of going silent. Think of it as the help desk that gets your question only after everyone else has passed on it. It asks these backup skills which of them can answer, and gives the request to the willing skill that comes first in priority order. See the [Converse Pipeline](converse-pipeline.md) for what runs before this, or the [Glossary](glossary.md) for terms.

This is a flow stage: part of every standard pipeline rather than a matcher you choose between.

The sections below are for people who deploy or customize OVOS.

??? info "📐 Formal specification"
    The fallback plugin is specified by **[OVOS-FALLBACK-1 — Fallback Pipeline Plugin](https://github.com/OpenVoiceOS/architecture/blob/dev/fallback.md)**, built on **[OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**. See the [spec index](architecture-specs.md).

The **Fallback Pipeline** in **OpenVoiceOS (OVOS)** manages how fallback skills are queried when no primary skill handles a user's utterance. It coordinates multiple fallback handlers, so the system still attempts to respond even when regular intent matching fails.

!!! note "How the spec frames it"
    A **fallback skill** declares no intent patterns. Instead it receives the raw utterance at query time and decides for itself whether it can respond (FALLBACK-1 §2). This is the right pattern for open-domain QA, LLM completions, and any coverage that cannot be modelled as a grammar.

    The plugin builds an ordered handler pool from each skill's registered `priority` and the session preference `session.fallback_handlers` (FALLBACK-1 §5; `ovos-core` orders only by registered `priority` and does not read `session.fallback_handlers`). It sends one broadcast `ovos.fallback.ping` to the whole pool, collects `ovos.fallback.pong` replies, and returns a `Match` for the willing skill that ranks highest in pool order (FALLBACK-1 §6). `ovos-core` uses the topics `ovos.skills.fallback.ping` and `ovos.skills.fallback.pong`. The spec names this the **reserved `intent_name` `fallback`** (PIPELINE-1 §7.3). In `ovos-core` the `Match` carries the `match_type` `ovos.skills.fallback.{skill_id}.request` and no `intent_name`. If the pool is exhausted it returns `None`, and the orchestrator emits `ovos.intent.unmatched`.

    The high/medium/low stages below are one fallback plugin loaded at several pipeline positions, each restricted to a `priority` range (FALLBACK-1 §8.2).

---

## Implementation

**Module:** `ovos_core.intent_services.fallback_service.FallbackService`
**Pipeline plugin ID:** `ovos-fallback-pipeline-plugin`
**Stage names:** `ovos-fallback-pipeline-plugin-high`, `ovos-fallback-pipeline-plugin-medium`, `ovos-fallback-pipeline-plugin-low` (deprecated aliases: `fallback_high`, `fallback_medium`, `fallback_low`)

`FallbackService` subclasses `ConfidenceMatcherPipeline`, so the single base ID auto-expands into the three `match_high`/`match_medium`/`match_low` matchers exposed as `ovos-fallback-pipeline-plugin-high`, `-medium`, and `-low`. It ships inside `ovos-core`:

```ini
[project.entry-points."opm.pipeline"]
ovos-fallback-pipeline-plugin = "ovos_core.intent_services.fallback_service:FallbackService"
```

---

## Pipeline Stages

| Pipeline ID | Priority Range | Description | Use Case |
|---|---|---|---|
| `ovos-fallback-pipeline-plugin-high` | `0 < p ≤ 5` | High-priority fallback skills | Critical fallback handlers |
| `ovos-fallback-pipeline-plugin-medium` | `5 < p ≤ 90` | Medium-priority fallback skills | General fallback skills |
| `ovos-fallback-pipeline-plugin-low` | `90 < p ≤ 101` | Low-priority fallback skills | Catch-all or chatbot fallback skills |

Each matcher filters registered fallbacks with `range.start < priority ≤ range.stop` (exclusive start, inclusive stop). Lower priority numbers run first. A fallback that registers without a priority defaults to `101`, placing it in the low tier. Priorities can be overridden by users via config.

---

## How It Works

```mermaid
flowchart TD
    U["Utterance<br/>(earlier stages did not match)"] --> H["-high<br/>(0 < p ≤ 5)"]
    H -- no willing skill --> S["other medium-confidence<br/>stages"]
    S -- no match --> M["-medium<br/>(5 < p ≤ 90)"]
    M -- no willing skill --> L["-low<br/>(90 < p ≤ 101)"]
    H -- willing skill --> D["ovos.skills.fallback.<br/>{skill_id}.request"]
    M -- willing skill --> D
    L -- willing skill --> D
    L -- no willing skill --> N["ovos.intent.<br/>unmatched"]
```

*Diagram: the high-priority fallback skills get an utterance that earlier stages did not match. The other medium-confidence stages follow (the medium-confidence OCP stage runs earlier), then the medium and low priority fallback skills. The utterance goes to the first willing skill, or ends as ovos.intent.unmatched.*

1. The pipeline reaches a fallback stage. Only the stages before it in [`session.pipeline`](session.md) failed to match. In the [default pipeline](pipelines-overview.md), `-high` runs after the medium-confidence OCP stage and before the other medium-confidence stages, and `-medium` and `-low` are the last two stages


2. `FallbackService.match_high/medium/low()` filters registered fallbacks to the stage's priority range


3. It pings candidates via `ovos.skills.fallback.ping` (carrying the priority `range`) and collects `ovos.skills.fallback.pong` acknowledgements (`skill_id`, `can_handle`). By default it waits at most 0.5 seconds


4. Candidates are sorted by priority ascending; the winning match dispatches to that skill via `ovos.skills.fallback.{skill_id}.request`


5. The winner is the first skill in priority order that answered `can_handle: true` and that the fallback mode allows. The pipeline does not select a skill that is listed in [`session.blacklisted_skills`](session.md). No other fallback skill gets the utterance, also when the handler of the winner returns `False`


6. If no fallback skill accepts the utterance, no fallback response is generated

!!! warning "Alpha channel only"
    The service drops a pong whose `context.utterance_id` or session id differs from the round that it waits on. A stale or concurrent round cannot answer it. A stable `ovos-core` does not do this check.

    When no stage claims the utterance, the orchestrator emits `ovos.intent.unmatched`. A stable `ovos-core` emits `complete_intent_failure` instead.

---

## Skill Integration

Skills integrate as fallbacks by:

* Inheriting from `FallbackSkill` and decorating one handler with `@fallback_handler(priority=...)` (lower number = higher priority; default `50`)


* Implementing `can_answer(self, message)` to declare upfront whether the skill is willing to try (utterances are in `message.data["utterances"]`)


* On startup [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) registers the skill's lowest handler priority with the service via `ovos.skills.fallback.register`


* Returning `True` from a handler when it handled the utterance, `False` when it did not. The pipeline selects the skill from the `can_answer()` replies before it calls a handler. A `False` result does not send the utterance to the next fallback skill. To let another skill take the utterance, return `False` from `can_answer()`

!!! warning "Alpha channel only"
    A skill has one fallback handler. When a skill decorates more than one, the handler with the lowest priority value is registered, and the others are refused with an error log. `can_answer` is abstract, and a skill without it does not load.

    A stable `ovos-workshop` accepts more than one handler and calls them in priority order until one returns `True`. It loads a skill without `can_answer`, but that skill never accepts an utterance.

```python
from ovos_workshop.skills.fallback import FallbackSkill
from ovos_workshop.decorators import fallback_handler

class MyFallback(FallbackSkill):
    def can_answer(self, message) -> bool:
        return True   # always willing to try

    @fallback_handler(priority=50)
    def handle_fallback(self, message):
        self.speak("I don't know, but I tried.")
        return True   # consumed

```

This lets you customize fallback behavior for your skill ecosystem.

---

## Configuration

```json
{
  "skills": {
    "fallbacks": {
      "fallback_priorities": {
        "my-skill-id": 10
      },
      "fallback_mode": "accept_all",
      "fallback_whitelist": [],
      "fallback_blacklist": []
    }
  }
}

```

The fallback plugin reads its configuration from `intents.ovos-fallback-pipeline-plugin`. When that block is absent or empty, it reads `skills.fallbacks`, as in the example above. The two blocks are not merged. When `intents.ovos-fallback-pipeline-plugin` holds any key, the plugin ignores `skills.fallbacks`, so put all the keys in one block.

`FallbackSkill` also reads `skills.fallbacks.fallback_priorities`, and it registers with the overridden priority. So that key also has an effect from `skills.fallbacks`. An entry for the same skill in the plugin block replaces it. The [Configuration Reference](config-reference.md) lists the shipped defaults.

| Config Key | Description |
|---|---|
| `fallback_priorities` | Override developer-defined priorities per skill ID |
| `fallback_mode` | `"accept_all"`, `"whitelist"`, or `"blacklist"` |
| `fallback_whitelist` | Skills allowed to act as fallbacks (when mode is `whitelist`) |
| `fallback_blacklist` | Skills blocked from fallback (when mode is `blacklist`) |

!!! warning "Alpha channel only"
    Two more keys set how long a stage waits for `ovos.skills.fallback.pong` replies. A stable `ovos-core` always waits at most 0.5 seconds.

    | Config Key | Description |
    |---|---|
    | `poll_timeout` | Maximum time in seconds that each stage waits. Default `0.5` |
    | `stage_poll_timeouts` | Object with the keys `high`, `medium` and `low`. A value replaces `poll_timeout` for that stage |

    The wait ends early when all the candidate skills of the stage have replied. A skill that replies after the limit is skipped. Raise the limit for a stage whose skills need more time in `can_answer()`, for example skills that call a language model. The plugin ignores a value that is not a positive number and logs a warning. Keep the limit below the `match_timeout` of the orchestrator, 10 seconds by default.

### FallbackMode

[Permissions](permissions.md#fallbackmode) describes the `FallbackMode` enum.

| Mode | Description |
|---|---|
| `accept_all` | Default — any registered skill can act as fallback |
| `whitelist` | Only skills in `fallback_whitelist` can act as fallback |
| `blacklist` | All skills can act as fallback except those in `fallback_blacklist` |

---

## Bus Events Handled

| Event | Handler |
|---|---|
| `ovos.skills.fallback.register` | `handle_register_fallback` |
| `ovos.skills.fallback.deregister` | `handle_deregister_fallback` |
| `ovos.skills.fallback.ping` | Skill-side: `_handle_fallback_ack` replies with `ovos.skills.fallback.pong` |
| `ovos.skills.fallback.pong` | Service-side: `handle_ack` collects a skill's `can_handle` reply |
| `ovos.skills.fallback.{skill_id}.request` | Skill-side: `_handle_fallback_request` runs the fallback handler of the winning skill |
| `ovos.skills.fallback.{skill_id}.start` | Skill-side: `_handle_fallback_request` emits it before the handler runs |
| `ovos.skills.fallback.{skill_id}.response` | Skill-side: `_handle_fallback_request` emits it after the handler, with `result` and `fallback_handler` |

!!! warning "Alpha channel only"
    The service subscribes to `.start` and `.response` for each registered skill, and it reports the start and the end of the handler. When the handler raises an exception, `.response` also carries `error`. The service then plays the error sound and reports a handler error.

### Which skill a registration acts on

Both `ovos.skills.fallback.register` and `ovos.skills.fallback.deregister` act on
the `skill_id` in the message payload. That field names the **target**: the skill
whose fallback handler is added to or removed from the registry.

A message also carries `context.skill_id`, which names the **source** that
emitted it. The two are the same whenever a skill registers itself, which is the
ordinary case.
They are not required to match. The service indexes under the payload value, does
not substitute the context value for it, and rejects nothing on the strength of a
difference or of a missing context `skill_id` — a source that is not a skill at
all, such as a provisioning tool, registers on a skill's behalf.

Removing another skill's fallback handler is a form of remote uninstall, so a
deployment may block cross-skill messages as hardening. The shape of that policy
is left to the deployment.

!!! warning "Alpha channel only"
    The session in `context.session.session_id` sets the scope of a registration. A registration or deregistration from the `default` session applies to the default scope, which all sessions see. A registration from another session applies only to that session, which sees the default registrations with its own entries on top.

    A stable `ovos-core` keeps one registry for all sessions.

---

## Notes

* The pipeline itself **does not define or enforce a default fallback response**.


* The separate [`ovos-skill-fallback-unknown`](https://github.com/OpenVoiceOS/ovos-skill-fallback-unknown) skill implements the default "I don't understand" reply.


* This design lets developers create custom fallback strategies or add fallback chatbot skills without changing the core pipeline.


* Fallback skills should implement some dialog if they consume the utterance.

---

## Security

As with converse, a badly designed or malicious skill can hijack the fallback skill loop. This is less serious than with converse, but the pipeline still provides protections:

* You can configure what skills are allowed to use the fallback mechanism via `fallback_mode`.


* `fallback_priorities` lets users adjust priorities when the default values don't fit the installed skill collection.

---

*Source code: [OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core) (pipeline plugin), [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop) (`FallbackSkill`), [OpenVoiceOS/ovos-skill-fallback-unknown](https://github.com/OpenVoiceOS/ovos-skill-fallback-unknown) (default reply).*

---
**Read next:** [Adapt Pipeline](adapt-pipeline.md)
**Related:** [Fallback Skill](fallbacks.md) · [OCP Pipeline](ocp-pipeline.md) · [Converse Pipeline](converse-pipeline.md)
