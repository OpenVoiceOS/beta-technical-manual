# Nebulento

<!-- agent-hint
covers: the Nebulento fuzzy intent parser, its library use, pipeline plugins, match strategies and config
source: OpenVoiceOS/nebulento:nebulento/opm.py, OpenVoiceOS/nebulento:nebulento/container.py, OpenVoiceOS/nebulento:nebulento/hierarchical.py, OpenVoiceOS/nebulento:nebulento/fuzz.py, OpenVoiceOS/nebulento:pyproject.toml, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/pipeline.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: pipelines-overview.md
-->

!!! abstract "In a nutshell"
    Nebulento is an [intent](glossary.md) parser that figures out what a user *meant* even when
    they make typos or phrase things a little differently. It matches by *fuzzy similarity*
    rather than exact words. Think of it as a more forgiving sibling of [Padatious](padatious-pipeline.md).
    You still give it example sentences, but it tolerates messy input, and with a token strategy
    also reordered words. It needs no training step and no model
    files. See the [Glossary](glossary.md) for terms like *intent* and *entity*.

Not in the default pipeline. To use it, add its stage IDs to `intents.pipeline`:
`ovos-nebulento-pipeline-plugin-high`, `ovos-nebulento-pipeline-plugin-medium` and
`ovos-nebulento-pipeline-plugin-low`. Put each one at the position where you want it to run. The
hierarchical plugin has the same three suffixes on `ovos-nebulento-hierarchical-pipeline-plugin`.
See [Building Your Pipeline](building-your-pipeline.md).

*A lightweight fuzzy-matching intent parser.*

