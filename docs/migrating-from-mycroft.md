# Migrating from Mycroft

<!-- agent-hint
covers: porting a mycroft-core skill to ovos-workshop
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/converse.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/fallback.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skill_launcher.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-utils:ovos_utils/gui.py, OpenVoiceOS/ovos-config:ovos_config/meta.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, TigreGotico/numtag:numtag/tagger.py, TigreGotico/chronologia:chronologia/extract/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/migrating-from-mycroft.md
see: updating-skills.md
-->

!!! abstract "In a nutshell"
    OVOS grew out of the original Mycroft AI project. A lot of the vocabulary is unchanged on
    purpose: "skills", "intents", "dialog files", even the wake word "Hey Mycroft". This lets
    skills and habits carry over. The underlying Python API was cleaned up along the way. Class
    names moved, one central cloud account went away entirely, and a deprecated decorator
    is gone. The diff below is for anyone arriving with
    `mycroft-core` knowledge (a skill, a config file, a habit) who wants to know exactly what
    changed and why. New to the words here? See the [Glossary](glossary.md).

The diff is for skill authors and integrators. If you just used a Mycroft device and
want to know what daily use looks like on OVOS, read
[Coming from Mycroft](coming-from-mycroft.md) instead.

## The short version

OVOS is a **backendless**, community-maintained continuation of the ideas behind Mycroft AI.
There is no cloud account, no pairing step, and no `home.mycroft.ai`. The functions of the
Mycroft backend are removed or run through swappable plugins. The skill-writing model (intent
files, dialog files, `locale/` folders) is the same model you already know. Some import paths and
class and decorator names are different. A skill that uses converse, fallback or stop also needs
more methods.

## Before / after: writing a skill

=== "mycroft-core (historical)"

    ```python
    from mycroft import MycroftSkill, intent_file_handler

    class HelloSkill(MycroftSkill):
        def __init__(self):
            MycroftSkill.__init__(self)

        @intent_file_handler("hello.intent")
        def handle_hello(self, message):
            self.speak_dialog("hello")

    def create_skill():
        return HelloSkill()
    ```

=== "OVOS (current)"

    ```python
    from ovos_workshop.skills import OVOSSkill
    from ovos_workshop.decorators import intent_handler

    class HelloSkill(OVOSSkill):

        @intent_handler("hello.intent")
        def handle_hello(self, message):
            self.speak_dialog("hello")
    ```

What changed, line by line:

- `from mycroft import MycroftSkill` → `from ovos_workshop.skills import OVOSSkill`. The
  `mycroft` package and its `MycroftSkill` class do not exist in the OVOS stack.
  `OVOSSkill` (in [ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop)) is the base
  class every skill subclasses.
- No `create_skill()` function is required. A skill is loaded from a Python package that
  declares itself through an `opm.skill` entry point (see
  [Your First Skill](first-skill.md)). OVOS creates the class with the `bus` and `skill_id`
  keyword arguments. If you keep an `__init__`, it must accept these arguments and pass them on.
  An `__init__(self)` with no other arguments stops the skill from loading.

    ```python
    from ovos_workshop.skills import OVOSSkill

    class HelloSkill(OVOSSkill):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
    ```

