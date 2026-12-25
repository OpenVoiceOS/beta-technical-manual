# OVOS Number Parser

<!-- agent-hint
covers: The public functions of ovos-number-parser, their routes to numtag, unicode-rbnf and the writer modules, and the direct numtag calls.
source: OpenVoiceOS/ovos-number-parser:ovos_number_parser/__init__.py, OpenVoiceOS/ovos-number-parser:ovos_number_parser/numtag_readers.py, OpenVoiceOS/ovos-number-parser:ovos_number_parser/numtag_writers.py, TigreGotico/numtag:numtag/writer.py, TigreGotico/numtag:numtag/convert.py, TigreGotico/numtag:numtag/tagger.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: date-parser.md
-->

!!! abstract "In a nutshell"
    Computers store numbers as digits (`123`), but people say them as words ("one hundred and twenty-three"). The words differ in every language. This library is the translator between the two: it can read a number out loud for the assistant to speak, or pick a number out of something you said ("set a timer for twenty-five minutes") and turn it back into digits. It also understands fractions and ordinals like "third". See the [Glossary](glossary.md) for unfamiliar terms.

`ovos-number-parser` converts numbers between digits and spoken words across many languages. It speaks a number aloud (`123` → "one hundred and twenty-three"), pulls a number out of free text ("I have twenty apples" → `20`), and detects fractions and ordinals.

**What you get in 30 seconds:**

```python
from ovos_number_parser import pronounce_number, extract_number

pronounce_number(123, "en")            # "one hundred and twenty-three"
extract_number("I have twenty apples", "en")   # 20
```

Every function takes an explicit `lang` (a BCP-47 code such as `"en"` or `"pt-br"`). There is no global default language. The readers `numbers_to_digits`, `extract_number`, `extract_number_spans`, `is_fractional` and `is_ordinal` go through the `numtag` library for the languages in `NUMTAG_LANGS`, a fixed set in `ovos_number_parser/numtag_readers.py`. A tag with a region counts as its language, and a close tag also counts, such as `no` for `nb` or `gsw` for `de`. `numtag` can read a language that is not in this set, such as `lv` or `sw`. For a language that is not in the set, `extract_number`, `extract_number_spans` and `is_fractional` raise `NotImplementedError`, and `numbers_to_digits` returns the text unchanged.

