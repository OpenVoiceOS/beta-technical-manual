# Skill Classes Reference

<!-- agent-hint
covers: the specialized skill base classes of ovos-workshop, the skill launcher and the skill decorators
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/converse.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/active.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/fallback.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/auto_translatable.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/game_skill.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/app.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skill_launcher.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/fallback_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-common-query-pipeline-plugin:ovos_commonqa/opm.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-classes.md
-->

!!! abstract "In a nutshell"
    The per-class reference for the specialized skill base classes in
    `ovos-workshop` beyond the universal `OVOSSkill`: converse-aware skills, fallback
    skills, game skills, auto-translating skills, and standalone applications,
    plus the skill launcher and the decorator quick reference. For `OVOSSkill` itself
    and guidance on which class to pick, see [Skill Classes](skill-classes.md).

Some classes have no section on this page. `IntentEngineSkill`
(`ovos_workshop.skills.intent_provider`) is deprecated: write a [pipeline plugin](pipeline-plugin-authoring.md) instead. For `IdleDisplaySkill`
(`ovos_workshop.skills.idle_display_skill`), see [Homescreen](homescreen.md).
To observe each utterance, use an [utterance transformer plugin](utterance-transformers.md), not `PassiveSkill`.

!!! warning "Alpha channel only"
    Prerelease `ovos-workshop` marks `PassiveSkill` as deprecated. Stable `ovos-workshop` 8 gives no deprecation warning.

`ovos-workshop` provides all base classes needed to write skills for OpenVoiceOS. Every skill ultimately inherits from `OVOSSkill`.

**Package:** `ovos-workshop` | **Entry point group:** `opm.skill`

---

## ConversationalSkill

**Module:** `ovos_workshop.skills.converse.ConversationalSkill`

Extends `OVOSSkill` with explicit [converse](converse-pipeline.md) support: `activate()`, `deactivate()`, and `@conversational_intent` decorated handlers. `ovos-core` adds the skill to the converse candidates when it sends an intent to the skill. The skill stays there for `converse.timeout` seconds after the last activation (default `300`, section `skills`).

!!! warning "Alpha channel only"
    The broadcast `ovos.converse.ping`, the `@conversational_intent` decorator and the `@converse_handler` decorator need prerelease `ovos-workshop`. On stable `ovos-workshop` 8, a skill that uses `@conversational_intent` fails to load. Stable `ovos-workshop` 8 answers only `{skill_id}.converse.ping`, and `@converse_handler` has no effect there. Stable `ovos-core` 2 keeps the candidates in `session.active_skills`.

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

`can_converse` is abstract on `ConversationalSkill`. The framework calls it in the
converse poll, which decides if an active skill takes the utterance. A skill that does
not implement it never takes the utterance, so `converse()` is never called.
ovos-core stops the pipeline when `can_converse` returns `True`. It does not read the return
value of `converse()`, so `return False` inside `converse()` does not pass the utterance on.

Additional bus events registered:

