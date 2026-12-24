# Migrating Through the ovos-workshop 7.0.0 Release Train

<!-- agent-hint
covers: the ovos-workshop 4.0.0 to 7.0.0 skill API breaks
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/converse.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/fallback.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/migration-workshop-7.md
see: updating-skills.md
-->

!!! abstract "In a nutshell"
    Skill maintainers are affected. Four
    [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) major versions
    came out within eight hours (4.0.0 → 7.0.0). Each one breaks a different part
    of the `OVOSSkill` family. Apply all four `OVOSSkill` changes at once. Replace
    `CommonQuerySkill`, which a later release removes, with the `@common_query`
    decorator on a plain `OVOSSkill`.

### The ovos-workshop 2025-06 release train (4.0.0 → 7.0.0)

`ovos-workshop` went through four major-version breaks on the `OVOSSkill`
family within eight hours, each one landing on top of the last. A skill
author jumping the gap meets a moving target: `can_answer` is marked
abstract, converse moves out to its own base class, `can_stop` is required
for every skill in one release only, and the method name on that new base
class is wrong until `7.0.0`. If you upgrade from a release before `4.0.0`
in one hop, treat all four changes as one step, not as separate steps.

Each of the four major versions is a separate breaking change to the
`OVOSSkill` family. If you are jumping from a release before `4.0.0` to
`7.0.0` or later, expect all four of these to apply at once.

**v4.0.0: `FallbackSkill.can_answer` is marked abstract.** At `4.0.0` nothing
enforces the mark. The base method returns `True` when the skill has a fallback
handler. From `5.0.0` the base method raises `NotImplementedError`. A skill
without `can_answer` then loads, but it does not answer the fallback ping and
never gets a turn. No error is spoken. See [Fallback Skills](fallbacks.md).

!!! warning "Alpha channel only"
    From `9.3.9a1`, `FallbackSkill` uses `abc.ABCMeta`. A skill without
    `can_answer` fails to load with a `TypeError`. A stable install loads the
    skill.

```python
from ovos_workshop.decorators import fallback_handler
from ovos_workshop.skills.fallback import FallbackSkill


# old (before 4.0.0): can_answer is optional
class MySkill(FallbackSkill):
    @fallback_handler(priority=50)
    def handle_fallback(self, message):
        ...


# new: implement can_answer; it receives the Message
class MySkill(FallbackSkill):
    def can_answer(self, message) -> bool:
        utterances = message.data.get("utterances", [])
        return bool(utterances)  # or real logic

    @fallback_handler(priority=50)
    def handle_fallback(self, message):
        ...
```

`5.0.0` also changes the signature, from `can_answer(self, utterances, lang)`
to `can_answer(self, message)`. Read `message.data["utterances"]`, and use
`SessionManager.get(message)` for the language. Releases `5.0.0` to `7.0.1`
declare the new signature but still call the method with `(utterances, lang)`.
Use `7.0.2` or later.

`FallbackSkill.make_intent_failure_handler(cls, bus)` (the old mycroft-style
bus-driven fallback dispatcher) is removed at `4.0.0` (ovos-workshop `c066bc3`).

**v5.0.0: converse moves out of `OVOSSkill` into its own base class.**

```python
# old: converse lived directly on OVOSSkill
class MySkill(OVOSSkill):
    def converse(self, message=None):
        ...

# new: subclass ConversationalSkill (it already extends OVOSSkill)
from ovos_workshop.skills.converse import ConversationalSkill

class MySkill(ConversationalSkill):
    def can_converse(self, message) -> bool:
        return True
    def converse(self, message=None):
        ...
```

An `OVOSSkill` subclass that overrides `converse()` but does not subclass
`ConversationalSkill` loads, but the pipeline never calls the method
(ovos-workshop `f725f5e`). See [Converse](converse.md).

The same release moves these members from `OVOSSkill` to `ConversationalSkill`:
`activate()`, `deactivate()`, `handle_activate()`, `handle_deactivate()` and
`register_converse_intent()`. A plain `OVOSSkill` that calls `self.activate()`
raises `AttributeError`. Only a `ConversationalSkill` reads the
`@conversational_intent` decorator. In the stable `8.0.0`, a
`ConversationalSkill` that uses this decorator fails to load with an
`AttributeError`: match the utterance in `converse()` in its place. The module
`ovos_workshop.decorators.converse` is removed: import the decorators from
`ovos_workshop.decorators`.

The `@converse_handler` decorator has no effect from `5.0.0` to `8.0.0`.
Override `converse()` in its place.

