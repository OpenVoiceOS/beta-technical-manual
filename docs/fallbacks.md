# Fallback Skill

<!-- agent-hint
covers: FallbackSkill, register_fallback, the fallback_handler decorator, can_answer, fallback priorities and pipeline stages
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/fallback.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/fallback_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/architecture:fallback.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: fallback-pipeline.md
-->

!!! abstract "In a nutshell"
    A fallback skill is a catch-all. It gets a turn when the matchers that run before it in the pipeline do not understand what you said. Use it for things like "sorry, I didn't catch that", a web search, or a large language model that should answer only when nothing more specific did. Each fallback has a priority number, so you can decide which one ranks first. Broad "I don't understand" handlers go last. To see how this fits into the bigger picture, read the [Fallback Pipeline](fallback-pipeline.md), or the [Glossary](glossary.md) for terms.

??? info "📐 Formal specification"
    Fallback handling is specified by **[OVOS-FALLBACK-1 — Fallback Pipeline Plugin](https://github.com/OpenVoiceOS/architecture/blob/dev/fallback.md)** (a formal [architecture spec](architecture-specs.md)). The spec registers a fallback skill with `ovos.fallback.register` (`skill_id` and integer `priority`, §3.1) and polls the pool with `ovos.fallback.ping` → `ovos.fallback.pong` (§6.1). The fallback **pipeline plugin** builds a pool ordered by **ascending** priority (**lower number runs earlier**) and dispatches to the willing skill that ranks highest in pool order. The `ovos-workshop` `FallbackSkill` and the `ovos-core` `FallbackService` use the `ovos.skills.fallback.*` topics: `register_fallback()` emits `ovos.skills.fallback.register`, the skill answers `ovos.skills.fallback.ping` with its `can_answer()` verdict on `ovos.skills.fallback.pong`, and the dispatch goes to `ovos.skills.fallback.<skill_id>.request`. A catch-all skill is typically registered at a high number (e.g. `100`), so an utterance that no other skill takes still gets a response. This is the opposite of what "priority" usually implies elsewhere: a *lower* number here means the handler is tried *sooner*, not that it is more important.

A **Fallback** skill handles an utterance that earlier pipeline stages did not match. Use it for a catch-all ("I didn't understand"), an LLM, a web search, or a handler that runs only when no more specific skill does.

## Order of precedence

Fallback skills each have a **priority**. A lower number ranks higher. The pipeline asks each fallback skill if it can answer (`can_answer()`). It sends the **[Utterance](life-of-an-utterance.md)** to one skill only: the willing skill with the lowest priority number in the stage.

The user can override the priority of a skill in `mycroft.conf` with `skills.fallbacks.fallback_priorities` (`skill_id`: number). The user can also block skills with `skills.fallbacks.fallback_mode`. See [Fallback Pipeline: Configuration](fallback-pipeline.md#configuration). If `intents.ovos-fallback-pipeline-plugin` is set, the pipeline reads its keys from that block instead of `skills.fallbacks`.

!!! note "Two different facts: internal stages vs. your pick"
    The pipeline internally splits the 0-101 priority space into three dispatch stages,
    checked in this order: `fallback_high` (priority above 0, up to and including 5),
    `fallback_medium` (above 5, up to and including 90), and `fallback_low` (above 90, up to and
    including 101). A priority of exactly `5` lands in `fallback_high`; exactly `90` lands in
    `fallback_medium`. These are implemented directly
    in `ovos-core`'s `FallbackService` (no separate pipeline plugin package involved).
    That is an implementation detail, not a recommendation. The **recommended pick ranges**
    below are a separate, coarser convention. They help you choose *where in the medium/low stages*
    your own handler's priority should sit. The OVOS-FALLBACK-1 §8.2 example configures
    other stage ranges, `[0, 49]`, `[50, 74]` and `[75, 100]`; the `ovos-core` ranges above are fixed.

Pick your priority number by how broad your handler is. Remember, a smaller number runs **earlier**, a larger number runs **later**:

- Very specific handlers should use a **small number** (e.g. `1–49`; do not use `0`) so they rank above broad ones.
- Handlers that fit a middle ground should use `50–74`.
- Broad, catch-all handlers (an LLM, "I don't understand") should use a **large number** (`75–100`) so specific skills run and win first.

A priority from `1` to `5` is in the `fallback_high` stage. In the default pipeline, this stage runs before the medium-confidence Adapt matcher. Thus such a fallback can take an utterance that a regular skill would match. Use `6` or more unless you want this.

!!! warning "Alpha channel only"
    In prerelease `ovos-config`, the default pipeline also has a medium-confidence Padatious stage. The `fallback_high` stage runs before it.

!!! warning "Alpha channel only"
    In prerelease `ovos-core`, priority `0` is outside every fallback stage, so a handler at `0` never runs. Stable `ovos-core` registers priority `0` as `101`, in the `fallback_low` stage.

---

## Fallback Handlers

Import the `FallbackSkill` base class, derive from it, and register a handler with the fallback system.

`can_answer()` decides if the skill takes the **Utterance**. The handler speaks and returns `True`. If the handler returns `False`, no other fallback skill is tried. Thus `can_answer()` must return `True` only when the handler can answer.

```python
from ovos_workshop.skills.fallback import FallbackSkill


class MeaningFallback(FallbackSkill):
    """
    A Fallback skill to answer the question about the
    meaning of life, the universe and everything.
    """

    def initialize(self):
        # register the handler with priority 10
        self.register_fallback(self.handle_fallback, 10)

    def can_answer(self, message):
        # required abstract method, see the can_answer section below
        utterance = message.data.get("utterances", [""])[0]
        return ("what" in utterance and "meaning" in utterance and
                any(w in utterance for w in ("life", "universe", "everything")))

    def handle_fallback(self, message):
        utterance = message.data.get("utterances", [""])[0]
        if ("what" in utterance and "meaning" in utterance and
                ("life" in utterance or "universe" in utterance
                 or "everything" in utterance)):
            self.speak("42")
            return True
        return False
```

!!! warning "Alpha channel only"
    In prerelease `ovos-workshop`, a `FallbackSkill` has one fallback handler. `register_fallback()` refuses a second handler, logs an error and keeps the first. When a skill decorates more than one method with `@fallback_handler`, the method with the lowest priority value is registered. Stable `ovos-workshop` runs every registered handler of the skill in priority order, until one returns `True`.

---

## Decorators

Alternatively, use the `@fallback_handler` decorator — no manual `register_fallback` call needed.

```python
from ovos_workshop.skills.fallback import FallbackSkill
from ovos_workshop.decorators import fallback_handler


class MeaningFallback(FallbackSkill):

    def can_answer(self, message):
        utterance = message.data.get("utterances", [""])[0]
        return ("what" in utterance and "meaning" in utterance and
                any(w in utterance for w in ("life", "universe", "everything")))

    @fallback_handler(priority=10)
    def handle_fallback(self, message):
        utterance = message.data.get("utterances", [""])[0]
        if ("what" in utterance and "meaning" in utterance and
                ("life" in utterance or "universe" in utterance
                 or "everything" in utterance)):
            self.speak("42")
            return True
        return False
```

`fallback_handler` can also be imported from `ovos_workshop.decorators.fallback_handler`.

---

## `can_answer`

Fallback skills can report *whether* they would answer a question, without executing the action or speaking. This lets other OVOS components probe how an utterance will be handled with no side effects. It also lets the pipeline skip work when it isn't needed.

This method is **abstract**. The skills service pings every fallback skill (`ovos.skills.fallback.ping` → `can_answer()`) to decide whether it is even worth invoking.

!!! warning "Alpha channel only"
    In prerelease `ovos-workshop`, `FallbackSkill` uses `abc.ABCMeta`. A subclass that does not implement `can_answer` fails to instantiate, so the skill does not load and raises a `TypeError`. Stable `ovos-workshop` loads such a skill. Each ping then raises `NotImplementedError`, and the skill never takes an utterance.

`can_answer()` must be fast. The pipeline waits 0.5 seconds by default for the answers, and it skips a skill that answers later. Do not call a slow service in `can_answer()`. Every loaded fallback skill answers each ping, so `can_answer()` can run one time for each of the three stages.

!!! warning "Alpha channel only"
    In prerelease `ovos-core`, a deployer can change the time limit with `skills.fallbacks.poll_timeout` (seconds), or with `skills.fallbacks.stage_poll_timeouts.high`, `.medium` or `.low`. Stable `ovos-core` has a fixed limit of 0.5 seconds.

Always implement `can_answer` in a real `FallbackSkill`:

```python
from ovos_bus_client.session import SessionManager
from ovos_workshop.skills.fallback import FallbackSkill


class MeaningFallback(FallbackSkill):

    def can_answer(self, message) -> bool:
        """
        Return True if this skill could answer the utterance as a fallback.

        - Utterance transcriptions: message.data["utterances"]
        - Session (e.g. for language): SessionManager.get(message)
        """
        utterance = message.data.get("utterances", [""])[0]
        return ("what" in utterance and "meaning" in utterance and
                any(w in utterance for w in ("life", "universe", "everything")))
```

> The `can_answer` signature takes the full `Message` (transcriptions are in `message.data["utterances"]`), not a bare list of strings.

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop) (`FallbackSkill`), [OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core) (`FallbackService`).*

---
**Read next:** [Common Query Framework](common-query.md)
**Related:** [Test Your Skill](testing-your-skill.md) · [Converse](converse.md) · [Fallback Pipeline](fallback-pipeline.md) · [Skill Classes](skill-classes.md) · [FallbackSkill reference](skill-classes-reference.md#fallbackskill) · [Decorators](decorators.md) · [Recipe: LLM fallback](recipe-llm-fallback.md)
