# Palavreado

<!-- agent-hint
covers: The Palavreado keyword intent parser, its library API, its OVOS pipeline plugins and their limits against Adapt.
source: OpenVoiceOS/palavreado:palavreado/__init__.py, OpenVoiceOS/palavreado:palavreado/builder.py, OpenVoiceOS/palavreado:palavreado/opm.py, OpenVoiceOS/palavreado:palavreado/hierarchical.py, OpenVoiceOS/palavreado:pyproject.toml, OpenVoiceOS/ovos-workshop:ovos_workshop/intents.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: adapt-pipeline.md
-->

!!! abstract "In a nutshell"
    Palavreado is an [intent](glossary.md) parser that decides what a user wants by looking for
    specific **keywords** in what they said. If the right words are present, the intent fires.
    It is a simple keyword matcher that can replace [Adapt](adapt-pipeline.md), with the limits
    that this page lists. See the [Glossary](glossary.md) for terms like *intent* and *entity*.

Palavreado is not in the default pipeline. Its stage IDs are `palavreado-high`,
`palavreado-medium` and `palavreado-low`.

To use it in place of Adapt, copy the
[default `intents.pipeline` list](pipelines-overview.md#customizing-the-pipeline) into your
configuration. Replace `ovos-adapt-pipeline-plugin-high` with `palavreado-high`. Replace
`ovos-adapt-pipeline-plugin-medium` with `palavreado-medium`.

*A keyword-based intent parser. An alternative to [Adapt](adapt-pipeline.md).*

[`palavreado`](https://github.com/OpenVoiceOS/palavreado) matches utterances against named intents built from **required** and **optional** keyword slots. Each slot holds a list of vocabulary words. If the required words are present in the utterance, the intent fires. An `autoregex` variant enables **keyword extraction**, pulling out a value like an item name, using [simplematch](https://github.com/tfeldmann/simplematch)-style templates.

## Install

!!! warning "Alpha channel only"
    This page describes the prerelease package. Without `--pre`, pip installs release 0.2.0,
    which has no pipeline plugin. In that release an intent can also fire when only some of its
    required slots match. Install from the prerelease channel:

    ```bash
    pip install -U --pre "palavreado>=1.7.8a1"          # the library
    pip install -U --pre "palavreado[ovos]>=1.7.8a1"    # with the dependencies of the pipeline plugins
    ```

## Usage

Intents are built with the fluent `IntentCreator` builder, then registered on the container:

```python
from palavreado import IntentContainer, IntentCreator
container = IntentContainer()
intent = (
    IntentCreator("greet")
    .require("hello", ["hello", "hi"])
    .optionally("name", ["john", "mary"])
)
container.add_intent(intent)
result = container.calc_intent("hello there")
print(result["name"])                # greet
print(result["conf"])                # confidence score
print(result["keywords"])            # {'hello': ['hello']} - matched keyword slots
print(result["utterance"])           # 'hello there' - the original utterance
print(result["utterance_remainder"]) # 'there' - words not consumed by any slot
```

An intent only fires when **every required slot** has at least one keyword match. Optional slots
add to the result when present, but they are not required to fire.

To extract a value from the utterance, use `require_autoregex()` or `optional_autoregex()` with
simplematch templates:

```python
intent = IntentCreator("buy").require_autoregex("item", ["buy {item}", "purchase {item}"])
container.add_intent(intent)
result = container.calc_intent("buy some milk")
print(result["keywords"]["item"])    # ['some milk']
```

The pipeline plugin does not use these two methods. A skill cannot register a template of this
type through it.

## In the OVOS pipeline

Installed as a pipeline plugin (`palavreado[ovos]`), Palavreado listens on the same `register_vocab` / `register_intent` bus events as [Adapt](adapt-pipeline.md). Your [`.voc` files](intents-adapt.md) keep working. See [Pipelines Overview](pipelines-overview.md) for how matchers are ordered and configured.

In the pipeline, the [session context](context.md) can also fill a keyword. This occurs when a
live context entry has the name of the keyword and a text value, and the utterance does not
contain the keyword.

An intent can also declare `requires_context` or `excludes_context`. These declarations block
the match when the context does not satisfy them.

!!! warning "Adapt compatibility gap: handler data"
    A skill handler receives the matched keywords in `message.data["keywords"]`, as a list for
    each keyword name. Adapt sets each keyword as a top-level key. With Palavreado,
    `message.data.get("Type")` returns `None`. Change such a handler before you use Palavreado:

    ```python
    values = message.data.get("keywords", {}).get("Type", [])
    ```

    With `ovos-workshop` 9.3.0a1 or a later version, the key is the name of the `.voc` file.
    In two cases the key also starts with the skill ID, where `_` replaces each character that
    is not a letter or a digit. One case is an `ovos-workshop` before 9.3.0a1. The other case,
    with `ovos-workshop` 9.3.10a1 or a later version, is an intent that names a keyword with no
    `.voc` file, such as a context keyword.

!!! warning "Regex entities do not work"
    Palavreado does not use the regular expressions from the `.rx` files of a skill. An
    utterance cannot fill a required regex entity, so that intent does not match. Palavreado
    also does not capture an optional regex entity. Keep [Adapt](adapt-pipeline.md) for a skill
    that uses [`.rx` files](intents-adapt.md#regular-expression-rx-files).

Like the other confidence-tier pipeline plugins, it fires at three thresholds:

| Method | Fires when | Default threshold |
|---|---|---|
| `match_high` | `conf >= conf_high` | 0.65 |
| `match_medium` | `conf >= conf_med` | 0.45 |
| `match_low` | `conf >= conf_low` | 0.25 |

To tune these, set the keys in the `palavreado` block inside `intents` in `mycroft.conf`.
Palavreado skips an utterance that has `max_words` words or more. The default is 50.

```json
{
  "intents": {
    "palavreado": {
      "conf_high": 0.65,
      "conf_med": 0.45,
      "conf_low": 0.25,
      "max_words": 50
    }
  }
}
```

!!! warning "Adapt compatibility gap: `at_least_one` groups"
    Palavreado treats each member of an `at_least_one` (`one_of`) group as an optional keyword.
    It does not check that one member of the group matches. An intent with a required keyword
    can thus match with no member of the group. An intent that has `at_least_one` groups and no
    required keyword never matches. Change such a skill, or keep Adapt for it.

## Hierarchical variant

The package also installs the `ovos-palavreado-hierarchical-pipeline` plugin. It first uses the
keywords of each skill to select one skill. It then matches only the intents of that skill.

Its stage IDs are `ovos-palavreado-hierarchical-pipeline-high`,
`ovos-palavreado-hierarchical-pipeline-medium` and `ovos-palavreado-hierarchical-pipeline-low`.
It reads its settings from `intents.ovos-palavreado-hierarchical-pipeline`. When that block is
empty, it reads `intents.palavreado`.

This plugin has two more limits:

- It does not apply the excluded keywords of an intent.
- It cannot fill a keyword from the session context. When a context entry can fill a keyword of
  a registered intent, this plugin matches nothing.

## Bus topics

The plugin also handles these [OVOS-INTENT-4](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-4.md)
topics: `ovos.intent.register.keyword`, `ovos.entity.register`, `ovos.intent.deregister`,
`ovos.entity.deregister`, `ovos.skill.deregister`, `ovos.intent.enable` and
`ovos.intent.disable`.

It also answers three query topics:

| Query topic | Reply topic | Reply data |
|---|---|---|
| `intent.service.palavreado.get` (send `utterance`) | `intent.service.palavreado.reply` | `intent` |
| `intent.service.palavreado.manifest.get` | `intent.service.palavreado.manifest` | `intents` |
| `intent.service.palavreado.vocab.manifest.get` | `intent.service.palavreado.vocab.manifest` | `vocab` |

!!! tip "When to choose Palavreado"
    Use it as a lighter, simpler stand-in for Adapt when you want keyword matching without
    Adapt's full rule engine. For example-based (whole-sentence) matching, use
    [Padatious](padatious-pipeline.md) or [Nebulento](nebulento.md) instead.

---
**Read next:** [Padatious Pipeline](padatious-pipeline.md)
**Related:** [Nebulento](nebulento.md) · [Padacioso](padacioso.md) · [Adapt Pipeline](adapt-pipeline.md) · [Keyword Intents](intents-adapt.md)
