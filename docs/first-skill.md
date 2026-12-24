# Your First Skill

<!-- agent-hint
covers: a minimal skill from template to first answer
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skill_launcher.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/scripts.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/__init__.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:pyproject.toml, OpenVoiceOS/ovos-docker:core/files/entrypoint.sh, OpenVoiceOS/ovos-installer:utils/common.sh, OpenVoiceOS/ovos-skill-hello-world:ovos_skill_hello_world/locale/en-US/intents/greetings.intent
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/first-skill.md
see: skill-structure.md
-->

!!! abstract "In a nutshell"
    A **skill** is an add-on that teaches OVOS a new ability. Here is a hands-on
    walkthrough. You'll create a tiny skill from scratch, install it, and talk to it, in about
    ten minutes. You only need to be comfortable creating a few text files. New to the words
    here? Keep the [Glossary](glossary.md) open.

By the end you'll have a skill that answers when you say *"greet me"*. Once you've done it once,
every other skill is just more of the same idea.

!!! note "Before you start: OVOS needs to already be installed"
    This walkthrough assumes OVOS is already installed and its Python environment is available
    to work in. See [ovos-installer](ovos-installer.md) or [RaspOVOS](install-raspovos.md) if
    you haven't done that yet. The ten minutes below covers writing and installing the skill
    itself, once that environment is in place.

    The flow runs from creating the folder layout to a working skill, checks the "greet me" reply,
    and loops back to the pip install step on failure:

    ```mermaid
    flowchart TD
        A["Step 1: create folder layout"] --> B["Step 2: write skill code"]
        B --> C["Step 3: write .intent file"]
        C --> D["Step 4: write .dialog file"]
        D --> E["Step 5: pyproject.toml + entry point"]
        E --> F["Step 6: pip install -e ."]
        F --> G["Restart ovos-core"]
        G --> H{"Say 'greet me'"}
        H -->|OVOS replies| I["Done"]
        H -->|no reply| J["Check ovos-logs show -l skills"]
        J --> F
    ```

    *Diagram:* The flow runs from creating the folder layout through the pip install step to
    restarting ovos-core, then checks whether saying "greet me" gets a reply, looping back to
    the pip install step on failure.

## What a skill is made of

A skill is a small folder with three kinds of files:

| File | What it holds | Example |
|---|---|---|
| **the skill code** (`__init__.py`) | the Python that runs when an intent matches | "when the user says hello, speak a greeting" |
| **intent files** (`*.intent`) | example sentences **the user might say** | `hello`, `hi there` |
| **dialog files** (`*.dialog`) | lines **OVOS can speak back** (it picks one at random) | `Hello! Nice to meet you.` |

The intent and dialog files live in a `locale/<language>/` folder, so the same skill can be
translated. That's the whole model. [Anatomy of a Skill](skill-structure.md) covers it in depth.

## Step 1: Create the folder layout

Make this structure, and actually replace `youruser` with your own name/handle (and pick
your own skill name) **before** installing, not later: the folder and `pyproject.toml` names
become the package name and `skill_id`, and two skills with the same `skill_id` installed on
one machine shadow each other. On your own single machine the literal names work, which is
exactly why the collision goes unnoticed until a second copy shows up (a shared computer, a
classroom, a copied repo):

```text
ovos-skill-my-first/
├── pyproject.toml
└── ovos_skill_my_first/
    ├── __init__.py
    └── locale/
        └── en-us/
            ├── intents/
            │   └── Hello.intent
            └── dialog/
                └── hello.dialog
```

!!! note "Both layouts work"
    OVOS walks the *entire* `locale/<lang>/` folder looking for a file by name. So grouping
    files into `intents/`/`dialog/` subfolders (as above) or dropping them flat directly in
    `locale/en-us/` both work equally well. Pick whichever keeps your skill readable. The
    language folder name itself is also case-insensitive (`en-us` and `en-US` are the same
    folder to OVOS). See [Anatomy of a Skill](skill-structure.md) and
    [Intent Design](intents.md) for more on this layout.

## Step 2: Write the skill code