The writers `pronounce_number` and `pronounce_ordinal` use a module of `ovos-number-parser` for `an`, `ar`, `kab`, `mwl` and `nl`. They use `numtag` for a fixed set of languages, `NUMTAG_WRITERS` in `ovos_number_parser/numtag_writers.py`. Every other language uses [unicode-rbnf](https://github.com/rhasspy/unicode-rbnf), also a language that `numtag` can speak, such as `eo`, `ja` or `sr`.

## Call numtag directly

For your own code, call [`numtag`](https://github.com/TigreGotico/numtag) directly. It is the library that reads numbers for `ovos-number-parser`, and it also writes them.

!!! warning "Alpha channel only"
    `numtag` has only prereleases. Install it with the `--pre` flag.

```bash
pip install -U --pre numtag
```

```python
import numtag

numtag.spell(123, "en")[0].text                                        # "one hundred and twenty-three"
numtag.spell(5, "en", form=numtag.SpokenForm.ORDINAL)[0].text          # "fifth"
numtag.tag_numbers("I have twenty apples", "en")[0].value              # "20"
numtag.numbers_to_digits("set a timer for twenty five minutes", "en")  # "set a timer for 25 minutes"
```

The `numtag` calls differ from the `ovos-number-parser` functions:

- `tag_numbers` returns a list of mentions, and takes the place of `extract_number` and `extract_number_spans`. Each mention has `char_span`, `text`, `value` (the exact value as a string, such as `"20"`, `"-2.5"` or `"1/3"`) and `kind`. `mention.number` gives the `int` or `float`.
- `tag_numbers` also returns ordinals. To drop them, check `kind`.
- To test for one fraction or one ordinal, check that `char_span` covers the whole text. Then compare `kind` with `numtag.Kind.FRACTION` or `numtag.Kind.ORDINAL`.

The `numtag` writer and `numbers_to_digits` differ too:

- `spell` also speaks a fraction string such as `"3/2"`.
- `spell` has no unicode-rbnf fallback. It raises `ValueError` for a language or a value that it cannot write.
- `numtag.numbers_to_digits` raises `UnsupportedLanguageError` for a language that it does not read.

## Features

- **Pronounce Numbers:** Converts numerical values to their spoken forms (`pronounce_number`).


- **Pronounce Ordinals:** Converts numbers to their ordinal forms (`pronounce_ordinal`).


- **Pronounce Fractions:** Speaks a fraction string such as `"3/2"` (`pronounce_fraction`). `numtag` speaks the fraction first, for each language where `numtag.capabilities(lang)["fraction"]` is true, except `kab`. Otherwise `an` and `mwl` use their own fraction words, and every other language uses a generic fallback.


- **Extract Numbers:** Extracts a number from text (`extract_number`), or every number with its character offsets (`extract_number_spans`).


- **Words to Digits:** Rewrites spelled-out numbers in a sentence as digits (`numbers_to_digits`).


- **Detect Fractions:** Identifies exact fractional expressions (`is_fractional`).


- **Detect Ordinals:** Checks if a text input is an ordinal number (`is_ordinal`).

## Supported Languages

The leader languages are `pt-PT`, `pt-BR`, `es-CO`, `fr-FR`, `it-IT`, `de-DE`, `nl-NL`, `da-DK`, `kab`, `hi-IN`, `bn-IN` and `mwr`. The library reads numbers, and speaks numbers and ordinals, in each of them. The [support table](https://github.com/OpenVoiceOS/ovos-number-parser/blob/dev/docs/languages.md#support-table) lists every language that the library reads, and what the library does for it.

The readers and most writers go through [numtag](https://github.com/TigreGotico/numtag). These commands print the language sets of the installed packages. The first two sets hold language codes, so `pt-BR` counts as `pt`:

```bash
python -c "from ovos_number_parser.numtag_readers import NUMTAG_LANGS; print(' '.join(sorted(NUMTAG_LANGS)))"        # read
python -c "from ovos_number_parser.numtag_writers import NUMTAG_WRITERS; print(' '.join(sorted(NUMTAG_WRITERS)))"    # numbers and ordinals spoken by numtag
python -c "import numtag as n; print(' '.join(sorted(l for l in n.writer_languages() if l != 'kab' and n.capabilities(l)['fraction'])))"  # fractions spoken by numtag
```

`an`, `ar`, `kab`, `mwl` and `nl` have their own writer module in `ovos-number-parser` (`ovos_number_parser/numbers_<lang>.py`). These modules speak the numbers in place of `numtag`.

`pronounce_number` also speaks the Arabic varieties `acw`, `aeb`, `afb`, `apc`, `arq`, `ars`, `ary` and `arz` in their colloquial forms. For example, `pronounce_number(21, "ary")` gives `"واحد وعشرين"`, and `pronounce_number(21, "ar")` gives `"واحد وعشرون"`. See [`docs/languages.md`](https://github.com/OpenVoiceOS/ovos-number-parser/blob/dev/docs/languages.md) in the repo for the full per-language matrix.

### If your language is not listed

`pronounce_number` and `pronounce_ordinal` fall back to [unicode-rbnf](https://github.com/rhasspy/unicode-rbnf)
for a language that has no module and is not in `NUMTAG_WRITERS`, so those two functions usually still work.

`extract_number`, `extract_number_spans` and `is_fractional` have no fallback: a language that is not in `NUMTAG_LANGS` raises
`NotImplementedError`. `numbers_to_digits` never raises; it returns the text of a language that is not in `NUMTAG_LANGS`
unchanged. See the [support table](https://github.com/OpenVoiceOS/ovos-number-parser/blob/dev/docs/languages.md#support-table)
for the full list. To add a language, read [Adding a New Language](lang-support.md#adding-a-new-language).

!!! note
    The Romance languages with their own module share a common `NumberVocabulary` engine for pronunciation. Extraction goes through `numtag` for every language in `NUMTAG_LANGS`.

## Installation

To install OVOS Number Parser, use:

```bash
pip install -U --pre ovos-number-parser
```

!!! warning "Alpha channel only"
    The `--pre` flag selects the prerelease, which this page describes. The stable release of
    `ovos-number-parser` does not have `extract_number_spans` or `NumberSpan`, and it does not use `numtag`.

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
        digits (DigitPronunciation): Digit-reading style (e.g. read digit-by-digit). Honored by an, mwl, bg, ca, es, gl, hr, id, ms, pt, ro, sk, sl and uk.
        gender (GrammaticalGender): Grammatical gender for languages that inflect numbers. None gives the language's own form: feminine in Hebrew, neuter in Greek, masculine elsewhere.
        scale (Scale): Preferred way to select short/long scale; resolved to an effective
            scale for every language whose backend takes one.

    Returns:
        str: The pronounced number.

    Raises:
        NotImplementedError: if the language has neither an implementation nor a unicode-rbnf fallback.
    """

```

> `digits` (`DigitPronunciation`, from `ovos_number_parser.util`) affects `an` and `mwl`, which share the `NumberVocabulary` engine, and the `numtag` writers that take a digit style. Other languages ignore it. `gender` (`GrammaticalGender`, same module) reaches these and the other languages whose number words inflect for gender, such as `cs`, `de`, `pl`, `ru`, `he` and `ar`. `scale` (`Scale`, same module) selects the short or long scale in the backends that take one. A backend that takes no scale ignores it.

> `pronounce_number` also accepts a Python `complex` value and speaks it in rectangular `a+bi` form, e.g. `pronounce_number(complex(3, 2), "en")` → `"three plus two i"`. The number itself is composed from the per-language cardinal pronunciation. Only the "plus"/"minus"/"i" connectives are language-specific (English used as the default).

**Example Usage:**

```python
from ovos_number_parser import pronounce_number

# Example
result = pronounce_number(123, "en")
print(result)  # "one hundred and twenty-three"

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

`an`, `ar`, `kab`, `mwl` and `nl` speak the ordinal through their own module. The languages in `NUMTAG_WRITERS`, `en`, `az`, `fr` and `ru` included, speak it through `numtag`. Every other language uses unicode-rbnf.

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

`extract_number_spans` returns every number in the text as a `NumberSpan` with `start`, `end`, `surface` and `value`. The result has no ordinals unless `ordinals=True`.

```python
def extract_number_spans(text: str, lang: str, short_scale: Optional[bool] = None,  # DEPRECATED
                         ordinals: bool = False, scale: Optional[Scale] = None) -> List[NumberSpan]: ...
```

```python
from ovos_number_parser import extract_number_spans

extract_number_spans("two hundred and five apples and 3.5 pears", "en")
# [NumberSpan(start=0, end=20, surface='two hundred and five', value=205),
#  NumberSpan(start=32, end=35, surface='3.5', value=3.5)]
```

### Check for Fractional Numbers

Check whether the whole text is one fraction. To find a fraction inside a sentence, use `extract_number_spans`.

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

Check whether the whole text is one ordinal. `is_ordinal("the third", "en")` is `False`.

```python
def is_ordinal(input_str: str, lang: str) -> Union[bool, float]:
    """
    Check if the text is an ordinal number.

    Args:
        input_str (str): The string to check if ordinal.
        lang (str): A BCP-47 language code.

    Returns:
        bool or int: False if not an ordinal, otherwise the ordinal as an int.
    """

```

**Example Usage:**

```python
from ovos_number_parser import is_ordinal

# Example
result = is_ordinal("third", "en")
print(result)  # 3

```

> `is_ordinal` reads through `numtag` for the languages in `NUMTAG_LANGS`. For another language, it looks up the word in a table of the ordinals that `pronounce_ordinal` speaks for 1 to 100 and the round scale values, and returns `False` when the word is not there.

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

`scale` (`Scale.LONG` / `Scale.SHORT`, from `ovos_number_parser.util`) only matters for languages that distinguish short/long scale (e.g. `pt`/`mwl`). `numbers_to_digits` reads through `numtag` for every language in `NUMTAG_LANGS`. It returns the text of any other language unchanged, and it never raises.

A number written in Western digits stays as written, and ordinals stay in words. In German, a clock time with a point gets a colon ("13.30 Uhr" is "13:30 Uhr"). A fraction becomes its decimal value ("one third" is "0.3333333333333333"). Portuguese keeps the fraction words ("dois e meio" is "2 e meio"). French, Galician and Mirandese keep the word for half an hour.

!!! note
    Kabyle (`kab`) has two coexisting numeral systems: the pan-Amazigh cardinals up to ten (`yiwen`, `sin`, ... `mraw`), and loan-word counting above ten (Arabic-derived, e.g. `waḥed u ɛecrin` = 21). `pronounce_number` speaks the pan-Amazigh words up to ten and the loan words above ten. Extraction reads both systems.

    `pronounce_number` speaks `kab` from 0 to 9999 only. A larger number raises `OverflowError`, and a negative or non-integer number raises `ValueError`. Extraction also reads larger scale words (`amelyun` is 1000000) and fraction words (`azgen` is 0.5).

### Pronounce a Fraction

Speak a fraction string such as `"3/2"`. `numtag` speaks the fraction first, for each language where `numtag.capabilities(lang)["fraction"]` is true, except `kab`. Otherwise `an` and `mwl` use their own fraction words, and every other language uses a generic fallback.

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
