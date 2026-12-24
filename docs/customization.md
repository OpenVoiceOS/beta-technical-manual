# Customization

<!-- agent-hint
covers: User override folder for skill resources, how to add a language to a skill, and the resource file types of a skill.
source: OpenVoiceOS/ovos-workshop:ovos_workshop/resource_files.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-utils:ovos_utils/dialog.py, OpenVoiceOS/ovos-utils:ovos_utils/gui.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-skill-date-time:__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: lang-customization.md
-->

!!! abstract "In a nutshell"
    You don't have to be a programmer to make a skill behave the way you like. You can change what an existing skill says, give your assistant its own personality, or add a language the skill does not ship, all by dropping a few text files into a folder on your device. The original skill stays untouched. Your changes simply override it. The later sections are a reference for developers. For more on those text files, see [Resource Files](resource-files.md). For term definitions, see the [Glossary](glossary.md).

## Resource Files

Resource files are essential components of OVOS skills. They contain data such as dialogs, intents, vocabularies, regular expressions, and templates.

These files define how a skill interacts with the user and responds to queries.

> **RECAP**: the skill contains a `locale` folder with subfolders for each lang, for example `en-us`. Learn more in the [skill structure docs](skill-structure.md).


### The user resources directory

Both procedures below write into the same place: a per-skill override directory under your
XDG data directory.

```
$XDG_DATA_HOME/mycroft/resources/<skill-id>/
```

`XDG_DATA_HOME` is usually `~/.local/share` on Linux, so for the skill ID
`ovos-skill-date-time.openvoiceos` the directory is
`~/.local/share/mycroft/resources/ovos-skill-date-time.openvoiceos/`.

Inside it, put one folder for each language. For each resource type, the loader takes the
first language folder that matches in each root, in this order (**first match wins**):
`locale/<lang>/`, then the legacy `<subdir>/<lang>/` (`vocab`, `dialog` or `regex`),
then `<lang>/`. Use `locale/<lang>/`. Create the directory with `mkdir -p` if it
does not exist. You do not need to fork a skill to change what it says or what languages it
speaks.

!!! warning "Alpha channel only"
    The user `.dialog` files and the per-language user folders need prereleases:
    `pip install -U --pre --upgrade ovos-core ovos-workshop ovos-skill-date-time`. A stable install does not
    read a user `.dialog` file, so the skill speaks its own text. It reads the other user files
    from any folder under `resources/<skill-id>/`, for every language. The stable date and time
    skill names the dialog file of the example `time.current.dialog`, in `locale/en-us/dialog/`.

---

### Customizing Dialogs

The dialog renderer checks the user override directory first, then falls back to the skill's own `locale/`
directory. The override only takes effect if that directory already exists when the skill
loads; create it before starting/restarting the skill, not after.

Replace one dialog file of an installed [skill](skill-design-guidelines.md) with your own
wording. This example replaces `time_current.dialog` in
[`ovos-skill-date-time.openvoiceos`](https://github.com/OpenVoiceOS/ovos-skill-date-time).

An override matches a resource file by its base name in the installed skill, so check the
skill's own `locale` folder for that name first: a rename inside the skill (for example a
base-name change to meet [OVOS-INTENT-2](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-2.md)'s
lowercase-underscore rule) leaves an override written against the previous name unmatched, with no
warning.

1. Find the skill ID and the dialog file you want to replace. The file lives in the skill's
   `locale/en-US/dialog` directory.
2. Copy the `.dialog` file into the `locale/<lang>/` folder of the user resources directory:

    ```bash
    mkdir -p ~/.local/share/mycroft/resources/ovos-skill-date-time.openvoiceos/locale/en-US
    cp <skill>/locale/en-US/dialog/time_current.dialog \
      ~/.local/share/mycroft/resources/ovos-skill-date-time.openvoiceos/locale/en-US/
    ```

    `<skill>` is the folder of the installed skill package, `ovos_skill_date_time`.

3. Edit `time_current.dialog` in that folder. Change, add, or remove lines as you like.

4. Restart OpenVoiceOS so the skill reloads its resources, then ask for the current time.

You hear your own wording instead of the skill's built-in text. When an override has no effect,
check the path, the file name and the extension. Check also that the override directory existed
when the skill loaded. The case of the language folder name does not matter: `en-us` and `en-US`
are the same.

!!! warning "The override replaces the whole file"
    A user dialog replaces only the skill's dialog of the same name. The skill keeps its other
    dialogs for that language.

    The user-specific file is used instead of the skill's own `time_current.dialog`, line for
    line. It is not appended to or merged with the original. If the skill is later updated
    upstream and new lines are added to its `time_current.dialog`, your override keeps
    shadowing the whole file, and you will not see those new lines until you copy them into
    your override yourself.

---

### Local Language support

Add a language to a skill that does not ship it, without waiting for an upstream release.
This example adds Greek (`el-GR`), which the date and time skill does not ship. See
[Language Support](lang-support.md) for the other parts of the assistant that need the language.

