# OVOS Number Parser

!!! abstract "In a nutshell"
    Computers store numbers as digits (`123`), but people say them as words ("one hundred and twenty-three"). The words differ in every language. This library is the translator between the two: it can read a number out loud for the assistant to speak, or pick a number out of something you said ("set a timer for twenty-five minutes") and turn it back into digits. It also understands fractions and ordinals like "third". See the [Glossary](glossary.md) for unfamiliar terms.

`ovos-number-parser` converts numbers between digits and spoken words across many languages. It speaks a number aloud (`123` → "one hundred and twenty-three"), pulls a number out of free text ("I have twenty apples" → `20`), and detects fractions and ordinals.

**What you get in 30 seconds:**

```python
from ovos_number_parser import pronounce_number, extract_number

pronounce_number(123, "en")            # "one hundred and twenty three"
extract_number("I have twenty apples", "en")   # 20
```

Every function takes an explicit `lang` (a BCP-47 code such as `"en"` or `"pt-br"`). There is no global default language. The readers `numbers_to_digits`, `extract_number`, `extract_number_spans`, `is_fractional` and `is_ordinal` go through the `numtag` library for the languages that `numtag` reads. For another language, `extract_number`, `extract_number_spans` and `is_fractional` raise `NotImplementedError`, and `numbers_to_digits` returns the text unchanged. The writers `pronounce_number` and `pronounce_ordinal` use a module of `ovos-number-parser` for some languages and `numtag` for the languages that `numtag` speaks. For a language with neither, they fall back to [unicode-rbnf](https://github.com/rhasspy/unicode-rbnf).

## Features

- **Pronounce Numbers:** Converts numerical values to their spoken forms (`pronounce_number`).


- **Pronounce Ordinals:** Converts numbers to their ordinal forms (`pronounce_ordinal`).


- **Pronounce Fractions:** Speaks a fraction string such as `"3/2"` (`pronounce_fraction`). `numtag` speaks the fraction first, for each language where `numtag.capabilities(lang)["fraction"]` is true. Otherwise a language with its own module uses its own fraction words, and every other language uses a generic fallback.


- **Extract Numbers:** Extracts a number from text (`extract_number`), or every number with its character offsets (`extract_number_spans`).


- **Words to Digits:** Rewrites spelled-out numbers in a sentence as digits (`numbers_to_digits`).


- **Detect Fractions:** Identifies exact fractional expressions (`is_fractional`).


- **Detect Ordinals:** Checks if a text input is an ordinal number (`is_ordinal`).

## Supported Languages

The table gives the leader languages. Each cell was checked with the number 21 (and 3 for the ordinal).

| Language | `pronounce_number` | `pronounce_ordinal` | `extract_number`, `numbers_to_digits` |
|---|---|---|---|
| pt-PT, pt-BR | yes | yes | yes |
| es-CO | yes | yes | yes |
| fr-FR | yes | yes | yes |
| it-IT | yes | yes | yes |
| de-DE | yes | yes | yes |
| nl-NL | yes | yes | yes |
| da-DK | yes | yes | yes |
| kab | yes | yes | yes |
| hi-IN | yes | yes | yes |
| bn-IN | yes | yes | yes |
| mwr | yes | yes | yes |

The readers and most writers go through [numtag](https://github.com/TigreGotico/numtag). Its public API prints the language sets of the installed version. The names are numtag lexicon names, and a regional tag such as `pt-BR` resolves to its lexicon:

```bash
python -c "import numtag; print(' '.join(sorted(numtag.languages())))"          # read
python -c "import numtag; print(' '.join(sorted(numtag.writer_languages())))"   # spoken
python -c "import numtag as n; print(' '.join(sorted(l for l in n.writer_languages() if 'ordinal' in n.capabilities(l)['forms'])))"  # ordinals
python -c "import numtag as n; print(' '.join(sorted(l for l in n.writer_languages() if n.capabilities(l)['fraction'])))"           # fractions
```

A language that numtag does not speak can have its own module in ovos-number-parser (`ovos_number_parser/numbers_<lang>.py`).

`pronounce_number` also speaks the Arabic varieties `arq`, `aeb`, `ary` and `apc` in their colloquial forms. For example, `pronounce_number(21, "ary")` gives `"واحد وعشرين"`, and `pronounce_number(21, "ar")` gives `"واحد وعشرون"`. See [`docs/languages.md`](https://github.com/OpenVoiceOS/ovos-number-parser/blob/dev/docs/languages.md) in the repo for the full per-language matrix.

### If your language is not listed

`pronounce_number` and `pronounce_ordinal` fall back to [unicode-rbnf](https://github.com/rhasspy/unicode-rbnf)
for a language with no module and no `numtag` writer, so those two functions usually still work.
`extract_number`, `extract_number_spans` and `is_fractional` have no fallback: a language that `numtag` does not read raises
`NotImplementedError`. `numbers_to_digits` never raises; it returns a language that `numtag` does not read
unchanged. See the [Supported languages](https://github.com/OpenVoiceOS/ovos-number-parser#supported-languages)
section of the repo README for the current full list.

!!! note
    The Romance languages with their own module share a common `NumberVocabulary` engine for pronunciation. Extraction goes through `numtag` for every language that `numtag.languages()` gives.

## Installation

To install OVOS Number Parser, use:

```bash
pip install ovos-number-parser

```

## Usage

### Pronounce a Number

Convert a number to its spoken equivalent.

```python
def pronounce_number(number: Union[int, float], lang: str, places: int = 3, short_scale: Optional[bool] = None,
                     scientific: bool = False, ordinals: bool = False,
                     digits: Optional[DigitPronunciation] = None,
                     gender: Optional[GrammaticalGender] = None,
                     scale: Optional[Scale] = None,
                     case: Optional[str] = None) -> str:
    """
    Convert a number to its spoken equivalent. `case` applies to Arabic only.

    Args:
        number: The number to pronounce.
        lang (str): A BCP-47 language code.
        places (int): Number of decimal places to express. Default is 3.
        short_scale (bool): DEPRECATED, use the `scale` enum instead. Short (True) or long scale (False) for large numbers. When left `None`, the language's canonical convention applies (e.g. `pt-br` short, `pt-pt` long), not an unconditional short scale.
        scientific (bool): Pronounce in scientific notation if True.
        ordinals (bool): Pronounce as an ordinal if True.
        digits (DigitPronunciation): Digit-reading style (e.g. read digit-by-digit). Honored by pt/mwl.
        gender (GrammaticalGender): Grammatical gender for languages that inflect numbers. None gives the language's own form: feminine in Hebrew, masculine elsewhere.
        scale (Scale): Preferred way to select short/long scale; resolved to an effective
            scale for every language whose backend takes one.

    Returns:
        str: The pronounced number.

    Raises:
        NotImplementedError: if the language has neither an implementation nor a unicode-rbnf fallback.
    """

```

> `digits` (`DigitPronunciation`, from `ovos_number_parser.util`) affects the languages built on the shared `NumberVocabulary` base class and the `numtag` writers that take a digit style. Other languages ignore it. `gender` (`GrammaticalGender`, same module) reaches these and the other languages whose number words inflect for gender, such as `cs`, `de`, `pl`, `ru`, `he` and `ar`. `scale` (`Scale`, same module) selects the short or long scale in the backends that take one. A backend that takes no scale ignores it.

> `pronounce_number` also accepts a Python `complex` value and speaks it in rectangular `a+bi` form, e.g. `pronounce_number(complex(3, 2), "en")` → `"three plus two i"`. The number itself is composed from the per-language cardinal pronunciation. Only the "plus"/"minus"/"i" connectives are language-specific (English used as the default).

**Example Usage:**

```python
from ovos_number_parser import pronounce_number

# Example
result = pronounce_number(123, "en")
print(result)  # "one hundred and twenty three"

```

### Pronounce an Ordinal

Convert a number to its ordinal spoken equivalent.

```python
def pronounce_ordinal(number: Union[int, float], lang: str, short_scale: Optional[bool] = None,
                      gender: GrammaticalGender = GrammaticalGender.MASCULINE,
                      scale: Optional[Scale] = None,
                      case: Optional[str] = None) -> str:
    """
    Convert an ordinal number to its spoken equivalent. `case` applies to Arabic only.

    Args:
        number: The number to pronounce.
        lang (str): A BCP-47 language code.
        short_scale (bool): DEPRECATED, use the `scale` enum instead. Short (True) or long scale (False) for large numbers.
        gender (GrammaticalGender): Grammatical gender, for languages whose ordinals inflect.

    Returns:
        str: The pronounced ordinal number.

    Raises:
        NotImplementedError: if the language has neither an implementation nor a unicode-rbnf fallback.
    """

```

`az`, `fr` and `ru` speak the ordinal through their own `pronounce_number`. A language that `numtag` speaks ordinals for speaks it through `numtag`. `en` uses the unicode-rbnf fallback.

**Example Usage:**

```python
from ovos_number_parser import pronounce_ordinal

# Example
result = pronounce_ordinal(5, "en")
print(result)  # "fifth"

```

### Extract a Number

Extract a number from a given text string.

```python
def extract_number(text: str, lang: str, short_scale: Optional[bool] = None, ordinals: bool = False,
                    scale: Optional[Scale] = None) -> Union[int, float, bool]:
    """
    Extract a number from text.

    Args:
        text (str): The string to extract a number from.
        lang (str): A BCP-47 language code.
        short_scale (bool): DEPRECATED, use the `scale` enum instead. Short scale if True, long scale if False.
        ordinals (bool): Consider ordinal numbers.

    Returns:
        int, float, or False: The extracted number, or False if no number found.
    """

```

**Example Usage:**

```python
from ovos_number_parser import extract_number

# Example
result = extract_number("I have twenty apples", "en")
print(result)  # 20

```

`extract_number_spans` returns every number in the text as a `NumberSpan` with `start`, `end`, `surface` and `value`:

```python
from ovos_number_parser import extract_number_spans

extract_number_spans("two hundred and five apples and 3.5 pears", "en")
# [NumberSpan(start=0, end=20, surface='two hundred and five', value=205),
#  NumberSpan(start=32, end=35, surface='3.5', value=3.5)]
```

### Check for Fractional Numbers

Identify if the text contains a fractional number.

```python
def is_fractional(input_str: str, lang: str, short_scale: Optional[bool] = None,
                   scale: Optional[Scale] = None) -> Union[bool, float]:
    """
    Check if the text is a fraction.

    Args:
        input_str (str): The string to check if fractional.
        lang (str): A BCP-47 language code.
        short_scale (bool): DEPRECATED, use the `scale` enum instead. Short scale if True, long scale if False.

    Returns:
        bool or float: False if not a fraction, otherwise the fraction as a float.
    """

```

**Example Usage:**

```python
from ovos_number_parser import is_fractional

# Example
result = is_fractional("half", "en")
print(result)  # 0.5

```

### Check for Ordinals

Determine if the text contains an ordinal number.

```python
def is_ordinal(input_str: str, lang: str) -> Union[bool, float]:
    """
    Check if the text is an ordinal number.

    Args:
        input_str (str): The string to check if ordinal.
        lang (str): A BCP-47 language code.

    Returns:
        bool or float: False if not an ordinal, otherwise the ordinal as a float.
    """

```

**Example Usage:**

```python
from ovos_number_parser import is_ordinal

# Example
result = is_ordinal("third", "en")
print(result)  # 3

```

> `is_ordinal` reads through `numtag` for the languages that `numtag` reads. For another language, it looks up the word in a table of the ordinals that `pronounce_ordinal` speaks for 1 to 100 and the round scale values, and returns `False` when the word is not there.

### Words to Digits

Rewrite spelled-out numbers inside a sentence as digits, leaving the rest of the text intact.

```python
from ovos_number_parser import numbers_to_digits

numbers_to_digits("set a timer for twenty five minutes", "en")
# "set a timer for 25 minutes"
```

```python
def numbers_to_digits(utterance: str, lang: str, scale: Optional[Scale] = None) -> str: ...
```

`scale` (`Scale.LONG` / `Scale.SHORT`, from `ovos_number_parser.util`) only matters for languages that distinguish short/long scale (e.g. `pt`/`mwl`). `numbers_to_digits` reads through `numtag` for every language that `numtag` reads. It returns any other language unchanged, and it never raises.

!!! note
    Kabyle (`kab`) has two coexisting numeral systems: everyday loan-word counting (Arabic-derived above ten, e.g. `waḥed u ɛecrin` = 21) used for pronunciation, and a formalized pan-Amazigh proposal (invariable tens, descending magnitudes, no connectors) that extraction also recognizes. `kab` counts only up to 9999 and has no scale or fraction vocabulary.

### Pronounce a Fraction

Speak a fraction string such as `"3/2"`. `numtag` speaks the fraction first, for each language where `numtag.capabilities(lang)["fraction"]` is true. Otherwise a language with its own module uses its own fraction words, and every other language uses a generic fallback.

```python
from ovos_number_parser import pronounce_fraction

pronounce_fraction("3/2", "pt")   # "três meios"
```

```python
def pronounce_fraction(fraction_word: str, lang: str, scale: Optional[Scale] = None) -> str: ...
```

## License

This project is licensed under the Apache License 2.0.

---
**Read next:** [Dates & Time](date-parser.md)
**Related:** [Language Names](lang-parser.md) · [Colors](color-parser.md) · [Quebra Frases](quebra-frases.md)