[`nebulento`](https://github.com/OpenVoiceOS/nebulento) finds the closest matching intent by
comparing the utterance against all of an intent's training sentences using configurable fuzzy
similarity strategies (built on [rapidfuzz](https://github.com/maxbachmann/rapidfuzz)). It
handles spelling errors, contractions, and natural phrasing that exact-match parsers would miss.
A token strategy also handles word-order variation. It is best suited for **small-to-medium**
intent sets (dozens to hundreds of training sentences per intent).

## Install

```bash
pip install nebulento            # the library
```

!!! warning "Alpha channel only"
    This page describes the prerelease package. Without `--pre`, pip installs release 0.1.0,
    which does not have the hierarchical pipeline plugin. Install from the prerelease channel:

    ```bash
    pip install -U --pre "nebulento>=0.10.6a1"          # the library
    pip install -U --pre "nebulento[ovos]>=0.10.6a1"    # with the dependencies of the pipeline plugins
    ```

    The base package registers the pipeline entry points. The `ovos` extra adds the dependencies
    that the plugins need.

## Usage

```python
from nebulento import IntentContainer

container = IntentContainer()
container.add_intent("hello", ["hello", "hi there", "hey"])
container.add_intent("weather", ["what's the weather", "weather in {place}"])
container.add_entity("place", ["lisbon", "porto"])   # values that fill {place}

match = container.calc_intent("helo there")   # note the typo
print(match)   # best fuzzy match, with name, entities and a confidence score
```

## In the OVOS pipeline

Installed as a pipeline plugin (`nebulento[ovos]`), Nebulento listens on the **same
`padatious:register_intent` bus events as [Padatious](padatious-pipeline.md)**. Skills register
their `.intent` files in the same way. See
[Pipelines Overview](pipelines-overview.md) for how matchers are ordered and configured.

The plugin also reads the OVOS-INTENT-4 [bus events](bus-events.md) for template intents and
entities: `ovos.intent.register.template`, `ovos.entity.register`, and the deregister, enable and
disable events. A template or entity registration on these topics must carry `lang`. The plugin
ignores a registration without it. An `ovos.intent.disable` message turns the intent off for every
session, not only for the session that sends it.

!!! warning "Slots need an entity"
    Nebulento does not capture free text. It fills a slot such as `{place}` only with a value from
    an entity of the same name, or from a live [context](context.md) entry. The values come from a
    `.entity` file of the skill, or from `add_entity()` in the library. Without a context entry, a
    slot with no entity stays empty. A value that the entity does not list also stays empty.

    The flat plugin keeps one value list for each entity name in each language, shared by all
    skills. When two skills register the same name in the same language, only the first list
    counts. When one of the two skills unloads, the plugin removes that list. The hierarchical
    plugin keeps the lists of each skill apart.

A slot that an entity fills reaches the handler as a list, for example
`message.data["place"] == ["lisbon"]`. Padatious gives a string. A handler that runs with both
engines must accept both forms.

The package registers two `opm.pipeline` entry points: the flat `ovos-nebulento-pipeline-plugin`,
and a hierarchical variant, `ovos-nebulento-hierarchical-pipeline-plugin`. Use the flat plugin by
default. Switch to the hierarchical one when you have many skills with lexically distinct
vocabulary and want domain-scoped matching, or the `domain_threshold` off-topic gate.

A match strategy controls how Nebulento scores similarity. The default strategy is
`DAMERAU_LEVENSHTEIN_SIMILARITY`. It compares two sentences character by character. It tolerates
typos, but reordered words lower the score a lot.

For word-order variation, use
`TOKEN_SORT_RATIO` or `TOKEN_SET_RATIO`. Set `strategy` in the plugin config, or `fuzzy_strategy`
on an `IntentContainer`. The
[strategy list](https://github.com/OpenVoiceOS/nebulento/blob/dev/docs/strategies.md) in the
repository shows all strategies with a benchmark. In that benchmark, these two accept more
off-topic sentences than the default.

To gate an intent on [context](context.md), declare `requires_context` or `excludes_context` on
the intent. The plugin checks them against `session.intent_context`. It picks the best intent for
an utterance first. Then it checks the gate, the session blacklists and the disabled state. When
that intent fails a check, the plugin does not try the next best intent for that utterance.

!!! tip "When to choose Nebulento"
    Use it when users phrase things inconsistently or make typos (e.g. typed input, noisy STT),
    and your intent set is small enough that fuzzy comparison stays fast. For large intent sets
    or strict matching, prefer [Padatious](padatious-pipeline.md) (neural) or
    [Adapt](adapt-pipeline.md) (keyword).

## Configuration

[`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) reads the settings of each plugin from the
key of `intents` that has the name of its entry point. It does not pass an `intents.nebulento` or
`intents.nebulento_hierarchical` section to the plugins, so settings there have no effect.

```json
{
  "intents": {
    "ovos-nebulento-pipeline-plugin": {
      "strategy": "DAMERAU_LEVENSHTEIN_SIMILARITY",
      "conf_high": 0.95,
      "conf_med": 0.8,
      "conf_low": 0.5,
      "max_words": 50
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `strategy` | `DAMERAU_LEVENSHTEIN_SIMILARITY` | Name of the match strategy |
| `conf_high` | `0.95` | The `-high` stage accepts a score above this value |
| `conf_med` | `0.8` | The `-medium` stage accepts a score above this value |
| `conf_low` | `0.5` | The `-low` stage accepts a score above this value |
| `max_words` | `50` | The plugin skips an utterance with this number of words or more |
| `domain_threshold` | `0.0` (off) | Hierarchical plugin only: minimum score of the skill (domain) match |

The hierarchical plugin reads `intents.ovos-nebulento-hierarchical-pipeline-plugin`. Both plugins
keep intents for `lang` and for each of `secondary_langs`. They ignore a registration in another
language.

---
**Read next:** [Hierarchical KNN Pipeline](knn-pipeline.md)
**Related:** [Padatious Pipeline](padatious-pipeline.md) · [Padacioso](padacioso.md) · [Palavreado](palavreado.md) · [Debugging Intent Matching](debugging-intent-matching.md)
