# Converse Pipeline

<!-- agent-hint
covers: The converse pipeline stage in ovos-core: the converse poll, the get_response window, converse configuration and bus events.
source: OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/converse.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/session.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/session.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: converse.md
-->

!!! success "Maturity — Mature ⬤⬤⬤⬤⬤"
    Long-lived and actively maintained. Depend on it freely. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    Normally each thing you say to the assistant is handled on its own. The Converse pipeline lets a skill stay "in the conversation" for a few turns, so it can ask a follow-up and understand your reply in context, much like a person who remembers what you were just talking about. For example, after a skill asks "which room?", it can keep listening so your answer "the kitchen" lands in the right place. See the [Glossary](glossary.md) for terms, or [Fallbacks](fallbacks.md) for what happens when nothing is actively listening.

This is a flow stage: part of every standard [pipeline](pipelines-overview.md) rather than a matcher you choose between.

The sections below are for people who deploy or customize OVOS.

!!! warning "Alpha channel only"
    This page describes the prerelease `ovos-core`. The stable release does not have `session.converse_handlers`, `session.response_mode`, the broadcast `ovos.converse.ping` or `ovos.converse.active.list`. It keeps the candidates in `session.active_skills` and pings each skill on `{skill_id}.converse.ping`. It keeps the `get_response` state in `session.utterance_states`.

