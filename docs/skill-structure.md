# Skill Structure

<!-- agent-hint
covers: the files of a skill, its lifecycle methods and its packaging
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/resource_files.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skill_launcher.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/stop_service.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-utils:ovos_utils/gui.py, OpenVoiceOS/ovos-utils:ovos_utils/process_utils.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/__init__.py, OpenVoiceOS/ovos-skill-hello-world:pyproject.toml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: first-skill.md
-->

!!! abstract "In a nutshell"
    A skill is just a folder of files, organized in a predictable way so OVOS knows where to find everything. Some files hold the words your skill listens for and the phrases it says back, grouped by language so the skill can be translated. Another file holds the actual instructions for what the skill does. The sections below go through that layout piece by piece, so you can recognize each part when you open a skill. New terms are explained in the [Glossary](glossary.md).

## Anatomy of a [Skill](skill-design-guidelines.md)

### `vocab`, `dialog`, and `locale` directories

The `dialog`, `vocab`, and `locale` directories contain subdirectories for each spoken language the skill supports.
The subdirectories are named using the [IETF language tag](https://en.wikipedia.org/wiki/IETF\_language\_tag) for the
language.
For example, Brazilian Portuguese is 'pt-br', German is 'de-de', and Australian English is 'en-au'.

`dialog` and `vocab` are **deprecated**. They are still supported, but we strongly recommend you use `locale` for new
skills.

!!! note "Do not split a language between the two layouts"
    The resource loader (`ovos_workshop/resource_files.py`) selects one directory for each
    language and resource type. When `locale/<lang>/` exists, the loader reads the vocabulary,
    regex, dialog and intent files of that language from it. It ignores `dialog/<lang>/`,
    `vocab/<lang>/` and `regex/<lang>/`, also for files that exist only there. Move all the
    files of a language to `locale/<lang>/` together.

Inside the `locale` folder you will find subfolders for each language (e.g. `en-us`). Often all you need to do
to translate a skill is add a new folder for your language here.
To translate an existing skill, use [OVOS Localize](ovos-localize-tutorial.md). It needs no code.

Each language folder can have the structure it wants. You may see files grouped by type in a subfolder, or all in the base
folder.

You will find several unfamiliar file extensions in this folder, but these are simple text files.

* `.dialog` files used for defining speech responses


* `.intent` files define **template (example-based) intents** — whole sample phrases
  (matched by [Padatious](padatious-pipeline.md))


* `.voc` files define the keywords used by **keyword (rule-based) intents**
  (matched by [Adapt](adapt-pipeline.md))


* `.entity` files define a named entity used by template intents

[Resource Files](resource-files.md) describes the file types and their formats.

### __init__.py

The `__init__.py` file is where most of the Skill is defined using Python code.

```mermaid
stateDiagram-v2
    [*] --> Starting: __init__() calls super().__init__()
    Starting --> IntentsRegistered: resources loaded, decorated intents registered
    IntentsRegistered --> Initialized: initialize()
    Initialized --> Ready: super().__init__() returns
    Ready --> Running: rest of your __init__()
    Running --> Running: intent_handler / stop()
    Running --> ShuttingDown: shutdown()
    ShuttingDown --> [*]
```

*Diagram:* The skill loads its resources, registers its decorated intents and calls `initialize()`. It runs until OVOS unloads it, and ends after shutdown.

#### Importing libraries

```python
from ovos_workshop.intents import IntentBuilder
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills import OVOSSkill

```

This section of code imports the required _libraries_. Some libraries will be required on every Skill, and your skill
may need to import additional libraries.

#### Class definition

The `class` definition extends the [`OVOSSkill`](ovos-skill.md) class:

```python
class HelloWorldSkill(OVOSSkill):

```

The class should be named logically, for example "TimeSkill", "WeatherSkill", "NewsSkill", "IPaddressSkill". If you
would like guidance on what to call your Skill, please join
the [skills Channel on OVOS Chat](https://matrix.to/#/#openvoiceos-skills:matrix.org).

Inside the class, methods are then defined.

#### __init__()

This method is the _constructor_. It is called when the Skill is first constructed. It is often used to declare state
variables or perform setup actions. Before the call to `super().__init__()`, the skill cannot use `OVOSSkill` methods and properties. After that call, the skill is fully set up and you can use them.

**You usually don't have to include the constructor.**

An example `__init__` method might be:

```python
def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    self.already_said_hello = False
    self.be_friendly = True


```

The `__init__` method must accept at least `skill_id` and `bus` kwargs and pass them to `super()`. We recommend passing `*args, **kwargs` instead, as in the example above.

**NOTE**: `self.skill_id`, `self.file_system`, `self.settings`, and `self.bus` are only available after the call to `super()`.


#### initialize()

`initialize()` is a legacy hook. OVOS calls it from inside `super().__init__()`, after it loads the resource files and registers the decorated intents. It runs before the code that follows `super().__init__()` in your constructor. Thus it cannot read the attributes that your constructor sets after that call.

In new skills, put the setup code in `__init__`, after the call to `super().__init__()`:

```python
def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    self.my_setting = self.settings.get('my_setting')

```

#### @intent_handler

You can register intents by hand in `__init__`, after `super().__init__()`. The `@intent_handler` decorator is a
cleaner way to do this. We cover the different [Intents](intents.md) shortly.

In skills we can see the two different intent styles.

1. A **keyword (rule-based) intent**, triggered by a keyword defined in a `ThankYouKeyword.voc`
   file (matched by Adapt).

```python
   @intent_handler(IntentBuilder('ThankYouIntent').require('ThankYouKeyword'))
   def handle_thank_you_intent(self, message):
       self.speak_dialog("welcome")

```

2. A **template (example-based) intent**, triggered by a list of sample phrases (matched by
   Padatious).

```python
   @intent_handler('HowAreYou.intent')
   def handle_how_are_you_intent(self, message):
       self.speak_dialog("how.are.you")

```

In both cases, the function receives two _parameters_:

* `self` - a reference to the HelloWorldSkill object itself


* `message` - an incoming message from the `messagebus`.

Both intents call the `self.speak_dialog()` method, passing the name of a dialog file to it. In this
case `welcome.dialog` and `how.are.you.dialog`.

#### stop()

You will usually also have a `stop()` method.

OVOS calls the `stop` method when a user says "stop" or a similar command and the [Stop Pipeline](stop-pipeline.md) selects your skill. It also calls `stop` on a global stop, and when it unloads the skill. The method is useful for stopping any output or process that a User might want to end without needing to issue a Skill specific utterance such as media playback or an expired alarm notification.

A skill that implements `stop()` or `stop_session()` must also implement `can_stop()`. OVOS calls `can_stop()` to ask if the skill has something to stop.

In the following example, we call a method `stop_beeping` to end a notification that our Skill has created.

If the skill "consumed" the stop signal, it should return True. Otherwise it should return False.

```python
    def can_stop(self, message):
        return self.beeping

    def stop(self):
        if self.beeping:
            self.stop_beeping()
            return True
        return False

```

A skill that keeps state for each session can also implement `stop_session(session)`. On a stop command, OVOS calls it before `stop()`. If it returns True, OVOS does not call `stop()`.

If a Skill has any active functionality, the stop() method should terminate the functionality, leaving the Skill in a known good state.

The stop pipeline asks the active skills if they can stop. It sends the stop to one skill that answers True. If no skill answers True, it sends the stop to the most recent active skill. A False return from `stop()` does not pass the stop to the next skill.

!!! warning "Alpha channel only"
    When more than one skill answers True, a prerelease [ovos-core](https://github.com/OpenVoiceOS/ovos-core) sends the stop to the most recent of them. A skill that waits for a response in `get_response` comes before the others. A stable `ovos-core` sends the stop to the skill that answers first.

A global stop reaches every skill. "Stop everything" is a global stop, and so is "stop" when no skill is active.

#### shutdown()

OVOS calls the `shutdown` method when it unloads the skill: when OVOS stops, or when it deactivates the skill.
It performs any final actions to ensure all running processes and operations stop safely.
This is useful for Skills that have scheduled future events, are writing to a file or database, or have started other processes.

!!! warning "Alpha channel only"
    A prerelease [ovos-core](https://github.com/OpenVoiceOS/ovos-core) also unloads a skill after the [Skill Installer](skill-installer.md) uninstalls its package, and reloads a skill after the installer upgrades its package. A stable `ovos-core` does neither.

In the following example we cancel a scheduled event and call a method in our Skill to stop a subprocess we initiated.

```python
    def shutdown(self):
        self.cancel_scheduled_event('my_event')
        self.stop_my_subprocess()

```

### settingsmeta.yaml *(optional, legacy)*

This optional file describes a settings UI for the skill. It is a **legacy format from the old
Mycroft backend** that OVOS does not run, so it is **usually absent**. Skills handle their settings
without it, and only some community config tools still read it.

Jump to [Skill Settings Meta](skill-settings-meta.md) for the format, and [Skill Settings](skill-settings.md) for how skills actually read and write settings.


### Packaging and Distribution

Modern OVOS skills use `pyproject.toml` for packaging. This allows your skill to be installed as a standard Python package and registered as a plugin via entry points.

The [Plugin Manager](plugin-manager.md) ([ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager)) finds skills through the `opm.skill` entry point.

By default, the [runtime requirements](skill-runtime-requirements.md) of a skill ask for network and internet before it loads. A skill that works offline declares its own requirements.

!!! warning "Alpha channel only"
    A prerelease [ovos-core](https://github.com/OpenVoiceOS/ovos-core) waits for these requirements only when `skills.use_deferred_loading` is `true`. With the default configuration, every installed skill that is not in `skills.blacklisted_skills` loads at startup. A stable `ovos-core` always waits for them.

A packaged skill has this layout ([ovos-skill-hello-world](https://github.com/OpenVoiceOS/ovos-skill-hello-world) is a complete example):

```text
ovos-skill-hello-world/
├── pyproject.toml
└── ovos_skill_hello_world/
    ├── __init__.py        # the skill class
    ├── locale/
    │   └── en-US/
    │       ├── skill.json
    │       ├── dialog/
    │       ├── intents/
    │       └── vocab/
    └── gui/               # optional
```

#### `pyproject.toml` Example

```toml
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "ovos-skill-hello-world"
version = "0.1.0"
description = "A simple hello world skill for OpenVoiceOS"
readme = "README.md"
authors = [{ name = "Your Name", email = "you@example.com" }]
license = { text = "Apache-2.0" }
dependencies = [
    "ovos-workshop>=0.0.1"
]

[project.entry-points."opm.skill"]
"ovos-skill-hello-world.yourname" = "ovos_skill_hello_world:HelloWorldSkill"

[tool.setuptools]
packages = ["ovos_skill_hello_world"]

[tool.setuptools.package-data]
"*" = ["locale/**/*", "gui/**/*", "*.json"]

```

This broad glob is deliberate. `locale/**/*` picks up every dialog, vocab and intent file,
however you nest them under a language folder. `gui/**/*` adds the [GUI](skill-gui.md) files:
the `gui/<framework>/` pages and the homescreen icons. A `ui/` directory is the legacy Qt5 layout.

#### `skill.json`

This is an optional, per-language file. It lives alongside your dialog and intent
files (e.g. `locale/en-us/skill.json`). At runtime it is read for exactly one purpose:
registering example utterances with the homescreen, so the launcher can show sample things
to say for that language.

!!! note "One file, two readers"
    At runtime, `ovos-workshop` reads only the `examples` key of `locale/<lang>/skill.json`.
    The same file can also carry store metadata (`source`, `package_name`, `pip_spec`,
    `extra_plugins`, `tags`, `icon`, etc.) for skill stores. The Skill store requires
    `source` and `package_name`. No OVOS tool reads `pip_spec`. The
    [Skill Metadata File](skill-json.md) page documents the full set of keys.
    `ovos-workshop` never installs anything from this file.

```json
{
    "examples": ["hello", "say hello"]
}

```

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [Intent Design](intents.md)
**Related:** [Your First Skill](first-skill.md) · [Skill Metadata File](skill-json.md) · [ovos-workshop Documentation](workshop-overview.md) · [Skill Classes](skill-classes.md)