- `{skill_id}.converse.ping`: the per-skill converse poll (plus the broadcast `ovos.converse.ping`, answered only when the skill is named in the session's `converse_handlers`)


- `{skill_id}.converse.request`: converse request from pipeline


- `{skill_id}.activate` / `{skill_id}.deactivate`

---

## ActiveSkill

**Module:** `ovos_workshop.skills.active.ActiveSkill`

Extends `ConversationalSkill`. It calls `self.activate()` once, when the skill binds to the bus. This does not keep the skill active. `ovos-core` removes it from the converse candidates when `converse.timeout` (default `300` seconds, section `skills`) passes with no new activation. The activation at load applies to the `default` session only.

To keep the skill active longer, raise its timeout. See [Active Skill List](converse.md#active-skill-list) for the config section that `ovos-core` reads.

```json
{"skills": {"converse": {"skill_timeouts": {"my-skill-id": 86400}}}}
```

```python
from ovos_workshop.skills.active import ActiveSkill

class AlwaysListeningSkill(ActiveSkill):
    def can_converse(self, message):
        return True

    def converse(self, message):
        utterance = message.data["utterances"][0]
        # this skill was chosen: handle the utterance fully
        return True

```

---

## FallbackSkill

**Module:** `ovos_workshop.skills.fallback.FallbackSkill`

Handles utterances that matched no intent. Must implement `can_answer()` and provide one `@fallback_handler`. A skill has one fallback handler: when more than one method is decorated, the one with the lowest priority value is registered and the others are refused with an error log.

!!! warning "Alpha channel only"
    The one-handler limit is in prerelease `ovos-workshop`. Stable `ovos-workshop` 8 runs every decorated handler of the skill in priority order, until one returns `True`.

```python
from ovos_bus_client.message import Message
from ovos_workshop.skills.fallback import FallbackSkill
from ovos_workshop.decorators import fallback_handler

class MyFallback(FallbackSkill):
    def can_answer(self, message: Message) -> bool:
        # utterances are read from the message internally
        return True   # always willing to try

    @fallback_handler(priority=50)
    def handle_fallback(self, message):
        self.speak("I don't know, but I tried.")
        return True   # the skill handled the utterance

```

`can_answer()` makes the decision. `ovos-core` sends the utterance to the willing skill with
the lowest priority value, then stops the pipeline. If the handler returns `False`, no other
fallback skill runs. Return `False` from `can_answer()` for an utterance that the skill
cannot answer.

Priority determines which internal pipeline stage checks the fallback first (lower runs
earlier). These are the dispatch stage boundaries, verified in `FallbackService`
(`ovos_core/intent_services/fallback_service.py`). This is a separate fact from *which* priority
you should actually pick for a handler, covered in [Fallback Skill](fallbacks.md#order-of-precedence):

| Range (exclusive start, inclusive stop) | Pipeline stage |
|---|---|
| 0–5 | `fallback_high` |
| 5–90 | `fallback_medium` |
| 90–101 | `fallback_low` |

A priority of exactly `5` lands in `fallback_high`, and exactly `90` lands in `fallback_medium`,
since the stage boundary itself is included in the lower stage.
A priority below `0`, or above `101`, is outside every stage, so the handler never runs.

!!! warning "Alpha channel only"
    In prerelease `ovos-core`, priority `0` is also outside every stage, so a handler at `0` never runs. Stable `ovos-core` 2 registers a handler priority of `0` as `101`, in the `fallback_low` stage.

Priority can be overridden in config:

```json
{"skills": {"fallbacks": {"fallback_priorities": {"my-skill-id": 10}}}}

```

---

## CommonQuery: `@common_query` on `OVOSSkill`

Do not use a `CommonQuerySkill` base class. Decorate a method on a
regular `OVOSSkill` with `@common_query()` to join the `question:query` /
`ovos-common-query-pipeline-plugin` pipeline. The handler answers a natural language question and returns
a confidence score. The pipeline ignores an answer with a confidence below `0.5`.
Without a re-ranker plugin, the answer with the highest confidence wins. When a re-ranker
plugin is installed (`ovos-flashrank-reranker-plugin` by default), the re-ranker picks
the answer. See [Common Query Framework](common-query.md).

!!! warning "Alpha channel only"
    Prerelease `ovos-workshop` has no `CommonQuerySkill` class. Stable `ovos-workshop` 8 has `ovos_workshop.skills.common_query_skill.CommonQuerySkill`, which is deprecated.

```python
from ovos_workshop.skills.ovos import OVOSSkill
from ovos_workshop.decorators import common_query

class MyQuerySkill(OVOSSkill):
    @common_query()
    def handle_query(self, phrase, lang):
        if "capital of france" in phrase.lower():
            return "Paris", 0.9   # (answer, confidence)
        return None, 0

```

!!! note "Under the hood"
    On startup `OVOSSkill` scans for a method tagged by `@common_query`
    (in `ovos_workshop/skills/ovos.py`) and wires up the CommonQuery ping/answer bus handlers
    automatically. Only one such handler per skill is supported.

---

## OVOSCommonPlaybackSkill

**Module:** `ovos_workshop.skills.common_play.OVOSCommonPlaybackSkill`

`OVOSCommonPlaybackSkill` is the base class of [OVOSGameSkill](#ovosgameskill). It connects a skill to OCP (OpenVoiceOS [Common Play](ocp-pipeline.md)).

Do not write a new skill on this class for music, radio or podcasts. Write a [MediaProvider plugin](ocp-pipeline.md#mediaprovider-plugins) (entry point group `opm.media.provider`). For existing OCP skills, see [OCP Skills](ocp-skills.md).

!!! warning "Alpha channel only"
    `opm.media.provider` needs prerelease [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager). Stable `ovos-plugin-manager` 2 does not define this entry point group.

---

## OVOSGameSkill

**Module:** `ovos_workshop.skills.game_skill.OVOSGameSkill`
**Source:** `ovos_workshop/skills/game_skill.py`

Extends `OVOSCommonPlaybackSkill`. Structured base for OCP-integrated voice games. Subclasses must implement all six abstract methods: `on_play_game`, `on_pause_game`, `on_resume_game`, `on_stop_game`, `on_save_game`, `on_load_game`.

`skill_voc_filename` is mandatory. It names a `.voc` file (`locale/<lang>/trivia_game.voc` in the example) that lists the names of the game. OCP matches the play request against these names.

```python
from ovos_workshop.skills.game_skill import OVOSGameSkill

class TriviaGameSkill(OVOSGameSkill):
    def __init__(self, *args, **kwargs):
        super().__init__(skill_voc_filename="trivia_game", *args, **kwargs)

    def on_play_game(self):
        self.speak("Starting trivia!")

    def on_pause_game(self):
        self._paused.set()
        return True   # True makes the skill emit the PAUSED player state

    def on_resume_game(self):
        self._paused.clear()
        return True   # True makes the skill emit the PLAYING player state

    def on_stop_game(self):
        self.speak("Game over.")

    def can_stop(self, message):
        # OVOSGameSkill implements stop(), so the skill must implement can_stop()
        return self.is_playing

    def on_save_game(self):
        self.speak("Save is not supported.")

    def on_load_game(self):
        self.speak("Load is not supported.")

```

---

## ConversationalGameSkill

**Module:** `ovos_workshop.skills.game_skill.ConversationalGameSkill`
**Source:** `ovos_workshop/skills/game_skill.py`

Extends `OVOSGameSkill`. It also extends `ConversationalSkill` and adds a **converse loop**: while the game plays and is not paused, `can_converse` claims each utterance that none of the skill's own intents match, and `converse()` sends it to `on_game_command()`. The own-intent probe skips the stages in `PROBE_EXCLUDED_STAGES` (converse, common query and fallback) and waits at most `PROBE_TIMEOUT` seconds. Also adds auto-save support, default pause/resume dialogs, and `on_abandon_game()`.

Auto-save is off by default. To use it, set `auto_save` to `true` in the skill settings, and implement `on_save_game`.

Implement `can_stop()`: the class implements `stop()` but not `can_stop()`. Call `self.activate()` in `on_play_game()`, or `ovos-core` does not poll the game in converse ([ovos-workshop#837](https://github.com/OpenVoiceOS/ovos-workshop/issues/837)). In a session other than `default`, the call does not take effect. There, the game gets free-form input only after one of its own intents runs ([ovos-workshop#845](https://github.com/OpenVoiceOS/ovos-workshop/issues/845)).

!!! warning "Alpha channel only"
    This converse loop needs prerelease `ovos-workshop`. In stable `ovos-workshop` 8, `ConversationalGameSkill` does not extend `ConversationalSkill` and has no `can_converse`. It also has no `activate()`: on a stable install, remove the `self.activate()` line from the example. The own-intent probe also needs prerelease `ovos-core` (`2.2.0a1` or later): stable `ovos-core` 2 does not read `exclude_pipeline`, so the probe does not skip the excluded stages.

Remaining abstract methods (you must implement these): `on_play_game`, `on_stop_game`,
`on_game_command`. `on_save_game` and `on_load_game` get a default implementation that just
speaks a "can't save/load" dialog. Override them if your game supports saving. `on_pause_game`,
`on_resume_game`, and `on_abandon_game` also get working default implementations (pause/resume
dialogs gated by the `pause_dialog` setting, and a no-op abandon hook) that you can leave alone or
override.

```python
from ovos_workshop.skills.game_skill import ConversationalGameSkill

class AdventureSkill(ConversationalGameSkill):
    def __init__(self, *args, **kwargs):
        super().__init__(skill_voc_filename="adventure_game", *args, **kwargs)

    def on_play_game(self):
        self.activate()  # "play" goes to OCP, so the game adds itself to converse
        self.speak("You enter a dark room. What do you do?")

    def on_stop_game(self):
        self.speak("Adventure ends.")

    def can_stop(self, message):
        return self.is_playing

    def on_game_command(self, utterance: str, lang: str):
        if "north" in utterance:
            self.speak("You walk north.")
        else:
            self.speak("I don't understand that command.")

```

---

## UniversalSkill

**Module:** `ovos_workshop.skills.auto_translatable.UniversalSkill`
**Source:** `ovos_workshop/skills/auto_translatable.py`

Extends `OVOSSkill`. It translates incoming utterances to `self.internal_language` before the intent handler runs. It requires a translator plugin. See [Universal Skills](universal-skills.md).

!!! bug "Known faults"
    `self.speak()` does not translate the reply to the user's language.
    `UniversalSkill.speak()` gives the translator the source and target languages in reverse
    order. `speak_dialog()` calls `speak()`, so it has the same fault. To reply in the user's
    language, translate the text and call `OVOSSkill.speak`, as the examples here do.

!!! warning "Alpha channel only"
    The `@intent_handler` form in this example needs prerelease `ovos-workshop`. Stable
    `ovos-workshop` 8 raises `TypeError` when the skill loads
    ([ovos-workshop#745](https://github.com/OpenVoiceOS/ovos-workshop/issues/745)).
    `register_intent()` with an `.intent` file name raises the same error there. On a stable
    install, remove the `@intent_handler` line, call
    `self.register_intent_file("ask_weather.intent", self.handle_weather)` in `initialize()`,
    and pass `translate_tags=False` to `super().__init__()`.

```python
from ovos_workshop.skills.auto_translatable import UniversalSkill
from ovos_workshop.skills.ovos import OVOSSkill
from ovos_workshop.decorators import intent_handler

class MySkill(UniversalSkill):
    def __init__(self, *args, **kwargs):
        # All handlers receive utterances in English regardless of user's language.
        super().__init__(internal_language="en-US", *args, **kwargs)

    @intent_handler("ask_weather.intent")
    def handle_weather(self, message):
        # Utterance is already in en-US here.
        text = "The weather is sunny."
        if self.lang != self.internal_language:
            text = self.translate_utterance(text, target_lang=self.lang,
                                            sauce_lang=self.internal_language)
        OVOSSkill.speak(self, text)

```

---

## UniversalFallback

**Module:** `ovos_workshop.skills.auto_translatable.UniversalFallback`
**Source:** `ovos_workshop/skills/auto_translatable.py`

Combines `UniversalSkill` and `FallbackSkill`. [Fallback](fallback-pipeline.md) handlers receive utterances in `self.internal_language`. `self.speak()` has the fault described under [UniversalSkill](#universalskill).

!!! warning "Alpha channel only"
    Stable `ovos-workshop` 8 raises `KeyError` when it translates a fallback message that has
    no `__tags__` key. On a stable install, pass `translate_tags=False` to
    `super().__init__()`.

```python
from ovos_workshop.skills.auto_translatable import UniversalFallback
from ovos_workshop.skills.ovos import OVOSSkill
from ovos_workshop.decorators import fallback_handler

class MyUniversalFallback(UniversalFallback):
    def __init__(self, *args, **kwargs):
        super().__init__(internal_language="en-US", *args, **kwargs)

    def can_answer(self, message):
        return True

    @fallback_handler(priority=75)
    def handle_unknown(self, *args) -> bool:
        message = args[-1]
        utterance = message.data["utterances"][0]
        text = f"I heard: {utterance}"
        if self.lang != self.internal_language:
            text = self.translate_utterance(text, target_lang=self.lang,
                                            sauce_lang=self.internal_language)
        OVOSSkill.speak(self, text)
        return True

```

`UniversalFallback` calls the handler with one extra argument (the skill object) before the
message. Declare the handler with `*args` and read the last one. `can_answer()` receives the
utterance in the user's language, not in `self.internal_language`.

---

## OVOSAbstractApplication

**Module:** `ovos_workshop.app.OVOSAbstractApplication`
**Source:** `ovos_workshop/app.py`

Like `OVOSSkill` but designed to run **without** an intent service. Suitable for standalone GUI apps, services attached to [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) (see [HiveMind agents](hivemind-agents.md)), or any program that needs [TTS](tts-plugins.md)/messagebus/settings but does not register intents with `ovos-core`. Creates its own bus connection if none is provided. Settings stored under `apps/<id>/` instead of `skills/<id>/`.

```python
from ovos_workshop.app import OVOSAbstractApplication

class MyApp(OVOSAbstractApplication):
    def __init__(self, **kwargs):
        super().__init__(skill_id="my-app.author", **kwargs)

    def initialize(self):
        self.speak("App is ready.")

app = MyApp()  # Creates its own bus connection automatically.

```

---

## Skill Launcher

**Module:** `ovos_workshop.skill_launcher.PluginSkillLoader`

`PluginSkillLoader` is used by `SkillManager` to load plugin-based skills:

```python
from ovos_workshop.skill_launcher import PluginSkillLoader

loader = PluginSkillLoader(bus, skill_id)
loader.load(MySkillClass)   # instantiates and calls _startup

```

Skills can also be run as standalone processes:

```bash
ovos-skill-launcher my-skill.author                      # by skill_id
ovos-skill-launcher my-skill.author /path/to/skill_dir   # from a directory

```

The first form runs an installed skill plugin. A folder with the name of the `skill_id` in a
skills directory takes priority over the plugin. The launcher needs a running messagebus and
`ovos-core`: it loads the skill only when `ovos-core` reports that it is ready.

!!! warning "Alpha channel only"
    With no argument, prerelease `ovos-workshop` reads the `SKILL_ID` environment variable.
    Stable `ovos-workshop` 8 needs the argument.

This is the recommended approach for running skills in Docker containers.

---

## Decorators Quick Reference

All decorators are importable from `ovos_workshop.decorators`:

| Decorator | Description |
|---|---|
| `@intent_handler("file.intent")` | Register [Padatious](padatious-pipeline.md) or [Adapt](adapt-pipeline.md) intent handler |
| `@conversational_intent("file.intent")` | Register a converse-only [padacioso](padacioso.md) handler (`ConversationalSkill` subclasses only). Needs prerelease `ovos-workshop`: see [ConversationalSkill](#conversationalskill) |
| `@fallback_handler(priority=50)` | Register fallback handler with priority |
| `@common_query()` | Register CommonQuery handler (return answer, confidence) |
| `@converse_handler` | Use the method as the skill's `converse` handler. The class must extend `ConversationalSkill` and define `can_converse`. Needs prerelease `ovos-workshop`: see [ConversationalSkill](#conversationalskill) |
| `@adds_context("Context")` | Add context entity after method runs |
| `@removes_context("Context")` | Remove context entity after method runs |
| `@skill_api_method` | Expose method over the bus for inter-skill calls |
| `@killable_intent()` | Intent that can be interrupted mid-execution |
| `@homescreen_app(icon, name)` | Register as homescreen app launcher |
| `@ocp_search()` | Search for playable content (game skills) |
| `@ocp_featured_media()` | Provide featured media for OCP GUI (game skills) |
| `@layer_intent(intent, layer_name)` | Intent belonging to a named [intent layer](layers.md) |
| `@enables_layer("layer")` | Activate a named intent layer after method |
| `@disables_layer("layer")` | Deactivate a named intent layer after method |

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop), [OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core), [OpenVoiceOS/ovos-common-query-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin).*

---
**Read next:** [Skill Classes](skill-classes.md) · [Decorators](decorators.md)
**Related:** [OVOSSkill](ovos-skill.md) · [Fallback Skill](fallbacks.md) · [Common Query Framework](common-query.md) · [OCP Skills](ocp-skills.md)
