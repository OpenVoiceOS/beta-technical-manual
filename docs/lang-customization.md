# Customizing Language Resources

<!-- agent-hint
covers: skill locale resource overrides, resolution precedence, language fallback, file formats, sound overrides, parser libraries
source: OpenVoiceOS/ovos-workshop:ovos_workshop/resource_files.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/intents.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/language.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/resources.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/expansion.py, TigreGotico/linguatag:linguatag/_matching.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-utils:ovos_utils/file_utils.py, OpenVoiceOS/ovos-number-parser:ovos_number_parser/__init__.py, OpenVoiceOS/ovos-date-parser:ovos_date_parser/__init__.py, OpenVoiceOS/ovos-lang-parser:ovos_lang_parser/__init__.py, TigreGotico/numtag:docs/adding-a-language.md, TigreGotico/chronologia:docs/adding-a-language.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: resource-files.md
-->

!!! abstract "In a nutshell"
    Every skill ships small text files that say what phrases to listen for and what to say
    back. You can swap in your own versions of those files, to reword a
    reply, fix wording for your accent or dialect, or add a language a skill doesn't
    include, all without editing the skill's actual code. You drop your edited copy into a
    personal folder, and OVOS loads yours instead, falling back to the skill's original for
    anything you didn't change. See [Language Support](lang-support.md) for the bigger
    picture, or the [Glossary](glossary.md) for terms.

OpenVoiceOS lets you override or extend a skill's **locale resources**, the plain-text files
that tell the assistant what to listen for and what to say, without touching the skill's
source code. This is how you localize responses, fix intent matching for your accent, reword
a reply, or add a language a skill doesn't ship. To share a translation with all users, send it
through OVOS Localize: see [the OVOS Localize tutorial](ovos-localize-tutorial.md).

**New here?** A skill ships small text files grouped by language. You can drop your own copy
of any one of those files into a user folder, and OVOS loads yours instead of the skill's.
You only override the files you care about. Everything else falls back to the skill.

??? info "📐 Formal specification"
    Locale resource layout and file formats are defined by **[OVOS-INTENT-2: Locale Resource Formats](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-2.md)** (companion to [OVOS-INTENT-1](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-1.md), the sentence-template grammar). See the [spec index](architecture-specs.md). The sections below describe how OVOS implements that spec. The spec is the normative reference.

---

## Resource Roles

Per OVOS-INTENT-2, every resource is identified by a **(role, base name)** pair, where the role is the file **extension**. There are seven roles:

| Role | Extension | Slots? | Purpose |
|------|-----------|--------|---------|
| Intent | `.intent` | yes (slot-bearing) | Templates matched against the user's speech (ASR input). Slots are filled by the engine at match time. |
| Dialog | `.dialog` | yes (slot-bearing) | Phrases the assistant speaks back (TTS output). Slots are filled by the skill before speaking. |
| Entity | `.entity` | no (slot-free) | Example values that can fill a named slot. |
| Vocabulary | `.voc` | no (slot-free) | A named set of localized phrasings. |
| Blacklist | `.blacklist` | no (slot-free) | Phrases that suppress an intent, or values that must not fill a slot. |
| Required keywords | `.required` | no (slot-free) | Keywords of which at least one must occur for the paired intent to match. |
| Prompt | `.prompt` | no (whole file) | A language-model prompt with `{{name}}` substitution. It is not a template file. |

Two files may share a base name only if their roles differ (`confirm.intent` and `confirm.dialog` are distinct resources). Two files with the **same** extension must not share a base name anywhere in one language's directory tree.

---

## Locale Folder Layout

All localized resources live under a single `locale/` directory, with **one subdirectory per language**, named with a BCP-47 tag. This is case-insensitive: `en-US` and `en-us` are the same:

```text
my-skill/
└── locale/
    ├── en-US/
    │   ├── turn_on.intent
    │   ├── confirm.dialog
    │   ├── device.entity
    │   ├── thing.voc
    │   └── dialogs/            # subdirectories are allowed…
    │       └── greeting.dialog # …and searched recursively
    └── pt-BR/
        └── …
```

A language directory **may** contain subdirectories. A loader resolves a resource by searching the language directory and all its subdirectories recursively. Subdirectory names are an authoring convenience and carry no meaning to the loader.

!!! note "Legacy layouts"
    Some skills use `vocab/<lang>/` and `dialog/<lang>/` directories instead of `locale/<lang>/`. OVOS also searches these for backwards compatibility. Skills you write and overrides should use `locale/`.

