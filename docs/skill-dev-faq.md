# Developer FAQ

<!-- agent-hint
covers: frequent skill developer questions
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/converse.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/agents.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-config:ovos_config/meta.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skill_launcher.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/__init__.py, OpenVoiceOS/ovos-utils:ovos_utils/log.py, OpenVoiceOS/OVOS-skills-store:scripts/apply_submission.py, OpenVoiceOS/OVOS-skills-store:scripts/generate_store_data.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/skill-dev-faq.md
see: skills-overview.md
-->

!!! abstract "In a nutshell"
    Short, direct answers to the questions that come up most often while building an OVOS skill.
    Each answer links to the full page for the depth you need. The answers assume you have
    already built a basic skill. Start with [Your First Skill](first-skill.md) if not.

---

## Getting started and the inner dev loop

### My utterance doesn't do anything. Where do I even start looking?

Work through it stage by stage: is the messagebus up, did the mic/wake word fire, did STT produce
text, did a pipeline stage match, did the handler raise, did TTS speak. Each stage has an exact log
line to grep for and a bus message to filter on. Start by injecting the text directly, skipping the
mic entirely:

```bash
ovos-say-to "what time is it"
```

→ details: [Troubleshooting & Debugging](troubleshooting.md)

### How do I test a skill without talking into a microphone?

