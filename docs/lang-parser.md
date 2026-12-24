
# ovos-lang-parser

<!-- agent-hint
covers: ovos-lang-parser API: language names to BCP-47 codes and back
source: OpenVoiceOS/ovos-lang-parser:ovos_lang_parser/__init__.py, OpenVoiceOS/ovos-lang-parser:requirements.txt, OpenVoiceOS/ovos-utils:ovos_utils/parse.py, OpenVoiceOS/ovos-releases:constraints-stable.txt, OpenVoiceOS/ovos-releases:constraints-alpha.txt
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: lang-selection.md
-->

!!! abstract "In a nutshell"
    This is a small helper that connects the *name* of a language to the short code computers
    use for it. When you say "switch to Spanish", it figures out you mean the language tagged
    `es`. When the assistant needs to mention a language out loud, it turns that code back
    into the spoken name "Spanish". That two-way translation is what lets you change
    languages just by asking. See the [Glossary](glossary.md) for terms, or
    [Language Selection](lang-selection.md) for how OVOS decides which language to use.

!!! warning "Alpha channel only"
    Install the latest prerelease: `pip install -U --pre ovos-lang-parser`. A `pip install`
    without `--pre`, also with the stable or testing [constraints file](release-channels.md),
    gives `0.0.2`. That build has a different matching behavior and no `extract_language`.
    Of the three constraints files, only the alpha file requires a prerelease of this library.

OpenVoiceOS's multilingual language-name parsing and pronouncing library. It converts spoken language names ("Spanish", "Espagnol") to BCP-47 codes (`"es"`) and vice versa, so skills and components can handle language-selection commands in natural speech.

**What you get in 30 seconds:**

```python
from ovos_lang_parser import extract_langcode, pronounce_lang

extract_langcode("switch to Spanish please", "en")   # ("es", 1.0)  -> (code, confidence)
extract_langcode("Brazilian Portuguese", "en")        # ("pt-br", 1.0)  regional codes preserved
pronounce_lang("fr", "en")                            # "French"
```

Because matching is fuzzy, apply a confidence threshold before acting on a result. The OVOS examples treat `conf >= 0.7` as a hit:

```python
code, conf = extract_langcode(utterance, ui_lang)
if conf >= 0.7:
    switch_language(code)
```

When a user says "switch to French", you need the BCP-47 code `"fr"`. When speaking a language back to the user, you need its localized name. This library covers both directions.