- `@intent_file_handler(...)` → `@intent_handler(...)`. mycroft-core marks
  `@intent_file_handler` as deprecated, and its `@intent_handler` also accepts an `.intent`
  filename. `ovos-workshop` does not have `@intent_file_handler`. Use `@intent_handler` with an
  `.intent` filename or an `IntentBuilder`. See
  [Decorators](decorators.md#coming-from-mycroft-core).
- `self.speak_dialog(...)` is unchanged. Dialog files and the multilingual `locale/` layout keep
  the same format (see [Statements](statements.md)).

## Concept map

| mycroft-core concept | OVOS | Notes |
|---|---|---|
| `MycroftSkill` | [`OVOSSkill`](ovos-skill.md) | Base class every skill subclasses. |
| `@intent_file_handler` | [`@intent_handler`](decorators.md) | Handles both Padatious `.intent` files and Adapt `IntentBuilder`s. |
| `self.translate()` / `translate_list()` / `translate_namedvalues()` / `translate_template()` | `self.resources.render_dialog()` / `load_list_file()` / `load_named_value_file()` / `load_template_file()` | The old `translate*` helpers were **removed**. See [Statements → Using translatable resources](statements.md#using-translatable-resources). |
| `home.mycroft.ai` (pairing, cloud STT/TTS, remote settings) | *Nothing, removed* | OVOS is [**backendless**](deprecated-repos.md#backend-services-removed-architecture-5). There is no account and no pairing. Settings are local files. STT and TTS run through plugins. A plugin can use the device, your own server or a public server. |
| Mycroft Skills Manager (`msm`, `ovos_skill_manager`) | pip / `opm.skill` entry points | Skills are ordinary Python packages installed with `pip`. Discovery goes through [OPM](plugin-manager.md) ([ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager)), not a separate skill manager. |
| `settingsmeta.json` / `settingsmeta.yaml` | Not read by OVOS | No OVOS component reads the file, and there is no backend to sync to. A community tool can use it to show a settings form. See [Settings Meta](skill-settings-meta.md) and [Skill Settings](skill-settings.md). |
| Display and GUI checks | `can_display()` / `is_gui_installed()` / `is_gui_connected(bus)` in [`ovos_utils.gui`](https://github.com/OpenVoiceOS/ovos-utils) | See [Skill GUI](skill-gui.md). For the Mark 1 faceplate, use `self.enclosure` (see [Mark 1](mark1.md)). |
| Mycroft backend skills (`skill-ovos-setup`, `ovos-stt-plugin-selene`, …) | Removed or replaced | See the [Deprecated & Archived Repositories](deprecated-repos.md) list for the full mapping. |
| `~/.config/mycroft/` config/settings folder | Same path, kept for compatibility | `mycroft` is the **default** base folder name for config and settings, on purpose. See [Skill Settings](skill-settings.md#storage-location). Set the `OVOS_CONFIG_BASE_FOLDER` environment variable to use a different folder name, such as `OpenVoiceOS`. |
| "Hey Mycroft" wake word | Unchanged | Still the default wake word. Nothing to migrate here. |

## What you don't have to change

- **Intent files, dialog files, and the `locale/` folder layout** keep the same format. The language
  lookup is different. mycroft-core looks in the folder with the exact language name, and for some
  files, such as `.intent` files, it then tries `en-us`. OVOS uses the folder of the nearest
  matching language.

    !!! warning "Alpha channel only"
        Prerelease `ovos-workshop` skips a malformed line of an `.intent` or `.voc` file and logs a
        warning. Examples are an `.intent` line that is only a slot, and a line with two slots and no
        word between them. See [Resource Files](resource-files.md).

- **`self.speak()` / `self.speak_dialog()` / `self.get_response()`** and the general shape of an
  intent handler are unchanged.
- **The wake word and general voice interaction model** ("Hey Mycroft, do the thing") are
  unchanged.

## What you must change

- Replace `from mycroft import MycroftSkill` with `from ovos_workshop.skills import OVOSSkill`
  (or a subclass, such as `FallbackSkill`. See [Skill Classes](skill-classes.md)).
- Do not use a `CommonQuerySkill` base class. A plain `OVOSSkill` joins CommonQuery by
  decorating a method with
  [`@common_query()`](skill-classes-reference.md#commonquery-common_query-on-ovosskill).

    !!! warning "Alpha channel only"
        Prerelease `ovos-workshop` does not have the `CommonQuerySkill` class. Stable
        `ovos-workshop` 8 has it as a deprecated class.

- Do not port a mycroft-core `CommonPlaySkill` to an OCP skill. Write a
  [MediaProvider plugin](ocp-pipeline.md#mediaprovider-plugins) instead. OCP skills are only for
  skills that are the media themselves, such as voice games.

    !!! warning "Alpha channel only"
        MediaProvider plugins need prerelease packages. See [OCP Skills](ocp-skills.md) for the
        versions and the install command.

- Replace `@intent_file_handler` with `@intent_handler`.
- Change the other imports:

    | mycroft-core import | Replacement |
    |---|---|
    | `from mycroft.messagebus.message import Message` | `from ovos_bus_client.message import Message` |
    | `from mycroft.util.log import LOG` | `from ovos_utils.log import LOG` |
    | `from adapt.intent import IntentBuilder` | `from ovos_workshop.intents import IntentBuilder` |
    | `from mycroft import adds_context, removes_context` | `from ovos_workshop.decorators import adds_context, removes_context` |
    | `extract_number` from `mycroft.util.parse` | `tag_numbers` from [numtag](https://github.com/TigreGotico/numtag) |
    | `extract_datetime`, `extract_duration` from `mycroft.util.parse` | `extract_timespan`, `extract_duration` from `chronologia.extract` in [chronologia](https://github.com/TigreGotico/chronologia) |

    !!! warning "Alpha channel only"
        `numtag` has only prereleases. Install it with `pip install -U --pre numtag`.

    These functions are not drop-in replacements. `tag_numbers` returns a list of number mentions.
    `extract_timespan` returns a `(span, remainder)` result, where the span is a date span, not a
    `datetime`. `extract_duration` returns a `(duration, remainder)` result. Both return `None` when
    they find nothing.

- If your skill has a `converse()` method, subclass `ConversationalSkill`
  (`from ovos_workshop.skills.converse import ConversationalSkill`). OVOS does not call
  `converse()` on a plain `OVOSSkill`. Also define `can_converse(message)`, which returns `True`
  when the skill takes the utterance. Replace `self.make_active()` with `self.activate()`. See
  [Converse](converse.md).
- A fallback skill subclasses `FallbackSkill`
  (`from ovos_workshop.skills.fallback import FallbackSkill`) and must define
  `can_answer(message)`, which returns `True` when the skill can answer the utterance. Decorate
  the handler with `@fallback_handler(priority=...)`. See [Fallbacks](fallbacks.md).

    !!! warning "Alpha channel only"
        Prerelease `ovos-workshop` does not load a fallback skill that has no `can_answer()`.
        Stable `ovos-workshop` 8 loads it, but the skill does not answer the fallback poll.

- If your skill defines `stop()`, also define `can_stop(message)`. Return `True` while the skill
  has something to stop. Without this method, the skill raises `NotImplementedError` when OVOS
  asks if it can stop. See [Skill Classes](skill-classes.md).
- Drop any code that depends on `home.mycroft.ai` (pairing checks, remote settings sync, cloud
  STT/TTS calls). There is nothing to pair with. STT and TTS plugins do the speech work, and
  settings are local files (see [STT Plugins](stt-plugins.md), [TTS Plugins](tts-plugins.md),
  [Skill Settings](skill-settings.md)).
- Replace `self.translate*()` calls with the corresponding `self.resources.*` loader (see the
  concept map above).
- If your skill shipped a `setup.py`/`msm` metadata file for the old Skills Manager, replace it
  with a `pyproject.toml` and an `opm.skill` entry point (see [Your First Skill](first-skill.md)
  and [skill.json](skill-json.md)).

## Where to go from here

- [Deprecated & Archived Repositories](deprecated-repos.md): full list of retired
  mycroft-core-era repositories and their current replacements.
- [Your First Skill](first-skill.md): a from-scratch walkthrough of the skill API.
- [Decorators](decorators.md): every decorator available, including the note on
  `@intent_file_handler`.
- [Updating Skills From Older OVOS](updating-skills.md) and
  [Updating From Older OVOS](updating-from-older-ovos.md): changes between OVOS versions.
- [Glossary](glossary.md): unfamiliar terms, including [`home.mycroft.ai`](glossary.md).

---
**Read next:** [Skill Structure](skill-structure.md) · [Writing Version-Compatible Skills and Plugins](version-compat-guide.md)
**Related:** [Skill Design Best Practices](skill-best-practices.md) · [Voice User Interface Design Guidelines](skill-design-guidelines.md) · [Intent Design](intents.md) · [Coming from Mycroft](coming-from-mycroft.md)