Three options, cheapest first: `ovos-say-to "some phrase"` injects a `recognizer_loop:utterance`
message as if STT had already produced it. [`ovos-busmon`](troubleshooting-bus.md)
([source](https://github.com/OpenVoiceOS/ovos-busmon)) gives you a browser view of every bus
message live, including a button to inject arbitrary messages yourself. And
[`ovoscope`](ovoscope-overview.md) ([source](https://github.com/OpenVoiceOS/ovoscope)) runs a real
in-process assistant (`MiniCroft`) with no audio hardware at all, so you can write pytest
assertions instead of speaking out loud every time.

→ details: [Test Your Skill](testing-your-skill.md), [Troubleshooting](troubleshooting.md#stage-3-did-stt-produce-text)

### How do I restart just my skill while I'm iterating on it, without restarting all of OVOS?

Use `ovos-skill-launcher`, shipped by
[`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop). It connects to the bus, waits until
[`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) reports ready, and loads one skill in its
own process. When it loads the skill from a directory, it reloads the skill each time you change a
file there:

```bash
ovos-skill-launcher my-first.youruser /path/to/ovos-skill-my-first/ovos_skill_my_first
```

The path is the directory that contains the skill's `__init__.py`.

If you installed the skill with `pip`, `ovos-core` loads it too, and two copies answer. Before you
use the launcher, uninstall the package from the `ovos-core` environment
(`pip uninstall ovos-skill-my-first`) and restart `ovos-core`. A blacklist entry does not help,
because the launcher obeys the same blacklist.

If you give only the `skill_id`, the launcher looks for a folder with that name in the skill
directories. If there is none, it loads the installed skill plugin with that ID. It does not reload
an installed plugin when a file changes.

→ details: [Development Environment](dev-environment.md#hot-reloading-a-skill-while-you-edit-it),
[Running one skill in its own process](composable-deployments.md#running-one-skill-in-its-own-process)

### Why isn't my skill loading at all?

Almost always one of two things: the `opm.skill` entry point in `pyproject.toml` doesn't match what
OVOS is looking for, or the package failed to import. Check `skills.log` for your `skill_id` right
after startup. If the package cannot be imported, one line says `Failed to load plugin entry point`,
with the entry point and the error, but no traceback. If the skill class raises an error when it
starts, the log says `Skill loading failed with` and gives a traceback. If nothing about your skill
appears in the log at all, `pip show <your-package>` to confirm it actually installed, then confirm
the entry point:

```toml
[project.entry-points."opm.skill"]
"my-first.youruser" = "ovos_skill_my_first:MyFirstSkill"
```

The left-hand side (`<skill-name>.<author>`) becomes the `skill_id`. The right-hand side is
`package:ClassName`. `find_skill_plugins()` in
[`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) enumerates this exact
group. A wrong group name or a missing entry point means the skill is invisible, not broken. A wrong
module or class name gives the `Failed to load plugin entry point` line.

→ details: [Your First Skill](first-skill.md#step-5-make-it-installable), [Skill Manager](skill-manager.md)

---

## Why isn't it doing what I expect

### Why doesn't my phrase match my intent?

`ovos-core` logs every pipeline stage it tries, in order, and each one logs a miss if it doesn't
claim the utterance:

```text
DEBUG - no match from <bound method ...PadatiousPipeline.match_high ...>
DEBUG - no match from <bound method ...AdaptPipeline.match_high ...>
```

These are `DEBUG` lines, and the default log level is `INFO`. To see them, add
`"log_level": "DEBUG"` to your user `mycroft.conf` (see
[Turning up log detail](troubleshooting.md#turning-up-log-detail)).

Reproduce it deterministically with `ovos-say-to "the exact phrase"`, then grep `skills.log` for
that text. If every matcher rejects it, check three things first:

- The skill loaded.
- The pipeline plugin for your intent type is installed. If it is not, the log says
  `Unknown pipeline matcher`.
- Training is complete.

If all three are correct, the cause is usually your intent files (a missing sample phrase or wrong
vocabulary). Add the phrasing to your `.intent`/`.voc` file, then reload the skill so that it
registers its intents again.

→ details: [Troubleshooting: Stage 4](troubleshooting.md#stage-4-which-pipeline-stage-matched-or-didnt), [Pipelines Overview](pipelines-overview.md)

### Should my skill use Adapt or Padatious for intent matching?

Padatious is the better default for most skills: you give it example phrases, not hand-written
rules, and it localizes easily to other languages. It does not cover broad paraphrasing, so put the
common phrasings in your `.intent` file. Reach for Adapt instead only for a personal/private skill
where you need strict, predictable command-and-control matching in a single language you fully
control.

→ details: [Adapt Pipeline](adapt-pipeline.md#when-to-use-adapt-in-ovos), [Padatious Pipeline](padatious-pipeline.md#when-to-use)

### My skill needs a follow-up question. How do multi-turn conversations work?

Two different mechanisms depending on the shape of the follow-up. If you're waiting for the answer
to a specific question you just asked, call `self.get_response(...)`. It blocks and returns the
next utterance (or `None` on timeout). If instead you want your skill to keep intercepting *any*
follow-up for a while after it last acted ("yes", "no", "the red one"), implement `converse()`.
That requires subclassing `ConversationalSkill`, not the plain `OVOSSkill`:

```python
from ovos_workshop.skills.converse import ConversationalSkill

class MySkill(ConversationalSkill):
    def can_converse(self, message):
        # the decision is here: True means this skill handles the utterance fully
        return "yes" in message.data["utterances"][0]

    def converse(self, message):
        self.speak("Great!")
        return True
```

→ details: [Converse](converse.md)

### I implemented `converse()` but it never fires. Why?

Three gates sit in front of it. First, your skill must subclass `ConversationalSkill`, and its
`can_converse()` method must return `True` for the utterance. If you do not override
`can_converse()`, the skill declines every time. The other two gates are outside your skill's code.

Second, converse participation is opt-in/opt-out per skill via `ConverseMode` and the converse
whitelist/blacklist. If your skill isn't allowed to converse at all, `converse()` is never called no
matter what it returns.

Third, converse only runs for skills that are active in the session. A skill becomes active when an
utterance is dispatched to it (for example, on an intent match) or when it calls `self.activate()`.
It stays active for `skills.converse.timeout` seconds (default `300`). `speak()` alone does not
activate a skill.

Check all three before you assume that your `converse()` logic is broken.

→ details: [Permissions & Activation Control](permissions.md), [Converse](converse.md),
[Converse Pipeline](converse-pipeline.md)

---

## Language, settings, and where things live

### How do I make my skill speak in more than one language?

Put per-language `.intent`/`.voc`/dialog files under `locale/<lang>/`, and a translated `skill.json`
in the same folder for translated example phrases on the homescreen. The Skill store keeps one entry
for each skill. Padatious intents localize with the least friction since they're trained from example
phrases rather than hand-written grammar rules.

→ details: [Skill Structure](skill-structure.md), [Language Support](lang-support.md), [Skill Metadata File](skill-json.md#language-support)

### Where do my skill's settings and files actually live on disk?

Settings live at `$XDG_CONFIG_HOME/<base_folder>/skills/<skill_id>/settings.json`. On most Linux
systems that's `~/.config/mycroft/skills/<skill_id>/settings.json`, since `<base_folder>` defaults
to `mycroft` for backwards-compatibility. The `OVOS_CONFIG_BASE_FOLDER` environment variable renames
it. Set it for every OVOS service, so that all of them use the same folder. A
`FileWatcher` on that path fires `ovos.skills.settings_changed` whenever it changes. Persistent
skill data belongs under `self.file_system`, not a path you build yourself. It resolves to `$XDG_DATA_HOME/<base_folder>/filesystem/skills/<skill_id>/` (with the default base folder: `~/.local/share/mycroft/filesystem/skills/<skill_id>/`) and survives skill reinstalls.

```python
self.settings.get("my_key", "default")   # read
self.settings["my_key"] = "value"        # write, saved after the event handler and at shutdown
with self.file_system.open("cache.json", "w") as f:
    ...
```

→ details: [Skill Settings](skill-settings.md), [Filesystem Access](skill-filesystem.md), [Locations](locations-ref.md)

---

## Dependencies, packaging, and sharing

### Where do my skill's Python dependencies go, `skill.json` or `pyproject.toml`?

`pyproject.toml`'s `dependencies` list is what actually gets installed by `pip`. That's the real
dependency mechanism. `skill.json` only carries `extra_plugins`, for companion OVOS plugins (a TTS
voice, a G2P engine) your skill expects to be present but doesn't import as a Python dependency.
`ovos-workshop` never reads `skill.json` to install anything.

→ details: [Skill Metadata File](skill-json.md#installation-behavior)

### How do I share or publish my skill?

Push it to a GitHub repository (`source` in `skill.json` should point there). Optionally publish it
to PyPI too and set `package_name` so people can `pip install` it directly. A skill without a PyPI
release can still be installed from git with `pip install git+<repository URL>`. No OVOS tool reads
`pip_spec`. From there, list it on the
[OVOS Skill store](https://openvoiceos.github.io/OVOS-skills-store).

You submit the skill with the store's **Submit Skill** form or a
[skill-submission issue](https://github.com/OpenVoiceOS/OVOS-skills-store/issues/new?template=skill_submission.yml).
The form prepares a GitHub issue for you. In both cases, the store reads only the JSON inside a code
fence with the `json` language tag in that issue. The form writes an icon name into the JSON, but the
store validator accepts only a URL in `icon`. Delete the `"icon"` line before you create the issue, or
the submission fails.
The entry uses the `skill.json` field names. The store requires `skill_id`, `source`,
`package_name`, `name`, `description`, `examples`, and `tags`. It keeps its own copy of the entry in
the [OVOS-skills-store](https://github.com/OpenVoiceOS/OVOS-skills-store) repository, and shows
`name`, `description`, `examples`, `tags`, `icon`, and `author`. When you change `skill.json`, update
the store entry too.

→ details: [Skill Metadata File: Sharing your skill](skill-json.md#sharing-your-skill)

---

### Can I sell my skill, or gate features behind a license key?

There is no monetization, DRM, or licensing mechanism anywhere in the stack: skills are
plain Python packages, `skill.json`'s `license` field is SPDX open-source metadata, and
nothing in skill loading checks entitlements. You can of course implement your own
license-key check inside your skill's code, but the platform gives you no enforcement,
store billing, or copy protection.

---

## Using AI/LLMs from a skill

### Can I use an LLM inside my skill?

Yes, two ways. If you just want conversational fallback behavior for your whole assistant, that's
what a [persona](personas.md) is for, with no skill code needed. If you specifically want your skill's
own handler to call an LLM (to phrase a reply, summarize something, classify an answer), load an
agent engine plugin directly and call it like any other object:

!!! warning "Alpha channel only"
    The chat engines and `load_chat_plugin` need the prerelease:

    ```bash
    pip install -U --pre ovos-openai-plugin
    ```

```python
from ovos_plugin_manager.agents import load_chat_plugin
from ovos_plugin_manager.templates.agents import AgentMessage, MessageRole

engine_cls = load_chat_plugin("ovos-chat-openai-plugin")  # the entry point name, not the package name
engine = engine_cls(config={})  # see the plugin's own README for its config keys (API URL, key, model)
reply = engine.continue_chat([AgentMessage(role=MessageRole.USER, content="summarize this in one sentence: ...")])
```

The engine in this example comes from
[`ovos-openai-plugin`](https://github.com/OpenVoiceOS/ovos-openai-plugin).

`continue_chat(messages: List[AgentMessage], session_id="default", lang=None, units=None, tools=None) -> AgentMessage`
is the same method every `ChatEngine` implements, regardless of backend, so swapping providers
doesn't touch your skill's logic.

→ details: [Agent Plugins](agent-plugins.md), [Agent Engine Types](agent-plugins.md#agent-engine-types), [Personas](personas.md)

---

## Still stuck?

Ask in the **[skills channel on OVOS Chat](https://matrix.to/#/#openvoiceos-skills:matrix.org)**, or
post a longer question on the **[Open Conversational AI forum](https://community.openconversational.ai/)**.
Include a log excerpt or `ovos-busmon` export for the stage where the trail goes cold. See
[Troubleshooting](troubleshooting.md#where-to-ask-for-help).

---

**Read next:** [Skill Development Overview](skills-overview.md) · [Testing Your Skill](testing-your-skill.md)
**Related:** [Your First Skill](first-skill.md) · [Troubleshooting & Debugging](troubleshooting.md) · [Skill Cookbook](skill-cookbook.md) · [Testing Reference (ovoscope)](ovoscope-overview.md)
