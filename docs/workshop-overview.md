# ovos-workshop Documentation

<!-- agent-hint
covers: an overview of ovos-workshop, its skill classes, its key concepts and links to the skill pages
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/auto_translatable.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/intent_provider.py, OpenVoiceOS/ovos-workshop:ovos_workshop/app.py, OpenVoiceOS/ovos-workshop:ovos_workshop/resource_files.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skill_launcher.py, OpenVoiceOS/ovos-workshop:ovos_workshop/filesystem.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/skills.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/__init__.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/session.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ovos-skill.md
-->

!!! success "Maturity: Mature ⬤⬤⬤⬤⬤"
    This package is long-lived, tested in production, and actively maintained. You can depend on it freely. It is rated by [repository health](maturity.md), not by version number.

!!! abstract "In a nutshell"
    A "skill" is an add-on that teaches OVOS to do one thing. It can tell the weather, set a timer, or play music. `ovos-workshop` is the starter kit that gives skill makers the building blocks, so they do not have to start from scratch. The sections below are for people who want to build their own skills. If you just use OVOS, you can skip it. See [Skill Design Best Practices](skill-best-practices.md) and the [Glossary](glossary.md).

`ovos-workshop` provides all base classes, decorators, and helpers needed to write skills and applications for OpenVoiceOS.

**Package:** `ovos-workshop`
**Source:** `ovos_workshop/`
**Entry point group:** `opm.skill`

---

## Quick-Start: Minimal [Skill](skill-design-guidelines.md) in 20 Lines

```python
from ovos_workshop.skills.ovos import OVOSSkill
from ovos_workshop.decorators import intent_handler


class HelloWorldSkill(OVOSSkill):
    """A minimal OVOS skill."""

    @intent_handler("hello.intent")
    def handle_hello(self, message):
        """Respond to a greeting."""
        self.speak_dialog("hello.response")
```

`pyproject.toml` entry point:

```toml
[project.entry-points."opm.skill"]
hello-world-skill = "hello_world_skill:HelloWorldSkill"

```

Put the class in `hello_world_skill/__init__.py`. The skill also needs two resource files:

- `hello_world_skill/locale/en-us/hello.intent`: sentences that start the intent, one on each line, for example `hello`.
- `hello_world_skill/locale/en-us/hello.response.dialog`: replies, one on each line, for example `Hello there`.

Add the files to the package data. Without this setting, a normal install does not include them:

```toml
[tool.setuptools.package-data]
hello_world_skill = ["locale/*/*"]
```

[Your First Skill](first-skill.md) gives the full procedure, with the complete `pyproject.toml` and the intent engine.

---

## Full Class Hierarchy

```text
OVOSSkill                             ovos_workshop/skills/ovos.py
├── ConversationalSkill               ovos_workshop/skills/converse.py
│   └── ActiveSkill                   ovos_workshop/skills/active.py
│       └── PassiveSkill (deprecated) ovos_workshop/skills/passive.py
├── FallbackSkill                     ovos_workshop/skills/fallback.py
│   └── IntentEngineSkill             ovos_workshop/skills/intent_provider.py
│       (deprecated)
├── IdleDisplaySkill                  ovos_workshop/skills/idle_display_skill.py
├── OVOSCommonPlaybackSkill           ovos_workshop/skills/common_play.py
│   └── OVOSGameSkill                 ovos_workshop/skills/game_skill.py
│       └── ConversationalGameSkill   ovos_workshop/skills/game_skill.py
│           (also derives from ConversationalSkill)
├── UniversalSkill                    ovos_workshop/skills/auto_translatable.py
│   └── UniversalFallback             ovos_workshop/skills/auto_translatable.py
│       (also derives from FallbackSkill)
└── OVOSAbstractApplication           ovos_workshop/app.py
    (not loaded as a skill: its host creates it, for example
     ovos-persona's PersonaService pipeline plugin and the
     OCPMediaPlayer of ovos-ocp-audio-plugin)

# CommonQuery skills are plain OVOSSkills using the @common_query decorator

```