---

## Resolution Precedence

The same resource, the same `(role, base name)` pair, may exist in three places. OVOS
resolves it in this order (**first match wins**):

1. **User overrides**: `<xdg_data>/resources/<skill_id>/` (see [Where the user override folder lives](#where-the-user-override-folder-lives))
2. **Skill resources**: the skill's own bundled `locale/<lang>/`
3. **Core resources**: fallback files shipped by the framework (for example [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop)). `speak_dialog` does not read this tier. It renders `.dialog` files from the user folders and the skill folders only.

Overrides apply at **whole-file granularity**: an override file replaces the corresponding
lower-precedence file entirely. You do **not** merge line-by-line. A user `.dialog` file
replaces only the skill's dialog of the same name.

An override folder also serves close regional variants. A folder `en-US` applies to `en-GB`
when you have no `en-GB` override folder. It then takes precedence over the skill's own `en-GB`
file. To keep a variant unchanged, put its own copy of the file in the folder for that variant.

The user-override tier applies to `.dialog`, `.intent`, `.voc`, `.entity`, `.blacklist`,
`.required` and `.rx` (regex) files. `.entity` files have one limit, described in
[How to Override](#how-to-override). The override only takes effect if the user directory
already exists when the skill loads.

!!! warning "Alpha channel only"
    The override behavior on this page needs `ovos-workshop` 9.10.6a1 or later
    (`pip install -U --pre ovos-workshop`). The stable `ovos-workshop` 8.0.0 searches the whole
    `<skill_id>` override folder for a file name, in every language. Its `speak_dialog` does not
    read `.dialog` files from that folder.

### Where the user override folder lives

The user override base is `<xdg_data>/resources/<skill_id>/`, where `<xdg_data>` is the XDG
data path, by default `~/.local/share/mycroft`. Overrides are per language. For each resource
type, the loader takes the first language folder that matches in each of these roots, in this
order (**first match wins**):

1. `<skill_id>/locale/<lang>/` (the OVOS-INTENT-2 §2.1 layout)
2. `<skill_id>/<subdir>/<lang>/`, where `<subdir>` is the legacy folder of the resource type (`vocab`, `dialog` or `regex`)
3. `<skill_id>/<lang>/`

A typical override file path is:

```text
~/.local/share/mycroft/resources/<skill_id>/locale/<lang>/<file>
```

### How to Override

1. **Find the skill ID**, e.g. `ovos-skill-weather.openvoiceos`.
2. **Create the folder**: `~/.local/share/mycroft/resources/<skill_id>/locale/<lang>/`. The loader also reads `~/.local/share/mycroft/resources/<skill_id>/<lang>/`, at a lower precedence.
3. **Copy and edit**: copy the `.dialog`, `.intent`, `.voc`, `.entity`, `.blacklist`, or `.required` file you want to change from the skill's source into that folder and edit it.
4. **Restart** `ovos-core` to pick up the change.

!!! warning "Entity files"
    A user copy of a `.entity` file that the skill ships has no effect by default. OVOS registers
    the `.entity` files from the skill's own language folder. OVOS registers your copy when the
    skill calls `register_entity_file()` for that file, or when the skill ships no folder that
    matches the language.

!!! note "A language that you add"
    Make sure that the language is the `lang` of your `mycroft.conf`, or is in `secondary_langs`.
    A skill registers intents and vocabulary only for these languages.

    ```json
    {
      "secondary_langs": ["eu-ES"]
    }
    ```

!!! tip "Partial overrides"
    Only place the specific files you want to change. The loader uses the skill's own files for everything you didn't override.

### Language fallback

The loader prefers an exact language directory. If there is none, it **may** fall back to the
nearest available language. OVOS resolves this through the language-matching
helpers of [`ovos-spec-tools`](https://github.com/OpenVoiceOS/ovos-spec-tools)
(`lang_matches`/`lang_distance`, which come from
[`linguatag`](https://github.com/TigreGotico/linguatag)) and treats a distance of `10` or less
as a usable regional match (the bound is inclusive), e.g. `en-au` resolving to `en-us`.
Per the spec this fallback is an implementation choice, not a guarantee. Ship the exact
language directory you need.

The selection applies to the whole folder, not to each file. If the language is `en-AU` and
the skill has `locale/en-AU/`, the loader does not use a skill file that exists only in
`locale/en-US/`.

!!! warning "Alpha channel only"
    The `linguatag` distance rule needs the alpha `ovos-workshop` (`pip install -U --pre ovos-workshop`). The stable
    `ovos-workshop` 8.0.0 measures the distance with `langcodes` and accepts only a distance
    below `10`.

---

## File Format Basics

Six roles (all except `.prompt`) are line-oriented UTF-8 text (OVOS-INTENT-2 §3):

- one template per line;
- blank lines and lines beginning with `#` (comments) are skipped;
- both `LF` and `CRLF` line endings are accepted.

Slot-bearing files (`.intent`, `.dialog`) use the OVOS-INTENT-1 sentence-template grammar:
expansion `(a|b)`, optional `[x]`, and named slots `{name}`. Slot-free files (`.entity`,
`.voc`, `.blacklist`, `.required`) use expansion only, with no `{slots}`.

```text
# turn_on.intent  (slot-bearing)
turn on (the|) {device}
(switch|power) on {device}
```

In an `.intent` file, two slots must not be next to each other with nothing between them.
There is no way to tell where the first value ends. OVOS skips such a line (for example
`{r} {g} {b}`) and logs `Skipping malformed template line`. If no line is left for a language,
the intent is not registered for that language. Put a literal word between the slots, for
example `{r} and {g} and {b}`. A `.dialog` file may have adjacent slots.

!!! warning "Alpha channel only"
    The check of `.intent` lines and the `.blacklist` and `.required` files need the alpha
    `ovos-workshop` (`pip install -U --pre ovos-workshop`). The stable `ovos-workshop` 8.0.0 sends
    the lines of an `.intent` file to the intent engine without this check, and it does not read
    `.blacklist` or `.required` files.

```text
# thing.voc  (slot-free)
light
lamp
```

---

## System-wide Resource Overrides

Sounds are not skill resources. Set them in the `sounds` section of `mycroft.conf`, with the
full path of your file:

```json
{
  "sounds": {
    "start_listening": "/home/ovos/sounds/listen.wav"
  }
}
```

A replacement file in a resource folder such as `~/.mycroft/snd/` does not replace a sound that
[`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio) ships, because `ovos-audio` uses its
own file first for a `snd/...` value. See [Audio Service](audio-service.md#audio-feedback-cues-earcons)
for the keys.

The dialogs that `ovos-workshop` ships (for example `skill_error.dialog`) are overridden per
skill, in `<xdg_data>/resources/<skill_id>/locale/<lang>/`.

---

## Customizing Number, Date, and Language-Name Parsers

The technical parsers for numbers, dates, and spoken language names are separate libraries, not skill resources:

- **Numbers**: [`numtag`](https://github.com/TigreGotico/numtag), for example if "22nd" is not read in your language. See [adding a language to numtag](https://github.com/TigreGotico/numtag/blob/dev/docs/adding-a-language.md).
- **Dates**: [`chronologia`](https://github.com/TigreGotico/chronologia). See [adding a language to chronologia](https://github.com/TigreGotico/chronologia/blob/dev/docs/adding-a-language.md).
- **Language names**: [`ovos-lang-parser`](https://github.com/OpenVoiceOS/ovos-lang-parser) maps spoken names to BCP-47 codes and codes to names. See [Language Parser](lang-parser.md).

These are rule-driven per language. Contribute fixes upstream to the respective repository so
every install benefits. Local edits to an installed package do not persist across upgrades.

!!! warning "Alpha channel only"
    [`ovos-number-parser`](number-parser.md) reads numbers through `numtag` for each language
    that `numtag` reads. [`ovos-date-parser`](date-parser.md) reads dates through `chronologia`
    for each language in `CHRONOLOGIA_LOCALES`. The stable releases of the two parsers do not
    use these libraries. Install with `pip install -U --pre ovos-number-parser ovos-date-parser`.

    In these alpha releases, spoken output can come from `numtag`, from `chronologia`, or from a
    writer module in a parser repository, for example `numbers_nl.py` or `dates_he.py`. For a
    language with no module and no `numtag` writer, `pronounce_number` and `pronounce_ordinal`
    fall back to `unicode-rbnf`.

See [Adding a New Language](lang-support.md#adding-a-new-language) for the full path from a
missing language to a released one.

---
**Read next:** [Bidirectional Translation](bidirectional-translation.md)
**Related:** [Language Selection](lang-selection.md) · [Resource Files](resource-files.md) · [Language Support Overview](lang-support.md) (incl. [switching an install's language](lang-support.md#auto-configuration))