!!! warning "Alpha channel only"
    From `9.10.7a1`, a `ConversationalSkill` uses the method that
    `@converse_handler` marks as its `converse()`. The prereleases between
    `8.0.0` and `9.10.7a1` ignore `@converse_handler`.

    From `9.8.14a1`, a `ConversationalSkill` that uses `@conversational_intent`
    loads, and all its converse intents work.

**v6.0.0 / v6.0.1: `can_stop` conditional abstract method.**
`6.0.0` removes the `stop_is_implemented` property and adds
`can_stop(self, message)`, marked `@abc.abstractmethod` for every skill
(`10f9781`). `6.0.1` loosens this: only a skill that overrides `stop` or
`stop_session` must override `can_stop` (`813f7b5`). If you implement `stop()`
or `stop_session()`, also implement `can_stop()`. Without it, the base method
raises `NotImplementedError` on a stop ping.

**v7.0.0: `can_answer` on `ConversationalSkill` renamed to `can_converse`.**
The `5.0.0` base class has the wrong method name, and `7.0.0` corrects it less
than six hours later. Rename `can_answer` → `can_converse` in any
`ConversationalSkill` subclass (ovos-workshop `1fdd532`). At `7.0.0` the
converse ping still calls `can_answer`, so a skill with only `can_converse`
does not answer it. Use `7.0.1` or later.

Lifecycle:

| Change | Active | Deprecated but functional | Dropped |
|---|---|---|---|
| `FallbackSkill.can_answer` concrete default | before `4.0.0` (2025-06-07) | `4.0.0` (marked abstract, default kept) | `5.0.0` |
| `converse()` on `OVOSSkill` directly | before `5.0.0` (2025-06-07) | none | `5.0.0` |
| `OVOSSkill.stop_is_implemented` property | before `6.0.0` | none | `6.0.0` |
| `can_stop` required on every `OVOSSkill` | `6.0.0` | none | `6.0.1` |
| `ConversationalSkill.can_answer` | `5.0.0` to `6.0.1` (less than six hours) | none | `7.0.0` |

### CommonQuerySkill removal

!!! warning "Alpha channel only"
    Only prereleases remove `CommonQuerySkill`. The stable `ovos-workshop`
    `8.0.0` has the class and its deprecation warning. Move to `@common_query`
    on either channel.

`CommonQuerySkill` carries a deprecation warning from `3.3.0` until one commit
removes it. There is no successor *class*, but `ovos-workshop` still ships the
replacement: the `@common_query` decorator on a plain `OVOSSkill`. The matching
hardcoded common-query wiring inside
[`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) is removed earlier, when
the whole intent-service module turns into a config-driven OPM (OVOS Plugin
Manager) pipeline factory. So when the skill class is deleted, common-query
matching already lives in
[`ovos-common-query-pipeline-plugin`](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin).

The deprecation warning names `4.0.0` as the removal target. The class is
deleted entirely in `6382d0a` (2026-04-08), months after the `8.0.0` release.
The deleted file has 259 lines, including the `CQSMatchLevel` enum, the
abstract method `CQS_match_query_phrase` and the optional method `CQS_action`.
The same commit removes `UniversalCommonQuerySkill` from
`ovos_workshop.skills.auto_translatable`. The first tag with the removal is
`8.0.4a3`, and the first PyPI release with it is `8.0.4a4`. A plain `OVOSSkill`
joins common query by decorating a method with `@common_query()` (the removed
class's own deprecation warning says exactly this). The common-query pipeline
plugin dispatches the matching and ranking. On `ovos-core` itself, the
equivalent hardcoded common-query wiring is removed from
`ovos_core.intent_services` in `62024dbf98` (2025-06-10, first stable release
`2.1.0`).

Lifecycle:

| Change | Active | Deprecated but functional | Dropped |
|---|---|---|---|
| `ovos_workshop.skills.common_query_skill.CommonQuerySkill` | before `3.3.0` | `3.3.0` until removal | `6382d0a` (2026-04-08, post-`8.0.0`, `8.0.4a3`) |
| `ovos-core` hardcoded common-query wiring | before `62024dbf98` | none | `62024dbf98` (2025-06-10, first stable release `2.1.0`) |

---
**Read next:** [Updating From Older OVOS](updating-from-older-ovos.md)
**Related:** [For Skill Maintainers](updating-skills.md) · [Version-Compatible Skills & Plugins](version-compat-guide.md) · [Common Query Framework](common-query.md) · [Common Query Pipeline](cq-pipeline.md)