Every skill is a Python class that subclasses [`OVOSSkill`](ovos-skill.md), which comes from
[ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop). A **decorator** (a
line starting with `@` placed just above a function) tells OVOS what that function is for. Here
`@intent_handler("Hello.intent")` means *"run this function when the user says something matching
`Hello.intent`"* (see [Decorators](decorators.md) for the full list). `self.speak_dialog("hello")`
then speaks a random line from `hello.dialog`.

`ovos_skill_my_first/__init__.py`:

```python
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler


class MyFirstSkill(OVOSSkill):

    def initialize(self):
        # runs once, after the skill is loaded and connected to the bus.
        # The framework marks initialize() as legacy. You can put this code in
        # __init__(self, *args, **kwargs), after super().__init__(*args, **kwargs).
        # The loader passes bus and skill_id, so pass the arguments on.
        self.log.info("MyFirstSkill is ready")

    @intent_handler("Hello.intent")
    def handle_hello(self, message):
        self.speak_dialog("hello")
```

That's the entire skill. `initialize()` is optional. You only need it once you have setup work
that depends on the skill being fully wired up (reading [settings](skill-settings.md), registering
extra event handlers, and so on).

## Step 3: Tell OVOS what the user might say

`ovos_skill_my_first/locale/en-us/intents/Hello.intent`: one example phrase per line. OVOS
learns the *pattern* from these, so you don't have to list every wording:

```text
hello
hi there
say hello
greet me
```

!!! note "Three file formats, don't mix them up"
    A skill uses three different formats side by side: `pyproject.toml` is **TOML**,
    `.intent` and `.dialog` files are **plain text** (one phrase per line, with no quotes or
    commas around the line), and only `skill.json` is **JSON**. The classic mistake is to write
    an `.intent` file like a JSON list. Every stray quote or comma becomes part of the
    phrase to match. Brackets have a special meaning in these files: `(a|b)` for alternatives,
    `[word]` for an optional word and `{name}` for a value to fill in. See
    [Intent Design](intents.md).

## Step 4: Write what OVOS says back

`ovos_skill_my_first/locale/en-us/dialog/hello.dialog`: one option per line. OVOS picks one at
random so the assistant doesn't sound robotic:

```text
Hello! Nice to meet you.
Hi there!
Hey — how can I help?
```

## Step 5: Make it installable

A skill is just a Python package that advertises itself to OVOS through an **entry point**.
`pyproject.toml`:

!!! note "You don't need to understand this file yet"
    Replace `ovos-skill-my-first` (the project name), the `ovos_skill_my_first` package
    folder wherever it appears, and `youruser` (your username), then copy the rest as-is.

```toml
[build-system]
requires = ["setuptools>=61", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "ovos-skill-my-first"
version = "0.0.1"
description = "My first OVOS skill"
requires-python = ">=3.11"
license = {text = "Apache-2.0"}
dependencies = ["ovos-workshop>=0.0.1"]

# "<skill-name>.<author>" becomes the skill_id; the right-hand side is package:ClassName
[project.entry-points."opm.skill"]
"my-first.youruser" = "ovos_skill_my_first:MyFirstSkill"

[tool.setuptools]
packages = ["ovos_skill_my_first"]

[tool.setuptools.package-data]
# match whichever locale layout you picked: the first glob covers files placed flat
# directly in locale/<lang>/, the second covers files grouped in locale/<lang>/intents/
# and locale/<lang>/dialog/ subfolders — list both if you're not sure which you'll use
ovos_skill_my_first = ["locale/*/*", "locale/*/*/*"]
```

The entry-point key (`my-first.youruser`) becomes your skill's **`skill_id`**
(`<skill-name>.<author>`). The value points at your skill class. The `opm.skill` group is
how the [Plugin Manager](plugin-manager.md)
([ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager)) discovers installed
skills.

For the full packaging reference (including GUI assets in package-data), see
[Anatomy of a Skill](skill-structure.md).

## Step 6: Install it and talk to it

First, activate the same Python environment OVOS runs in, so the skill installs into the
interpreter [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) actually uses. For example,
`source ~/.venvs/ovos/bin/activate` for a venv install. In plain English: a
**[virtual environment](glossary.md)** is an isolated Python install. "Activating" it just means
that **[pip](glossary.md)** installs into the one OVOS actually uses, instead of somewhere else.
See the [Glossary](glossary.md) if these terms are new.