The first argument that names a language is the *target* language being talked about. The
`lang` argument is the *UI language the user is speaking in*, which decides the vocabulary of
recognized names. The UI languages that have a name vocabulary are the entries of
`ovos_lang_parser.LANGS`. The
[coverage page](https://github.com/OpenVoiceOS/ovos-lang-parser/blob/dev/docs/coverage.md) of the
library lists them. A UI `lang` outside this set is matched to the closest one, and raises
`ValueError` if nothing is close.

---

## Package layout

| File | Responsibility |
|------|---------------|
| `ovos_lang_parser/__init__.py` | Entire public API — 4 functions plus the `LANGS` constant |
| `ovos_lang_parser/res/<lang>/langs.json` | Per-UI-language JSON files mapping BCP-47 codes to their spoken name(s) in that UI language |

The public surface is four functions (`get_lang_data`, `extract_langcode`, `extract_language`, `pronounce_lang`) plus the `LANGS` constant: the list of UI-language codes that ship a wordlist.

Dependencies: [`ovos-spec-tools`](spec-tools-lib.md) (BCP-47 tag resolution: `standardize_lang`, `closest_lang`, `lang_distance` per OVOS-INTENT-2 §2.2), `langcodes` and `language_data` (CLDR display names / fuzzy name lookup), `ovos-utils` (fuzzy `match_one`). Alternative-name template expansion is handled internally by the module's own `_expand()` regex, not by `ovos-utils`.

---

## Architecture

The library is intentionally minimal. `__init__.py` contains four public functions and a module-level resource directory scan:

```python
RES_DIR = f"{os.path.dirname(__file__)}/res"
LANGS = sorted(entry for entry in os.listdir(RES_DIR)
               if os.path.isfile(f"{RES_DIR}/{entry}/langs.json"))
```

### `get_lang_data(lang)`

1. Uses `ovos_spec_tools.language.closest_lang(lang, LANGS)` to tolerate BCP-47 variants (e.g. `"en-US"` matches `"en"`, `"pt-br"` matches `"pt"`). Raises `ValueError` when `closest_lang` returns `None` (nothing close enough).
2. Opens `res/<closest_lang>/langs.json`.
3. Expands any alternative-name templates (e.g. `"(Español|Castellano)"` → `["Español", "Castellano"]`) with the module's internal recursive `_expand()` regex.
4. Returns a flat `dict` of `spoken_name → bcp47_code` for all known languages in that UI language.

!!! note
    The template syntax is `(a|b)` for alternatives, not square brackets. The library's own `_expand()` function does the expansion. There is no dependency on any external template-expansion helper.

The `langs.json` format maps BCP-47 codes to one or more spoken names, either as a plain string, a JSON list, or a `(alt1|alt2)` template string. For example, `res/de/langs.json` (German UI names) lists Catalan as:

```json
{
  "ca": ["Katalanisch", "Valencianisch"]
}
```

---

## API reference

All four public functions are defined in `ovos_lang_parser/__init__.py`.

### `get_lang_data`

```python
def get_lang_data(lang: str) -> dict
```

Return the full spoken-name-to-code mapping for UI language `lang`.

| Parameter | Type | Description |
|-----------|------|-------------|
| `lang` | `str` | BCP-47 code of the UI language (the language the user is speaking in) |

Returns `dict[spoken_name, bcp47_code]`. Multiple spoken names for the same language produce multiple keys mapping to the same code.

Raises `ValueError` if no resource file is close enough to `lang` (when `ovos_spec_tools.language.closest_lang` returns `None`).

---

### `extract_langcode`

```python
def extract_langcode(text: str, lang: str) -> Tuple[str, float]
```

Identify the language being referred to in `text`, where the user is speaking in `lang`.

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | `str` | Utterance containing a language name, e.g. `"set the language to French"` |
| `lang` | `str` | BCP-47 code of the UI language |

Returns `(bcp47_code, confidence_score)`: the best-matching language code and its match
confidence (0.0-1.0). Matching proceeds in tiers:

1. **Exact whole-word span match** always wins. A wordlist name appearing verbatim as a run of whole words in the utterance returns confidence `1.0`. The most specific (longest) such span wins, so `"American English"` beats `"English"`.
2. **Fuzzy wordlist match** via `ovos_utils.parse.match_one` with `MatchStrategy.TOKEN_SET_RATIO`.
3. **Guarded CLDR fallback** (`langcodes.find`): consulted only when the fuzzy match is below the `0.9` name floor, covering languages that the wordlist of `lang` does not have. It is guarded so `langcodes.find` cannot greedily resolve ordinary words to obscure codes.

Words are split at white space only, so punctuation stays on a word. `Spanish.` or `Chinese?` is
not an exact match, and `extract_language` does not report it. Before the call, replace sentence
punctuation (`.`, `,`, `?`, `!`) with a space. A replacement of one character by one character
keeps the spans of `extract_language` valid for the original text.

!!! warning "Install `rapidfuzz` for the fuzzy tier"
    `ovos-lang-parser` does not install `rapidfuzz`. Without it, `ovos-utils` logs
    `rapidfuzz is not installed` and compares whole strings with Python `difflib` instead of
    token ratios. Fuzzy scores for a long utterance are then lower. The exact match does not
    need `rapidfuzz`. Install it with the library:
    `pip install -U --pre ovos-lang-parser "rapidfuzz>=3.6,<4.0"`.

Non-string or blank `text` returns `("", 0.0)` rather than raising. A zero-confidence match also yields `("", 0.0)`.

Example:
```python
extract_langcode("switch to Spanish please", "en")
# ("es", 1.0)
```

---

### `extract_language`

`extract_language(text, lang) -> List[Dict]` returns one OVOS-INTENT-1 §5.6 slot entry for each
language name of the `lang` wordlist that occurs in `text` as whole words. It does no fuzzy
matching and no CLDR fallback. A name that only `extract_langcode` can resolve is not reported.
The name with the most words wins, and entries do not overlap.

Each entry has a `span`, a `surface` and a `value` of `{code, name}`. `span` is a half-open range
of code points, and `surface` is `text[start:end]`. `name` is the name of the base language,
written in that language (`pt-br` gives `Português`), or `None` when unknown. If a language has no
wordlist of its own, but is close to a language that has one, `name` comes from that close wordlist
when the wordlist has the language: `lb` gives the German name `Luxemburgisch`.

```python
extract_language("speak in German", "en")
# [{"span": [9, 15], "surface": "German", "value": {"code": "de", "name": "Deutsch"}}]
```

### `pronounce_lang`

```python
def pronounce_lang(lang_code: str, lang: str) -> str
```

Return the spoken name of a language code in the UI language `lang`.

| Parameter | Type | Description |
|-----------|------|-------------|
| `lang_code` | `str` | BCP-47 code of the language to pronounce, e.g. `"fr"` |
| `lang` | `str` | BCP-47 code of the UI language |

Returns a single spoken name string. Resolution is most-specific-first: the full tag's curated
name, then the **base-language** curated name (a regioned or private-use tag like `ar-EG` or
`pt-BR-x-caipira` resolves to the name of `ar` / `pt`). If the wordlist has no curated name
either way, it falls back to the CLDR display name via `langcodes` (with `lang` set to `en`: `mwl` →
`"Mirandese"`, `lij` → `"Ligurian"`). This covers the ISO-639 codes that the wordlist of `lang` does
not have. A code is returned unchanged only when neither it nor its base language has a curated or
CLDR name (for example `qaa-x-foo`).

Example:
```python
pronounce_lang("fr", "en")   # "French"
pronounce_lang("es", "en")   # "Spanish"
pronounce_lang("en", "fr")   # "Anglais"
pronounce_lang("mwl", "en")  # "Mirandese"  (CLDR fallback, no curated wordlist entry)
```

---

## Dialects & regional subtags

A language code may carry a region (`ar-EG`, `pt-AO`) or a private-use dialect subtag
(`an-x-ansotano`, `pt-BR-x-caipira`, `ar-IQ-x-qeltu`). The wordlists name languages and a
handful of specific regional varieties. They do not name every dialect. The contract is
explicit:

- Tag standardization (`ovos_spec_tools.language.standardize_lang`) **preserves** region and `-x-` private-use subtags. A tag is never silently collapsed to its base language, and a private-use tag never raises.
- `pronounce_lang` returns the most specific spoken name it has: the full tag's name when one exists, otherwise a documented, lossy-but-safe fall back to the **base-language** name (`ar-EG` → the name of `ar`). This is an acceptable answer, not a failure, when no dialect-specific name is bundled.

---

## Language resource files

Resources live in `ovos_lang_parser/res/<lang>/langs.json`. Each file is written in the UI language indicated by the directory name and lists language names as they would be spoken by a user of that UI language.

A code can list multiple valid spoken forms, as a JSON list, or as a `"(Name1|Name2)"`
alternation string that gets expanded. This allows synonyms (e.g. German lists both
"Katalanisch" and "Valencianisch" for `"ca"`).

---

*Source code: [OpenVoiceOS/ovos-lang-parser](https://github.com/OpenVoiceOS/ovos-lang-parser).*

---
**Read next:** [Numbers](number-parser.md)
**Related:** [Dates & Time](date-parser.md) · [Colors](color-parser.md) · [Quebra Frases](quebra-frases.md) · [Language Selection (internals)](lang-selection.md) · [Language Support](lang-support.md)
