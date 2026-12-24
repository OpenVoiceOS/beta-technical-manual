# ovos-date-parser

<!-- agent-hint
covers: The ovos-date-parser readers and nice_* writers, their install and language support, and the direct chronologia calls.
source: OpenVoiceOS/ovos-date-parser:ovos_date_parser/__init__.py, OpenVoiceOS/ovos-date-parser:ovos_date_parser/common.py, OpenVoiceOS/ovos-date-parser:ovos_date_parser/duration.py, OpenVoiceOS/ovos-date-parser:ovos_date_parser/_delegate.py, TigreGotico/chronologia:chronologia/spoken.py, TigreGotico/chronologia:chronologia/extract/timespan.py, TigreGotico/chronologia:chronologia/extract/nseries.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: number-parser.md
-->

!!! abstract "In a nutshell"
    This is a helper that translates between everyday date and time phrases and the precise dates a computer understands. It works both ways. It can read "next Friday at 3pm" and pin down the exact moment, and it can turn an exact time back into natural words like "three o'clock". It handles many languages, which lets the assistant understand and speak dates the way you do. See the [Number parser](number-parser.md) for the same idea applied to numbers, or the [Glossary](glossary.md) for terms.

[`ovos-date-parser`](https://github.com/OpenVoiceOS/ovos-date-parser) is a multilingual library for turning human date/time phrases into Python objects (`extract_datetime`, `extract_duration`) and for turning `datetime`/`timedelta` objects back into natural spoken or written text (`nice_time`, `nice_date`, `nice_duration`, ...).

**What you get in 30 seconds:**

```python
from ovos_date_parser import extract_datetime, nice_time
from datetime import datetime

extract_datetime("remind me next friday at 3pm", lang="en")
# [datetime(...), 'remind me']    -> parsed datetime + leftover text

nice_time(datetime(2024, 1, 1, 15, 0), lang="en")   # "three o'clock"
```

The readers and writers take a BCP-47 language code in `lang`. Pass it in every call, because `nice_relative_time` and `nice_span` default to `en-us`. The readers `extract_datetime` and `extract_duration` go through the [`chronologia`](https://github.com/TigreGotico/chronologia) library for every language in the set `CHRONOLOGIA_LOCALES`. For a language outside that set, `extract_datetime` falls back to the [dateparser](https://dateparser.readthedocs.io/en/latest/) library, and `extract_duration` returns `(None, text)`. The `nice_*` writers are in `ovos-date-parser`. For some languages and shapes, such as clock times in English, Kabyle and Portuguese, a writer gets its text from `chronologia.spoken` (`ovos_date_parser/_delegate.py`). For a language with no writer, the writers raise `NotImplementedError`. The exceptions are `nice_day`, `nice_month` and `nice_weekday`, which return English, and `nice_duration` with `speech=False`, which returns digits.

`ovos-date-parser` also re-exports `extract_timespan` and `explain` from `chronologia`, the reckoning core (astronomical dates, calendars, eras, cycles).

## Call chronologia directly

For your own code, call `chronologia` directly. It is the library that reads dates and durations for `ovos-date-parser`, and it also writes them.

```bash
pip install -U --pre chronologia
```

!!! warning "Alpha channel only"
    The example imports `chronologia.spoken`, which the stable release of `chronologia` does not have. The prerelease needs Python 3.11 or newer.

```python
from datetime import datetime
from chronologia import extract_timespan, extract_duration
from chronologia.spoken import spoken_time

found = extract_timespan("meet me next friday at 3pm", "en", datetime(2024, 1, 1, 9, 0))
if found:
    print(found.span.start_datetime, found.remainder)

found = extract_duration("set a timer for 5 minutes", "en")
if found:
    print(found.duration, found.remainder)

print(spoken_time("en", 15, 0, clock="12h", style="phrase"))
```

- `extract_timespan` and `extract_duration` return `None` when they find nothing.
- `extract_timespan` returns a span of time, not one instant. The span has a time zone only when the phrase names one, such as "3pm UTC". The time zone of the anchor is dropped.
- `extract_timespan` raises `NotImplementedError` for a language with no locale data.
- `extract_duration` needs an `anchor` date to count months and years. Without one, it returns `None` for them.
- `chronologia.spoken` also has `spoken_date`, `spoken_year` and `spoken_duration`. A language with no writer raises `UnsupportedForm`.

## Features

- **Date and Time Extraction**: extract specific dates and times from natural language phrases in various languages.


- **Duration Parsing**: parse phrases that indicate a span of time, such as "two hours and fifteen minutes."


- **Friendly Time Formatting**: format time for human-friendly output, supporting both 12-hour and 24-hour formats.


- **Relative Time Descriptions**: say how far ahead a date is, as a count and a unit (for example, "twenty four hours" or "three days").


- **Multilingual Support**: extraction and formatting methods for multiple languages, such as Portuguese, Spanish,
  French, and German.

- **Spans**: `extract_datetime_spans` and `extract_duration_spans` return each expression with its character offsets.

## Installation

```bash
pip install -U --pre ovos-date-parser
```

!!! warning "Alpha channel only"
    This page describes the prerelease, which needs Python 3.11 or newer. The stable release has no `chronologia` readers, no `CHRONOLOGIA_LOCALES`, no `extract_datetime_spans` and no `extract_duration_spans`.

### Languages Supported

`ovos-date-parser` supports a wide array of languages, each with its own set of methods for handling natural language
time expressions. See the [Language Support Tables](lang-support-tables.md) for single languages and [Language Support](lang-support.md) to add one. See [Customizing Language Resources](lang-customization.md#customizing-number-date-and-language-name-parsers) to change what a parser does.

**Parse**

`extract_datetime` and `extract_duration` read every language in `CHRONOLOGIA_LOCALES` through `chronologia`. This command prints the set:

```bash
python -c "from ovos_date_parser import CHRONOLOGIA_LOCALES; print(' '.join(sorted(CHRONOLOGIA_LOCALES)))"
```

A reader first replaces the language of the tag with the closest locale of the set: `no` reads as `nb` and `deu` as `de`. For a language outside the set, `extract_datetime` uses [dateparser](https://dateparser.readthedocs.io/en/latest/), and `extract_duration` returns `(None, text)`.

**Format**

The `nice_*` writers support 40 languages. This command prints the set:

```bash
python -c "from ovos_date_parser.common import _WRITER_LANGS; print(' '.join(sorted(_WRITER_LANGS)))"
```

A tag goes to the closest writer language, so `pt-BR` uses the `pt` writer and `no` uses the `nb` writer. Most writers supply every `nice_*` function and `get_date_strings`. These languages are the exceptions:

| Language | Writer status |
|---|---|
| A tag with no close writer language, such as `bn-IN`, `fil`, `hi-IN` or `mwr` | No writer. Every `nice_*` function raises `NotImplementedError`, except `nice_day`, `nice_month`, `nice_weekday` and `nice_duration` with `speech=False`. |
| an, fy | `nice_duration` with `speech=True` and `nice_relative_time` raise `NotImplementedError`. `nice_duration` with `speech=False` returns the digit form. |
| id, ms | `nice_date`, `nice_date_time`, `nice_year` and `nice_span` raise `NotImplementedError`. `nice_day`, `nice_month` and `nice_weekday` return English names. |

The missing `an`, `fy`, `id` and `ms` writers are tracked in [issue #702](https://github.com/OpenVoiceOS/ovos-date-parser/issues/702).

`nice_relative_time` has one shared implementation. A language whose `date_words.json` has `relative_units` (only `eu`) uses one noun for every count.

### If your language is not listed

`extract_datetime` falls back to the [dateparser](https://dateparser.readthedocs.io/en/latest/)
library for a language outside `CHRONOLOGIA_LOCALES`, so it still returns a result rather
than raising. `extract_duration` returns `(None, text)` for such a language. The `nice_*` formatters (`nice_time`, `nice_date`, `nice_relative_time`, ...) raise
`NotImplementedError` for a language with no writer, with the exceptions in the table above.

## Usage

### Date and Time Extraction

Extract specific dates and times from a phrase. This function identifies date-related terms in natural language and
returns both the datetime object and any remaining text.

```python
from ovos_date_parser import extract_datetime

from datetime import datetime
from zoneinfo import ZoneInfo

anchor = datetime(2024, 1, 1, 9, 0, tzinfo=ZoneInfo("UTC"))
result = extract_datetime("Meet me next Friday at 3pm", lang="en", anchorDate=anchor)
print(result)
# [datetime.datetime(2024, 1, 5, 15, 0, tzinfo=zoneinfo.ZoneInfo(key='UTC')), 'Meet me']
```

!!! note
    `extract_datetime` returns a 2-item `list` or `tuple`, `(datetime, leftover_text)`. Both unpack the same way. The leftover text keeps the case that the user typed. When no date is found, the return value is `None`.

`anchorDate` is the instant that relative phrases start from. The default is the current time in the configured time zone. The `default_time` argument (a `datetime.time`) gives the time of day for a phrase that names a date and no time. The dateparser reading does not use `default_time`.

### Duration Extraction

Identify duration phrases in text and convert them into a `timedelta` object. This can parse common human-friendly
duration expressions like "30 minutes" or "two and a half hours."

```python
from ovos_date_parser import extract_duration

duration, remainder = extract_duration("It will take about 2 hours and 30 minutes", lang="en")
print(repr(duration))  # datetime.timedelta(seconds=9000)
print(remainder)       # It will take about

```

!!! note
    The remainder keeps the other words as the user typed them. Punctuation next to the
    duration phrase, or at the start or end of the text, is dropped. If you set
    `replace_token`, the other words keep their punctuation. A connective word ("and" in
    English, "y" in Spanish) can stay in the remainder. Clean up the remainder yourself
    before you display or re-parse it.

`extract_duration` also accepts two keyword-only arguments:

- **`resolution`** (`DurationResolution`, default `TIMEDELTA`): controls the return type. `TIMEDELTA` returns a `timedelta`. `RELATIVEDELTA` returns a `dateutil.relativedelta`. A length of a day or more is held in days, and a shorter length in its own unit ("two hours" gives `relativedelta(hours=+2)`). A month or a year counts as the days it has from the day of the call. A single-unit total such as `TOTAL_SECONDS`/`TOTAL_MINUTES` is returned as a `float`.
- **`replace_token`** (`str`, default `""`): the string each consumed duration phrase is replaced with in the remainder, marking where it was found instead of stripping it out.

```python
from ovos_date_parser import extract_duration
from ovos_date_parser.duration import DurationResolution

extract_duration("wait two weeks", lang="en",
                 resolution=DurationResolution.RELATIVEDELTA)
# (relativedelta(days=+14), 'wait')

extract_duration("wait two weeks", lang="en", replace_token="<d>")
# (datetime.timedelta(days=14), 'wait <d>')
```

### Find every expression with its offsets

`extract_datetime_spans` and `extract_duration_spans` return a list of `DateTimeSpan` or `DurationSpan` objects. Each object has `start`, `end`, `surface` and `value`. An expression with framing words also comes back as its core.

```python
from datetime import datetime
from zoneinfo import ZoneInfo
from ovos_date_parser import extract_datetime_spans, extract_duration_spans

anchor = datetime(2024, 1, 1, 9, 0, tzinfo=ZoneInfo("UTC"))
extract_duration_spans("wait two hours and thirty minutes", "en")
# [DurationSpan(start=5, end=33, surface='two hours and thirty minutes', value=datetime.timedelta(seconds=9000))]

extract_datetime_spans("next friday at 5 pm", "en", anchor_date=anchor)
# [DateTimeSpan(start=0, end=19, surface='next friday at 5 pm', value=datetime.datetime(2024, 1, 5, 17, 0, tzinfo=zoneinfo.ZoneInfo(key='UTC'))),
#  DateTimeSpan(start=5, end=19, surface='friday at 5 pm', value=datetime.datetime(2024, 1, 5, 17, 0, tzinfo=zoneinfo.ZoneInfo(key='UTC')))]
```

### Formatting Time

Generate a natural-sounding time format suitable for voice or display in different languages, allowing customization for
speech or written text.

```python
from ovos_date_parser import nice_time
from datetime import datetime

dt = datetime(2024, 1, 1, 15, 0)
formatted_time = nice_time(dt, lang="en", speech=True, use_24hour=False)
print(formatted_time)  # "three o'clock"

```

### Relative Time Descriptions

Create relative phrases for describing dates and times in relation to the current moment or a reference datetime.
When you omit `relative_to`, the reference is the current time in the configured time zone. `when` must then have a time zone too, or Python raises `TypeError`.

```python
from ovos_date_parser import nice_relative_time
from datetime import datetime, timedelta

anchor = datetime(2024, 1, 1, 9, 0)
relative_time = nice_relative_time(anchor + timedelta(days=1), anchor, lang="en")
print(relative_time)  # "twenty four hours"

```

> The generic implementation speaks the rounded difference as words, such as `"two hours"`, `"twenty four hours"`, or `"seven days"`, using `pronounce_number` internally (it does not produce words like "tomorrow"). All languages use this implementation. Basque (`eu`) differs only through the `relative_units` data of its `date_words.json`.

The function describes a future instant. A past instant, or a difference of less than one second, gives the word for the present moment, "`now`" in English. Some languages, German and Spanish among them, raise `KeyError` for this case ([issue #684](https://github.com/OpenVoiceOS/ovos-date-parser/issues/684)).

### Format a date for speech

Beyond `nice_time` and `nice_relative_time`, the library exports a family of
formatters that turn a `datetime` into speakable text:

```python
def nice_date(dt, lang, now=None, include_weekday=True): ...
def nice_date_time(dt, lang, now=None, use_24hour=False, ...): ...
def nice_day(dt, lang, date_format='DMY', include_month=True): ...
def nice_weekday(dt, lang): ...
def nice_month(dt, lang, date_format='MDY'): ...
def nice_year(dt, lang, bc=False, ad=False): ...
def nice_duration(duration, lang, ...): ...
def get_date_strings(dt, lang, date_format=None, time_format="full"): ...
```

`nice_date` speaks a full date (relative to `now` when given, e.g. "tomorrow");
`nice_date_time` appends the spoken time; `nice_duration` speaks a
`timedelta`/seconds value; `get_date_strings` returns a dict of display strings
(for GUIs) rather than speakable prose. The **Format** section above gives the
languages that each function supports.

`nice_span` labels a `DateSpan` at the width that it has, such as a day, a month or a year. Outside English it raises `NotImplementedError` for a decade, a century, a millennium or an era. The one exception is that Arabic and Hebrew name the decades from the 1920s to the 1990s.

The library also reads holidays and eras, and computes week, month and season ranges. See the [API reference](https://github.com/OpenVoiceOS/ovos-date-parser/blob/dev/docs/api.md) and the [calendar helpers](https://github.com/OpenVoiceOS/ovos-date-parser/blob/dev/docs/helpers.md).

---
**Read next:** [Colors](color-parser.md)
**Related:** [Numbers](number-parser.md) · [Language Names](lang-parser.md) · [Quebra Frases](quebra-frases.md)
