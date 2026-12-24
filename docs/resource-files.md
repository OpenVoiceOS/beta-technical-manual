# Resource Files

<!-- agent-hint
covers: the locale folder layout of a skill, the resource file types, how a skill loads them, and the language fallback
source: OpenVoiceOS/ovos-workshop:ovos_workshop/resource_files.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/resources.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/prompt.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/lint.py, OpenVoiceOS/ovos-utils:ovos_utils/dialog.py, OpenVoiceOS/architecture:intent-2.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: lang-customization.md
-->

!!! abstract "In a nutshell"
    Skills keep their words in separate text files rather than buried in the program code. These "resource files" hold things like the phrases the assistant can say, the example sentences it listens for, and the keywords it recognizes. Each language gets its own folder. This separation makes a skill easy to translate and tweak without touching the code. The sections below explain the folder layout and the kinds of files. See also [Statements](statements.md) for spoken replies and the [Glossary](glossary.md).

??? info "Formal specification"
    The locale folder layout and the plain-text resource formats are specified by **[OVOS-INTENT-2 — Locale Resource Formats](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-2.md)** (a formal [architecture spec](architecture-specs.md)). The template grammar inside them is **[OVOS-INTENT-1](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-1.md)**. OVOS-INTENT-2 defines **seven canonical roles** by extension: `.intent` and `.dialog` (slot-bearing, they may use `{name}` slots), `.entity`, `.voc`, `.blacklist` and `.required` (slot-free, expansion only; `.required` pairs with an `.intent`), and `.prompt` (a whole-file language-model prompt with `{{name}}` substitution, **not** a template). Resources live under `locale/<lang>/` (BCP-47 tags, compared case-insensitively, searched recursively), resolved user, then skill, then core (§2.1). In `ovos-workshop`, `speak_dialog` does not read the core tier, and on a stable install it does not read the user tier either. The `.rx`, `.list`, `.word`, `.value` and `.template` files are **framework extensions**, not OVOS-INTENT-2 roles. Prefer `.entity`/`.voc`/`.blacklist` for portability.

Skills load localized resources from a structured directory layout. Resources are loaded automatically at startup for every language in `native_langs` (`core_lang` + `secondary_langs`).

`.blacklist` is a spec-defined role under OVOS-INTENT-2, and `ovos-workshop` loads it
automatically: a sibling `<name>.blacklist` file (matching an intent,
slot, or entity base name) is merged into the registration blacklist with no skill code
needed (`SkillResources.load_blacklist_file`). The `voc_blacklist=` argument on
`@intent_handler` is a different, unrelated mechanism. It takes `.voc` filenames, not
`.blacklist` filenames.

A blacklist phrase matches as a contiguous sequence of whole words, not a raw substring
(OVOS-INTENT-2 §4.3): a `.blacklist` entry `it` blocks "spell it" but not
"spell itinerary". A `.blacklist` paired with an `.intent` base name suppresses that intent
outright, a hard rejection independent of match confidence. Paired with an `.entity` or
`{slot}` base name instead, it excludes values from that slot: any component that writes a
value into the slot, including an intent transformer that re-extracts it from the raw
utterance after the match, must honor the exclusion. The common use is keeping an anaphoric
pronoun out of a referential slot, for example a `person.blacklist` of "he", "she", "they"
so `{person}` stays unresolved for "how tall is he" and a later stage can fill it from
context.

!!! warning "Alpha channel only"
    The loading of `.blacklist`, `<slot>.blacklist` and `.required` files is prerelease-only. A
    stable install does not load them. There, Padatious also ignores the `voc_blacklist=` argument of
    `@intent_handler`, so check the utterance in the handler.

## Directory Layout

The recommended layout uses a single `locale/` directory:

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

Legacy skills may use separate `dialog/`, `vocab/`, `regex/` subdirectories. These are still supported.

## Resource Types