??? info "📐 Formal specification"
    The converse plugin is specified by **[OVOS-CONVERSE-1 — Active Handlers & Interactive Response](https://github.com/OpenVoiceOS/architecture/blob/dev/converse.md)**, built on **[OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**. It is the imperative complement to **[OVOS-CONTEXT-1 — Intent Context](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-context.md)** (the declarative gating primitive, see [Follow up questions](context.md)). See the [spec index](architecture-specs.md).

The **Converse Pipeline** in **OpenVoiceOS (OVOS)** manages active conversational contexts between the assistant and skills. It lets skills keep handling user input across multiple turns, enabling more natural, stateful conversations.

!!! note "Spec model vs. current code names"
    OVOS-CONVERSE-1 frames converse as an **ordinary pipeline plugin**. It is not a special case in the orchestrator. During `match` it inspects two session fields and returns a `Match` on a **reserved `intent_name`** (PIPELINE-1 §7.3), which the orchestrator then dispatches like any other intent: `<skill_id>:converse` for a converse claim, `<skill_id>:response` for delivery of a solicited reply.

    Converse depends on session state ("is a skill still active?", "is someone awaiting a reply?"), so it must be placed **before** the intent matchers in `session.pipeline`. First-match-wins then lets converse intercept before a generic matcher sees the utterance. The default pipeline puts only `ovos-stop-pipeline-plugin-high` before it. The code uses its own names: a converse claim is a `Match` with `match_type` `converse:skill` and the skill in the `skill_id` field. This table maps each spec name to the code that implements it:

    | OVOS-CONVERSE-1 | `ovos-core` code |
    |---|---|
    | `session.converse_handlers` — the recency-ordered eligibility list the plugin polls | `session.converse_handlers`, read by `get_active_skills` and pruned by `_prune_converse_handlers` |
    | `session.response_mode` `{skill_id, expires_at}` — the single-shot response window for `get_response` | `session.response_mode`, set by `session.enable_response_mode` and cleared by `session.disable_response_mode` |
    | poll round-trip `ovos.converse.ping` / `ovos.converse.pong` (non-dispatch, static dotted form) | a broadcast `ovos.converse.ping` (OVOS-CONVERSE-1 §4.2) is emitted alongside a legacy per-skill `{skill_id}.converse.ping`, and pongs are heard on both `ovos.converse.pong` and `skill.converse.pong`; dispatch via `converse:skill` → `{skill_id}.converse.request` |
    | reserved-name dispatch `<skill_id>:converse` / `<skill_id>:response` | match type `converse:skill` (the `converse:skill` handler sends `{skill_id}.converse.request`) / match type `{skill_id}.converse.get_response` (dispatched straight to the skill) |

    The two lists are separate: `converse_handlers` (converse eligibility) is drained independently of `active_handlers` (the stop cascade's recency record, PIPELINE-1 §7.1).

---

## Purpose

The **Converse pipeline** enables **multi-turn conversations** by prioritizing which skills are given the opportunity to handle an utterance through their `converse()` method before normal intent parsing occurs.

Key purposes include:

* **Preserve conversational context** across multiple turns.


* **Prioritize the skills used last** for more natural interactions.


* **Enable stateful behavior**, such as follow-up questions or corrections.


* **Prevent unnecessary intent parsing** when a skill is already engaged.


* **Support skill-defined session control** via manual activation/deactivation.

---

## Implementation

**Module:** `ovos_core.intent_services.converse_service.ConverseService`
**Pipeline plugin ID:** `ovos-converse-pipeline-plugin`
**Legacy alias:** `converse`

`ConverseService` ships inside `ovos-core`. It is registered via the `opm.pipeline` entry point in its `pyproject.toml`:

```ini
[project.entry-points."opm.pipeline"]
ovos-converse-pipeline-plugin = "ovos_core.intent_services.converse_service:ConverseService"
```

---

## Active [Skill](skill-design-guidelines.md) List

A skill is considered active if it has been called in the last 5 minutes (configurable via `timeout`).

The converse stage takes skills in the order of their last activity. For example, if a user speaks the following commands:

> Hey Mycroft, set a timer for 10 minutes
>
> Hey Mycroft, what's the weather

In this example, both skills are conversational skills. For the utterance "what's the weather", the converse stage first asks the Timer Skill's `can_converse()`. The Timer Skill declines, so intent parsing continues and calls the Weather Skill.

The Weather Skill then goes to the head of the list. For the next utterance, the converse stage polls both skills and takes the first claimant in this order:

1. `WeatherSkill.can_converse()`


2. `TimerSkill.can_converse()`


3. If both decline, normal intent parsing

`converse()` runs only on the skill that the stage takes.

### When does a skill become active?

1. **Before** an intent is called, the skill is **activated**.


2. When the orchestrator dispatches a fallback match, it activates the skill **before** the fallback handler runs. The skill stays active also if the handler returns `False`.


3. When the orchestrator dispatches a converse or `get_response` match, it moves the skill to the head of `session.converse_handlers` before the handler runs. The return value of `converse()` has no effect. These dispatches do not change `session.active_handlers` when the session pipeline names the stage `ovos-converse-pipeline-plugin`. With the legacy alias `converse`, they also move the skill to the head of `session.active_handlers`.


4. A [`ConversationalSkill`](skill-classes-reference.md#conversationalskill) can ask to be activated or deactivated with `self.activate()` / `self.deactivate()`. A plain `OVOSSkill` does not have these methods. The `converse` configuration can refuse the request.

Converse candidates are tracked in `session.converse_handlers`. Each intent dispatch adds the skill to this list (`sess.add_converse_handler`). `ConverseService` sends `intent.service.skills.activated` and `intent.service.skills.deactivated` on the bus. A deactivation removes the skill from both `converse_handlers` and `active_handlers`.

---

## Pipeline Stages

| Pipeline ID | Description | Recommended Use |
|---|---|---|
| `ovos-converse-pipeline-plugin` | Continuous dialog for skills | Should always be present; do not remove unless you know what you are doing |

---

## How It Works

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant C as ConverseService
    participant S1 as Most recently used skill
    participant S2 as Next active skill

    O->>C: converse stage hit
    C-->>S1: ovos.converse.ping (broadcast)
    C-->>S2: ovos.converse.ping (broadcast)
    C->>S1: <skill_id>.converse.ping (legacy, per skill)
    C->>S2: <skill_id>.converse.ping (legacy, per skill)
    S1-->>C: ovos.converse.pong (skill_id, result)
    S2-->>C: ovos.converse.pong (skill_id, result)
    C-->>O: Match converse:skill (first claimant)
    O->>C: dispatch converse:skill
    C->>S1: {skill_id}.converse.request
    S1-->>C: skill.converse.response
```

*Diagram: ConverseService polls the converse candidates, collects the pongs and returns a match for the first claimant. The orchestrator dispatches the match, and ConverseService sends the converse request to that skill.*

1. The pipeline reaches the converse stage


2. `ConverseService.match()` reads the converse candidates, most recently used first. `converse_priorities` does not change this order


3. It first polls the active skills: it emits one broadcast `ovos.converse.ping` (OVOS-CONVERSE-1 §4.2) plus a legacy per-skill `{skill_id}.converse.ping`, and waits up to `0.5s` for acknowledgements to learn which skills are willing to converse. `ovos.converse.pong` carries `skill_id` and `result`. The legacy `skill.converse.pong` carries `skill_id` and `can_handle`. Each poll round is correlated by `context.utterance_id` (a per-utterance uuid the orchestrator stamps per OVOS-PIPELINE-1 §9.1.1, propagated by `Message.reply`/`forward`): a pong carrying a different `utterance_id` belongs to an earlier round and is discarded, so a slow skill's stale answer can never decide the wrong round


4. The stage takes the first claimant, in the order of `session.converse_handlers`, that `converse_mode` allows and that `session.blacklisted_skills` does not name. It returns a `Match` with `match_type` `converse:skill`. The utterance is consumed at this point


5. The orchestrator dispatches the match, and the `converse:skill` handler sends `{skill_id}.converse.request` to the skill


6. The skill runs `converse()` and answers with `skill.converse.response`. `ovos-core` does not read the return value of `converse()`, and it does not try a second skill


7. If no allowed skill claims the utterance, the next pipeline stage gets it

`ConverseService` is a plain `PipelinePlugin` with a single `match()` method. It is **not** a `ConfidenceMatcherPipeline`, so there are no `converse_high/medium/low` stages. The one stage ID is `ovos-converse-pipeline-plugin`. `ovos-core` also accepts the legacy alias `converse`.

---

## Skill Integration

Skills integrate with the converse pipeline by:

* Subclassing `ConversationalSkill` and implementing a `converse()` method that handles the utterance.


* Deciding in `can_converse` whether to handle the utterance. ovos-core stops the pipeline when `can_converse` returns `True`, and it does not read the return value of `converse()`.


* Managing internal state to determine when to exit conversation mode.

```python
from ovos_workshop.skills.converse import ConversationalSkill

class MySkill(ConversationalSkill):
    def can_converse(self, message):
        # the decision is here: True means this skill handles the utterance fully
        return "help" in message.data["utterances"][0]

    def converse(self, message):
        self.speak("Here to help!")
        return True

```

The stage polls a skill only while the skill is in `session.converse_handlers`. A skill enters that list when the orchestrator dispatches a match to it, for example one of its intents or its fallback handler. It also enters the list when `ovos-core` grants its `self.activate()` request. Give this skill an intent, or call `self.activate()`, or `can_converse` never runs.

This enables modular, stateful conversations without hardcoding turn-taking logic into the core assistant.

The [`@converse_handler`](decorators.md#converse_handler) and [`@conversational_intent`](decorators.md#conversational_intent) decorators are other ways to handle converse input. For complete examples, see the [multi-turn conversation recipe](recipe-multi-turn-conversation.md) and the [conversational game recipe](recipe-conversational-game.md).

---

## Configuration

Customize the pipeline via `mycroft.conf` under `skills.converse`.

If `mycroft.conf` has a non-empty `intents.ovos-converse-pipeline-plugin` section, the service reads that section in place of `skills.converse`. It does not merge the two. A key that the section omits takes its code default, so an omitted `cross_activation` is off. `response_timeout` always comes from `skills.converse`.

```json
{
  "skills": {
    "converse": {
      "timeout": 300,
      "skill_timeouts": {},
      "converse_mode": "accept_all",
      "converse_whitelist": [],
      "converse_blacklist": [],
      "converse_activation": "accept_all",
      "max_activations": -1,
      "skill_activations": {},
      "cross_activation": true,
      "converse_priorities": {}
    }
  }
}

```

**Key Options**

| Config Key | Description |
|---|---|
| `timeout` | Default seconds before an idle skill is removed from converse mode (default 300) |
| `skill_timeouts` | Per-skill override of `timeout` |
| `converse_mode` | Global mode for allowing/disallowing skills from converse participation |
| `converse_blacklist` | Skills not allowed to enter converse mode |
| `converse_whitelist` | Skills explicitly allowed to converse |
| `converse_activation` | Controls when a skill can self-activate |
| `max_activations` | Limit of activation requests for a skill. `-1` (default) is no limit, and `0` refuses all requests. A limit of `N` above zero allows `N+1` requests before a refusal. A deactivation resets the counter, and the expiry of `timeout` does not |
| `skill_activations` | Per-skill override of `max_activations` |
| `cross_activation` | If `true`, any skill can activate **or deactivate** any other skill (the same key gates both) |
| `converse_priorities` | Per-skill priority overrides used when `converse_activation` is `priority` |

---

## Converse Modes

| Mode | Description |
|---|---|
| `accept_all` | All skills are allowed to use converse mode (default) |
| `whitelist` | Only skills explicitly listed in `converse_whitelist` can use converse mode |
| `blacklist` | All skills can use converse mode except those in `converse_blacklist` |

## Converse Activation Modes

| Mode | Description |
|---|---|
| `accept_all` | The activation mode refuses no skill (default). `max_activations` still applies |
| `priority` | A skill can activate itself only if no active skill has a higher priority. A larger number in `converse_priorities` is a higher priority (default `50`) |
| `whitelist` | Only skills in `converse_whitelist` can activate themselves |
| `blacklist` | Only skills NOT in `converse_blacklist` can activate themselves |

> Note: `converse_activation` does not apply to regular skill activation, only to skill-initiated activation requests (for example, `self.activate()`).

---

## Bus Events Handled

| Event | Handler |
|---|---|
| `intent.service.skills.activate` | `handle_activate_skill_request` |
| `intent.service.skills.deactivate` | `handle_deactivate_skill_request` |
| `intent.service.active_skills.get` | `handle_get_active_skills`: replies on `intent.service.active_skills.reply` with `skills` |
| `skill.converse.get_response.enable` | `handle_get_response_enable` |
| `skill.converse.get_response.disable` | `handle_get_response_disable` |
| `converse:skill` | `handle_converse` |
| `ovos.converse.active.list` | `handle_converse_active_list`: prunes the active list of the request's session and replies on `ovos.converse.active.list.response` with `converse_handlers`, a list of `{skill_id, activated_at}` (OVOS-CONVERSE-1 §6.1) |

A converse dispatch ends when the skill sends `skill.converse.response`. After 300 seconds with no response, `ovos-core` reports `mycroft.skill.handler.error`. `ovos.skills.converse.force_timeout` with `skill_id` stops a running `converse()`. The [bus events reference](bus-events.md) lists the topics of other services.

### `get_response` Support

During `skill.get_response`, the skill temporarily holds the converse channel. This is tracked per session in `Session.response_mode`, a single `{skill_id, expires_at}` object naming the one holder, or `None` when nobody is waiting on a direct answer. The holder is the `skill_id` of `response_mode` only while `expires_at` is a number later than the current time. An expired window, or an `expires_at` that is not a number, gives no holder. The match, the converse poll and the prune use this one rule. `Session.response_holder()` in ovos-spec-tools gives the holder by this rule. The window ends `skills.converse.response_timeout` seconds after `enable_response_mode` opens it (default `300`). A top-level `converse.response_timeout` key has no effect. In each listening window, `get_response()` also waits `skills.get_response_timeout` seconds (default `20`) for an answer. The start and end of a listener recording restart this wait.

While a holder is set, and the holder is also in `session.converse_handlers`, `match()` routes the next utterance straight to that skill (match type `{skill_id}.converse.get_response`). This path does not use the ping and pong.

`get_response()` does not add the skill to the list. A dispatch to the skill adds it, and so does a granted `self.activate()` request. A skill can call `get_response()` from a scheduled event or another bus handler. If it has no recent dispatch, it must call `self.activate()` first (a `ConversationalSkill` method).

`Session.utterance_states` is a deprecated view of the same window, shaped as `{skill_id: state}` for code written before `response_mode` existed. It stores nothing of its own: reading it projects the skill that `response_mode` names as `UtteranceState.RESPONSE`, also after `expires_at` passed, and reports every other skill as `INTENT` by omission (use `response_holder()` to test for an open window), and writing to it, including mutating the dict it returns, forwards to `set_response_mode` and `clear_response_mode`. The two cannot disagree. In each process, only the first access of each kind (read, assignment, item write, item delete, `pop` or `clear`) logs a deprecation warning, which names the major version that removes the view. Later accesses of that kind log nothing, so the log does not show every caller. Write new code against `response_mode` and the `enable_response_mode` / `disable_response_mode` / `clear_response_mode` methods.

- `skill.converse.get_response.enable` → `session.enable_response_mode(skill_id)` (lock converse to this skill)


- `skill.converse.get_response.disable` → `session.disable_response_mode(skill_id)` (release lock)

---

## Security & Performance

A malicious or badly designed skill using the converse method can potentially hijack the whole conversation loop and render the skills service unusable.

Protections include:

* Timeouts for inactivity (`timeout`) drop idle skills from the active list.


* `max_activations` limits per skill.


* Blacklist/whitelist enforcement to restrict which skills can enter converse mode.


* `cross_activation` can be disabled to prevent skill-to-skill manipulation.

---

## Notes

* The plugin **does not enforce a fallback behavior** if no skill accepts the input.


* If no skill handles the utterance via converse, the pipeline falls back to normal intent matching or fallback skills.


* This mechanism is ideal for multi-turn conversations like dialogs, games, or assistant flows that require memory of previous input.


* In `priority` activation mode, every skill defaults to priority 50; per-skill overrides are set via `converse_priorities` in config. A skill may only self-activate if no higher-priority skill is already active.

---

*Source code: [OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core) (pipeline stage), [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop) (`ConversationalSkill`), [OpenVoiceOS/ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client) (`Session`), [OpenVoiceOS/ovos-spec-tools](https://github.com/OpenVoiceOS/ovos-spec-tools) (session fields).*

---
**Read next:** [Stop Pipeline](stop-pipeline.md)
**Related:** [Converse](converse.md) · [Sessions (multi-user state)](session.md) · [Skill Classes](skill-classes.md) · [Fallback Pipeline](fallback-pipeline.md)