1. Find the skill ID and the language code you want to add.
2. Make sure that OVOS loads the language. A skill registers intents only for the languages in
   `lang` and `secondary_langs` of [`mycroft.conf`](config.md). Set `lang` to the new language,
   or add the language to `secondary_langs`:

    ```json
    {
      "secondary_langs": ["el-GR"]
    }
    ```

    By default, an intent of a secondary language matches only when the utterance has that
    language tag, for example from the speech-to-text step. To try the other languages when the
    main one gives no match, see
    [Multilingual Intent Matching](lang-selection.md#multilingual-intent-matching).

3. Create the language folder under the user resources directory:

    ```bash
    mkdir -p ~/.local/share/mycroft/resources/ovos-skill-date-time.openvoiceos/locale/el-GR
    ```

4. Copy the resource files from an existing language folder, such as `en-US`, into it, and keep
   the file names. Copy every file that the skill has, with the files in its subfolders:
   `.intent`, `.entity`, `.voc`, `.dialog`, `skill.json` and each other type of the
   [Resource Types](#resource-types) table. Without an `.intent` file, the skill does not
   register that intent for the new language.
   A user file applies only to the language of its folder. Your Greek `hello.voc` does not
   replace the English one.
5. Translate the copied files.
6. Restart OpenVoiceOS, then test the skill in the new language.

The skill does not take a missing file from a different language. Without an `.intent` file,
that intent does not work in the new language. Without a `.dialog` file, the assistant speaks
the name of the dialog. See [Language Fallback](#language-fallback) for the rule between
dialects of one language.

!!! tip "Send it upstream"
    A local language folder only helps you. Submit the translation through
    [OVOS Localize](https://openvoiceos.github.io/ovos-localize/) to add the language for
    everyone. When the skill ships the language, you do not need your local copy.

---

## Developer: Resource File Reference

The end-user steps above drop files into the same `locale/<lang-code>/` layout described
below. This section is the developer-facing reference for that layout: which resource types
exist, how they are looked up, and how to load them from code.

Skills load localized resources from a structured directory layout. Resources are loaded automatically at startup for every language in `native_langs` (`core_lang` + `secondary_langs`).

### Recommended Layout

```text
my-skill/
├── locale/
│   ├── en-US/
│   │   ├── my.dialog        # spoken responses
│   │   ├── my.intent        # padatious intent examples
│   │   ├── my.voc           # adapt vocabulary keywords
│   │   ├── my.entity        # example values for a {my} slot
│   │   ├── my.rx            # regex patterns for adapt
│   │   └── skill.json       # skill metadata (examples for homescreen)
│   └── es-ES/
│       ├── my.dialog
│       └── my.intent
└── gui/
    └── qt5/
        └── my_page.qml

```

Legacy skills may use separate `dialog/`, `vocab/`, `regex/` subdirectories. These also load.

### Resource Types

| Extension | Type | Description |
|---|---|---|
| `.dialog` | Dialog | Mustache-templated spoken responses (one per line, random selection) |
| `.intent` | Intent | [Padatious](padatious-pipeline.md) training examples |
| `.voc` | Vocabulary | [Adapt](adapt-pipeline.md) keyword definitions, one keyword per line; in a line that expands to several forms, the first form is canonical |
| `.entity` | Entity | Example values for a `{slot}` of an `.intent` template |
| `.blacklist` | Blacklist | Phrases that suppress the `.intent` with the same base name, or values that must not fill a slot |
| `.required` | Required | Keywords, one of which must occur for the `.intent` with the same base name to match |
| `.rx` | Regex | Adapt regex patterns |
| `.list` | List | A flat list resource |
| `.word` | Word | A single word |
| `.value` | Named values | One `name,value` pair on each line |
| `.template` | Template | Lines of text that the loader fills from a data dict |
| `skill.json` | Metadata | `{"examples": ["...", "..."]}` for homescreen example utterances |

See [Resource Files](resource-files.md) for the full description of each type.

!!! warning "Alpha channel only"
    A stable install does not load `.blacklist` or `.required` files.

### Dialog Files

Each line in a `.dialog` file is a possible response. One line is chosen randomly when `speak_dialog` is called:

```text

# my.dialog
Hello there!
Hi! How are you?
Greetings, {name}!

```

Mustache template variables are filled from the `data` dict:

```python
self.speak_dialog("my", data={"name": "Alice"})

```

### Language Fallback

For dialogs, intents and vocabularies, the skill selects one language folder of its own. It takes the folder of the exact `lang` if it exists, or else the nearest dialect of the same language. For example, if `en-US` is the only English folder, the skill uses it for `en-AU`. A file that is not in the selected folder is not taken from another dialect folder.

### Loading Resources Manually

```python

# Get SkillResources for current lang
resources = self.resources                         # current self.lang
resources = self.load_lang(self.res_dir, "es-ES")  # specific lang

# Find a specific file
path = self.find_resource("my.dialog", "dialog")
path = self.find_resource("hello.mp3", "snd")

# Render a dialog (returns string, does not speak)
text = self.resources.render_dialog("my", data={"key": "value"})

# Check if a vocab word matches
matches = self.voc_match("hello there", "hello")  # True

```

### `skill.json` Metadata

Optional file for homescreen integration. Placed at `locale/<lang>/skill.json`:

```json
{
  "name": "My Skill",
  "description": "Does something useful",
  "examples": [
    "what is the weather",
    "tell me the weather in Paris"
  ]
}

```

These examples are emitted to the homescreen as `homescreen.register.examples` on skill startup.

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [Skill Metadata File](skill-json.md)
**Related:** [SSMLBuilder](ssml.md) · [Skill Settings](skill-settings.md) · [Resource Files](resource-files.md) · [Customizing Language Resources](lang-customization.md)