| Extension | Type | Description |
|---|---|---|
| `.dialog` | Dialog | Spoken responses, one template per line, random selection (OVOS-INTENT-2 role, slot-bearing) |
| `.intent` | Intent | [Padatious](padatious-pipeline.md) training examples (OVOS-INTENT-2 role, slot-bearing) |
| `.voc` | Vocabulary | [Adapt](adapt-pipeline.md) keyword definitions, one keyword per line; a line can expand to several forms of the same keyword (OVOS-INTENT-2 role, slot-free) |
| `.entity` | Entity | Example values for a `{slot}` (OVOS-INTENT-2 role, slot-free) |
| `.blacklist` | Blacklist | Phrases that suppress a paired `.intent` (OVOS-INTENT-2 role, slot-free). Auto-loaded by `ovos-workshop` (`load_blacklist_file`). Unrelated to `voc_blacklist=` on `@intent_handler`, which takes `.voc` filenames. |
| `.required` | Required keywords | Keywords of which at least one must occur in the utterance for the paired `.intent` to match (OVOS-INTENT-2 role, slot-free). Auto-loaded by `ovos-workshop` (`load_required_file`). See [Padatious Intents](intents-padatious.md#required-keywords-the-required-file). |
| `.prompt` | Prompt | A whole-file language-model prompt with `{{name}}` substitution (OVOS-INTENT-2 role) |
| `.rx` | Regex | Adapt regex patterns (**framework extension**, not an OVOS-INTENT-2 role) |
| `.list` | List | A flat list resource (**framework extension**) |
| `.word` | Word | A single word (**framework extension**) |
| `.value` | Named values | One `name,value` pair on each line (**framework extension**) |
| `.template` | Template | Lines of text that the loader fills from a data dict (**framework extension**) |
| `skill.json` | Metadata | `{"examples": ["...", "..."]}` for homescreen example utterances (**framework extension**) |

## Dialog Files

Each line in a `.dialog` file is a possible response. One line is chosen randomly when `speak_dialog` is called:

```text

# my.dialog
Hello there, {name}!
Hi {name}, how are you?
Greetings, {name}!

```

Every line of one `.dialog` file must use the same slot names. If a phrase needs different
slots, put it in a different `.dialog` file.

!!! warning "Alpha channel only"
    `ovos-spec-lint` reports a mix of slot names as an error. The command is part of
    `ovos-spec-tools`, which has no stable release: `pip install -U --pre ovos-spec-tools`.

Mustache template variables are filled from the `data` dict:

```python
self.speak_dialog("my", data={"name": "Alice"})

```

## Vocab Files (Adapt)

Each line is registered as its own keyword, and every line matches the same entity:

```text

# hello.voc
hello
hi
hey there
good morning

```

Parenthesized alternation expands *within a single line*: `(hello|hi|hey)` becomes several forms
of the same keyword. Separate plain lines also match the same keyword. Do not rely on which form
`message.data` gives: it can be the form that the user said or another form of the same line.

!!! warning "A bare `a|b` is not alternation"
    The parentheses are required. A line with a `|` outside a `(...)` group is malformed. The
    loader drops the whole line and logs a warning (OVOS-INTENT-1 §3.6). Either
    wrap it, `(a|b)`, or drop the `|` and put each alternative on its own line.

```text

# hello.voc
(hello|hi|hey there|good morning)

```

The Adapt entity name is the file name without its extension (`hello` for `hello.voc`). Reference it in an `IntentBuilder` with `.require("hello")` / `.optionally("hello")`. Internally the keyword is namespaced as `alphanumeric_skill_id + "hello"` so skills never collide.

!!! warning "Alpha channel only"
    A prerelease keeps the written order of the forms and the case of the file name, and it skips
    a bare `a|b` line. A stable install sorts the forms of a line, and `message.data` gives the
    first one in alphabetical order. It keeps a bare `a|b` line as literal text. It puts the file
    name in title case in the keyword name, but Adapt compares keyword names without regard to
    case, so `.require("hello")` also matches `hello.voc` there.

## Intent Files (Padatious)

One example utterance per line. Supports entity slots `{entity}`, alternation `(a | b)`,
and an optional segment `[x]` — shorthand for `(x|)` (OVOS-INTENT-1 §3.3):

```text

# my.intent
what is the weather in {location}
(show | tell me) the weather
what[ is] the time

```

A line that is a bare slot and nothing else, `{location}`, is malformed: an intent needs
at least one literal word to anchor the match (OVOS-INTENT-1 §3.6).

## Regex Files (Adapt)

A framework extension, not an OVOS-INTENT-2 role: `.rx` complements `.voc` where a
keyword needs to capture the matched text rather than only be present. Each line
is a regular expression using a Python **named** group, `(?P<Name>...)`:

```text

# artist.rx
play (?P<Title>.*) by (?P<Artist>.*)

```

The captured group's name, prefixed with the skill id, becomes an Adapt entity, available the same way a
`.voc` file's file name would be. An unnamed group (`(.*)` without `?P<Name>`)
captures nothing usable: Adapt registers the pattern but no entity comes out
of a match. `.rx` is deprecated alongside the Adapt engine itself; write new
keyword-capturing resources as `.intent` slots or `.entity` files instead.

## Prompt files

`ovos-workshop` does not load `.prompt` files through `self.resources`. Use
[`ovos-spec-tools`](spec-tools-lib.md) to load them.

!!! warning "Alpha channel only"
    `ovos-spec-tools` has no stable release. A prerelease `ovos-workshop` installs it. With a
    stable install, run `pip install -U --pre ovos-spec-tools`.

```python
from ovos_spec_tools import LocaleResources, render_prompt

res = LocaleResources(f"{self.res_dir}/locale")
text = res.load_prompt("summary", self.lang)   # locale/<lang>/summary.prompt
prompt = render_prompt(text, {"query": "weather in Lisbon"})  # fills {{query}}

```

This code reads only the files of the skill. To also read user overrides, give the override
`locale/` folder as `user_locale=`.

## Language Fallback

The loader selects one language folder of the skill. If `locale/<lang>/` exists, the loader
uses only that folder. Do not ship both `locale/en/` and `locale/en-US/`: for `en-US`, a stable
install can use either of them. If `locale/<lang>/` does not exist, the loader uses the folder
of the nearest close language, usually another dialect of the same language. For example, if a
skill has only `locale/en-US/`, the loader uses it for `en-AU`.

The selection applies to the whole folder, not to each file. If the skill has `locale/en-AU/`,
`self.resources` does not find a file that exists only in `locale/en-US/`. Put a complete set
of files in each language folder.

`self.find_resource()` searches for one file. If the skill has no `locale/<lang>/` folder, it
searches each close dialect folder, nearest first. If `locale/<lang>/` exists, do not rely on
this call to find a file of another dialect.

For how OVOS selects the language of an utterance, see [Language Selection](lang-selection.md).

## Loading Resources Manually

```python

# Get SkillResources for current lang
resources = self.resources                         # current self.lang
resources = self.load_lang(self.res_dir, "es-ES")  # specific lang

# Find a specific file
path = self.find_resource("my.dialog", "dialog")
path = self.find_resource("hello.mp3", "snd")

```

## SkillResources API

`SkillResources` is returned by `self.resources` and `self.load_lang()`:

```python

# Render a dialog (returns a string, does not speak)
text = self.resources.render_dialog("my", data={"key": "value"})  # base name, no extension

# Check if a vocab word matches
matches = self.voc_match("hello there", "hello")  # True

# Load a vocab file into a list
words = self.resources.load_vocabulary_file("my.voc")

# Load a dialog renderer
renderer = self.dialog_renderer

```

## `skill.json` Metadata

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

`ovos-workshop` reads only the `examples` field. For all fields, see
[Skill Metadata File](skill-json.md). For the screen that shows the examples, see
[Homescreen](homescreen.md).

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [GUI Skills (GUIInterface)](skill-gui.md)
**Related:** [Padatious Intents](intents-padatious.md) · [Adapt Intents](intents-adapt.md) · [Filesystem Access](skill-filesystem.md) · [SSMLBuilder](ssml.md) · [Customization](customization.md) · [Customizing Language Resources](lang-customization.md)