The two `OVOSAbstractApplication` examples are in [ovos-persona](https://github.com/OpenVoiceOS/ovos-persona) and [ovos-ocp-audio-plugin](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin).

!!! warning "Alpha channel only"
    `ConversationalGameSkill` derives from `ConversationalSkill` only in prerelease `ovos-workshop`. In stable `ovos-workshop` 8, it derives only from `OVOSGameSkill`. Only a prerelease marks `PassiveSkill` as deprecated. Stable `ovos-workshop` 8 also has the classes `CommonQuerySkill` (deprecated) and `UniversalCommonQuerySkill`, which `ovos-workshop` 8.0.4a3 and later do not have. Do not use them: use the `@common_query` decorator. To install a prerelease, run `pip install -U --pre ovos-workshop`.

!!! warning "Media: write a MediaProvider plugin, not an OCP skill"
    [MediaProvider plugins](ocp-pipeline.md#mediaprovider-plugins) replace OCP media skills (`OVOSCommonPlaybackSkill` with `@ocp_search`). Do not write a new OCP skill for media. A game uses `OVOSGameSkill`, which derives from `OVOSCommonPlaybackSkill`. See [OCP Skills](ocp-skills.md).

!!! warning "Alpha channel only"
    MediaProvider plugins need prerelease packages. A stable install loads no MediaProvider plugin. [OCP Skills](ocp-skills.md) gives the versions and the install command.

---

## Navigation

| Document | Key Classes | Description |
|---|---|---|
| [skill-classes.md](skill-classes.md) | `OVOSSkill`, `FallbackSkill`, `OVOSCommonPlaybackSkill`, `ActiveSkill`, `OVOSGameSkill`, `ConversationalGameSkill`, `UniversalSkill`, `UniversalFallback` | Full class reference and when to use each |
| [ovos-skill.md](ovos-skill.md) | `OVOSSkill` | Base class: intent registration, settings, resources, GUI, lifecycle |
| [decorators.md](decorators.md) | `intent_handler`, `killable_intent`, `ocp_search`, `layer_intent`, `skill_api_method` | All intent and utility decorators with source citations |
| [skill-classes-reference.md#ovosabstractapplication](skill-classes-reference.md#ovosabstractapplication) | `OVOSAbstractApplication` | Skill-like app that runs without the intent service |
| [skill-classes-reference.md#ovosgameskill](skill-classes-reference.md#ovosgameskill) | `OVOSGameSkill`, `ConversationalGameSkill` | [OCP](ocp-pipeline.md)-integrated game loop with converse and auto-save |
| [skill-classes-reference.md#universalskill](skill-classes-reference.md#universalskill) | `UniversalSkill`, `UniversalFallback` | Translate incoming utterances to one internal language |
| [universal-skills.md](universal-skills.md) | `UniversalSkill`, `UniversalFallback` | Translation behavior and its known faults |
| [converse.md](converse.md) | `ConversationalSkill` | Follow-up utterances with `converse()` |
| [fallbacks.md](fallbacks.md) | `FallbackSkill` | Handlers for utterances that earlier pipeline stages did not match |
| [common-query.md](common-query.md) | `common_query` | Answers to general questions |
| [homescreen.md](homescreen.md) | `IdleDisplaySkill` | Resting screens of the legacy GUI. Do not build a new skill on this class |
| [ocp-skills.md](ocp-skills.md) | `OVOSCommonPlaybackSkill` | MediaProvider plugins for media, and the OCP class for games |
| [testing-your-skill.md](testing-your-skill.md) | `ovoscope` | A first end-to-end test of a skill |
| [skill-api.md](skill-api.md) | `SkillApi`, `skill_api_method` | Inter-skill RPC over the [messagebus](bus-service.md) |
| [skill-filesystem.md](skill-filesystem.md) | `FileSystemAccess` | Per-skill, XDG-compliant file storage |
| [resource-files.md](resource-files.md) | `SkillResources` | Locale, dialog, vocab, regex, and other resource files |
| [skill-settings.md](skill-settings.md) | `JsonStorage`, `PrivateSettings` | Skill settings: persistence, change callbacks, file watching |
|  [layers.md](layers.md) | `IntentLayers` | Enable/disable intent sets at runtime |
| [skill-classes-reference.md#skill-launcher](skill-classes-reference.md#skill-launcher) | `SkillLoader`, `PluginSkillLoader` | Loading skills as plugins or in standalone mode |

---

## Key Concepts

### messagebus

OVOS uses a WebSocket publish/subscribe bus. Every message has three fields:

```python
Message(
    msg_type="my.event.type",   # str — event name
    data={"key": "value"},      # dict — payload
    context={"session": {"session_id": "default"}}  # dict — metadata
)

```

Skills interact with the bus through `self.bus`. Use `self.add_event()` to subscribe and `self.bus.emit()` to publish.

### Settings

Skills store persistent configuration in `$XDG_CONFIG_HOME/<base_folder>/skills/<skill_id>/settings.json` (`<base_folder>` defaults to `mycroft`, see [Skill Settings](skill-settings.md#storage-location)). Access via `self.settings`:

```python
volume = self.settings.get("volume", 50)
self.settings["volume"] = 80

```

The skill saves changed settings after each intent handler, after each handler that `add_event()` registers, and at shutdown. It does not save after a handler that `schedule_event()` or `schedule_repeating_event()` calls, so call `self.settings.store()` there. It does not detect a change inside a stored list or dictionary. Call `self.settings.store()` after such a change. `OVOSAbstractApplication` uses `apps/` instead of `skills/`.
See [Skill Settings](skill-settings.md) for change callbacks and file watching.

### Resources

Resource files live in the skill's `locale/` directory, organized by language tag:

```text
locale/
  en-us/
    dialog/   # .dialog files - spoken responses
    vocab/    # .voc files - keyword lists for Adapt
    intent/   # .intent files - Padatious training phrases
    regex/    # .rx files - named-entity patterns

```

Access via `self.speak_dialog("my.response")`, `self.get_response()`, etc.
See [resource-files.md](resource-files.md).

!!! note "Nested or flat, both work"
    Resource lookup searches the whole language directory recursively. Both the nested-by-type layout shown above (`locale/en-us/dialog/x.dialog`)
    and a flat layout (`locale/en-us/x.dialog`) resolve correctly. Pick whichever layout keeps your
    skill's `locale/` folder easier to navigate.

### Intents

A skill registers two kinds of intent:

- **Keyword intents** use `IntentBuilder` and `.voc` files. The default pipeline matches them with [Adapt](adapt-pipeline.md).
- **Template intents** use `.intent` files. The default pipeline matches them with [Padatious](padatious-pipeline.md).

Other pipeline plugins match the same registrations. See [Intent Pipeline](pipelines-overview.md).

Register intents with `@intent_handler` or `self.register_intent()`.
See [decorators.md](decorators.md) and [ovos-skill.md](ovos-skill.md).

### Decorators

Decorators are the primary way to register skill behavior:

```python
from ovos_workshop.decorators import intent_handler, fallback_handler, skill_api_method
from ovos_workshop.decorators.killable import killable_intent
from ovos_workshop.decorators.layers import enables_layer, layer_intent
from ovos_workshop.decorators.ocp import ocp_search, ocp_featured_media

```

See [decorators.md](decorators.md) for a complete reference with source citations.

### Plugin Discovery

Skills are discovered via Python entry points in `pyproject.toml`:

```toml
[project.entry-points."opm.skill"]
my-skill-id = "my_skill.skill:MySkill"

```

[`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) ([Plugin Manager](plugin-manager.md)) scans the `opm.skill` group at runtime (via `find_skill_plugins()`) and loads the matching classes. It also accepts the legacy `ovos.plugin.skill` group name as a deprecated alias. [ovos-core](https://github.com/OpenVoiceOS/ovos-core) then creates an instance of each skill class, except the skills in `skills.blacklisted_skills` of `mycroft.conf`. A skill whose [runtime requirements](skill-runtime-requirements.md) ask for a network or internet connection waits for that connection before it loads.

!!! warning "Alpha channel only"
    A prerelease `ovos-core` waits for that connection only when `skills.use_deferred_loading` is `true`. With the default configuration, it loads the skill at startup.

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [OVOSSkill](ovos-skill.md)
**Related:** [Skill Metadata File](skill-json.md) · [Skill Classes](skill-classes.md) · [Decorators](decorators.md) · [Skill Structure](skill-structure.md)