raspOVOS and `ovos-installer` both create that environment at `~/.venvs/ovos`, in the home
folder of the user that runs OVOS. A manual install can use any path.

- Do not use the `Venv:` line on the environment summary screen of the installer. That line
  shows `~/.venvs/ovos-installer`, the environment of the installer itself.
- On a fleet of identically-imaged machines (a classroom set, a batch of
  [satellites](satellites.md)) the path is the same everywhere. Find it once and share it,
  rather than having every person hunt for it separately.
- Advanced: if you installed via [systemd](glossary.md), its unit file's
  `Environment=`/`ExecStart=` lines show the path.
- Still stuck? See [Troubleshooting](troubleshooting.md).

If you run OVOS in containers, there is no host environment to activate. With
[`ovos-docker`](https://github.com/OpenVoiceOS/ovos-docker), the `ovos_core` container
installs each skill folder in `skills/` under your share folder when it starts. The
`OVOS_SHARE_FOLDER` line of the compose `.env` file names the share folder. The example file
uses `/home/ovos/ovos/share`.

From the parent folder of `ovos-skill-my-first/`, copy the skill there and restart the
container:

```bash
mkdir -p /home/ovos/ovos/share/skills
cp -r ovos-skill-my-first /home/ovos/ovos/share/skills/
docker restart ovos_core
```

The container image includes Padatious, so skip the virtual environment steps below and go to
the spoken test. To check that OVOS sees the skill, put `docker exec ovos_core` in front of
the `python -c` command below.

After you change the skill, copy it again and restart the container. If the install fails, the
container exits before `ovos-core` starts, and Docker keeps restarting it: read
`docker logs ovos_core`. See [Docker Deployment](docker-deployment.md).

In a virtual environment, run this from inside the `ovos-skill-my-first/` folder:

```bash
pip install -e .
```

Confirm OVOS can see it before you go any further. This reads the same entry points the skill
loader reads, so it separates a packaging mistake from a matching problem:

```bash
python -c "from ovos_plugin_manager.skills import find_skill_plugins; print(list(find_skill_plugins()))"
```

Your skill id should appear in that list. If it does not, restarting or talking will not help.

Look in the output for `Failed to load plugin entry point`. That line means that Python found
the entry point but cannot import the skill, so check `__init__.py` and the class name. If
there is no such line, check the `opm.skill` entry point in `pyproject.toml`. Also check that
you run the command in the environment where you installed the skill.

Your skill matches with a `.intent` file, which is handled by **Padatious**
([ovos-padatious-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-padatious-pipeline-plugin)).
Padatious is an optional install, so a plain OVOS install may not have it. Check, and add it if
it is missing.

The command depends on your [release channel](release-channels.md). On a testing install:

```bash
pip show ovos-padatious || pip install ovos-padatious -c https://raw.githubusercontent.com/OpenVoiceOS/ovos-releases/refs/heads/main/constraints-testing.txt
```

On a stable install, use `constraints-stable.txt` in that command. A 1.x release of
`ovos-padatious` compiles `fann2`. That build needs `swig` and the FANN development headers
(`libfann-dev` on Debian).

!!! warning "Alpha channel only"
    On an alpha install, use this command:

    ```bash
    pip show ovos-padatious || pip install -U --pre ovos-padatious -c https://raw.githubusercontent.com/OpenVoiceOS/ovos-releases/refs/heads/main/constraints-alpha.txt
    ```

    Do not run a bare `pip install ovos-padatious` on an alpha install. Without a constraints
    file, pip selects the stable release. That release requires `ovos-workshop<8.0.0`, so pip
    downgrades `ovos-workshop`.

The pipeline ID is `ovos-padatious-pipeline-plugin`, but the package you install is
`ovos-padatious`. `pip install ovos-padatious-pipeline-plugin` fails, since there is no such
package. See [Pipeline IDs vs.
plugins](pipelines-overview.md#pipeline-ids-vs-plugins).

Restart `ovos-core`. A restart is required after `pip install -e .`, because a running Python
process does not see an editable install that you add after it starts. The command depends on
your setup:

- `ovos-installer` on Linux: `systemctl --user restart ovos-core.service`. With Raspberry Pi
  tuning enabled, the units are system units, so use
  `sudo systemctl restart ovos-core.service`.
- [raspOVOS](install-raspovos.md): `systemctl --user restart ovos-skills.service`.

[Stage 1 of Troubleshooting](troubleshooting.md#stage-1-is-the-service-even-running-and-is-the-bus-reachable)
shows how to check that the messagebus runs and accepts connections. Then say your
configured wake word first (default **"Hey Mycroft"**), wait for the listening chime, and then
say:

> "**greet me**"

OVOS replies with one of your dialog lines. You just wrote a skill.

!!! note "Why the test phrase is greet me"
    The stock skill
    [`ovos-skill-hello-world`](https://github.com/OpenVoiceOS/ovos-skill-hello-world) also
    trains on "hello" and "hi there", and many installs include it. For those two phrases,
    either skill can answer. "greet me" is in your `Hello.intent` and not in that skill.

!!! note "If OVOS doesn't reply"
    Check the skills log for your skill_id: `ovos-logs show -l skills`. See
    [Troubleshooting](troubleshooting.md) for how to read what it's telling you.

    The most common cause is the one in Step 6: `Hello.intent` is a Padatious intent, and
    Padatious is an optional install. Re-run that check.

    You do not need to edit any pipeline config. The stage is in the shipped default
    `intents.pipeline` already. The plugin just has to be installed for the default to have
    anything to load. [Test Your Skill](testing-your-skill.md) tests the same `.intent` file
    with the Padacioso pipeline plugin, which needs no extra install. A test that passes there
    does not show that Padatious is installed.

!!! tip "Prefer `ovos-say-to` for repeatable tests (and know the spoken-test failure mode)"
    You can send the utterance straight onto the bus as text, skipping the wake word and mic
    entirely: `ovos-say-to "greet me"`. The command comes from
    [ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client). This is the
    **recommended** way to test while iterating.
    It is deterministic and works with no microphone. It is also the way to go when many
    machines test at once (a workshop, a classroom): the default spoken path sends your audio
    to a shared **public community STT server** (see
    [Privacy & Security](privacy-security.md)), so a room full of devices testing
    simultaneously can see recognition turn slow or flaky from server load. That failure
    looks like "OVOS didn't reply" but has nothing to do with your skill. See
    [Troubleshooting](troubleshooting.md#stage-3-did-stt-produce-text)
    for more text-based ways to test a skill.

## Adding a file later? Know which install you have

If you add a new `.intent` or `.dialog` file after this walkthrough, what you do next depends on
how the skill is installed. With an editable install (`pip install -e .`, as used above), the
files live on disk where you edited them, so a restart of `ovos-core` (or the skills service) is
enough. No reinstall needed. With a normal wheel install, the files were copied into the package
at install time, so you must reinstall the skill (`pip install .` again, or the equivalent for a
built wheel) before OVOS can see the new file.

## Where to go next

- **Pull a value out of what the user said** (a name, a city, a number). See [Intent Design](intents.md).
- **Have a back-and-forth** ("what's your name?" then a reply). See [Continuous Conversation](converse.md).
- **Save settings or files**. See [Skill Settings](skill-settings.md) and [Filesystem](skill-filesystem.md).
- **Make it sound good and behave well**. See [Skill Best Practices](skill-best-practices.md).
- **Test it automatically**. See [Test Your Skill](testing-your-skill.md), which continues this
  exact example. For the broader `ovoscope` reference, see [Testing Skills with ovoscope](ovoscope-overview.md).
- **Publish it** so others can install it. See [Sharing your skill](skill-json.md#sharing-your-skill).
- **See how an utterance actually travels through OVOS**. See [Life of an Utterance](life-of-an-utterance.md).
- Browse real skills for ideas in [Skill Examples](skill-examples.md).
- Questions along the way? Ask in the
  [skills channel on OVOS Chat](https://matrix.to/#/#openvoiceos-skills:matrix.org).

---
**Read next:** [Skill Structure](skill-structure.md)
**Related:** [Skill Cookbook](skill-cookbook.md) · [Intent Design](intents.md) · [Test Your Skill](testing-your-skill.md) · [Skill Development Overview](skills-overview.md)
