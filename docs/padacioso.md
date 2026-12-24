# Padacioso

<!-- agent-hint
covers: The Padacioso template intent parser: install, IntentContainer, confidence scores, expansion budget, context and keyword gating, fuzzy mode and pipeline plugin config.
source: OpenVoiceOS/padacioso:padacioso/__init__.py, OpenVoiceOS/padacioso:padacioso/opm.py, OpenVoiceOS/padacioso:pyproject.toml, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/expansion.py, OpenVoiceOS/ovos-utils:ovos_utils/parse.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/pipeline.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: padatious-pipeline.md
-->

!!! abstract "In a nutshell"
    Padacioso is a simple tool that figures out what a user *meant*. It matches what they said against a list of example phrases you write by hand, like a phrasebook. Unlike its smarter sibling Padatious, it does no machine learning and needs no training. It checks the words literally, with some flexibility for optional words and fill-in-the-blank slots. It also pulls out useful pieces, called an "entity" (for example, the city name in "weather in Lisbon"). See the [Glossary](glossary.md) for terms like *intent* and *entity*.

Padacioso is not in the default pipeline. To use it, add one or more of its stage IDs to `intents.pipeline`:

- `ovos-padacioso-pipeline-plugin-high`
- `ovos-padacioso-pipeline-plugin-medium`
- `ovos-padacioso-pipeline-plugin-low`

A stage accepts a match only when the confidence is above its threshold (see [Pipeline config](#pipeline-config)). See the [pipeline overview](pipelines-overview.md) for the order of the stages.

*A lightweight, dead-simple intent parser*

Built on top of [simplematch](https://github.com/tfeldmann/simplematch), inspired by [Padaos](https://github.com/MycroftAI/padaos).

Padacioso matches an utterance against example sentences using plain string templates. It needs no training and no model files. It is the pure-Python sibling of Padatious. Padatious learns from examples, but Padacioso matches them literally, with a few placeholder syntaxes. Each call to `calc_intent` returns the best match as `{"name", "entities", "conf"}`, or `name: None` when nothing matches.

## Install

`ovos-core` installs Padacioso as a dependency of `ovos-workshop`. To use the library alone:

```bash
pip install padacioso
```

!!! warning "Alpha channel only"
    The stable release of Padacioso is 1.0.0, and parts of this page do not apply to it. It has no `require_keywords`, no `max_expansions`, no `{type:name}` slots (its typed form is `{name:type}`) and no OVOS template grammar check. Its pipeline plugin does not read context gates. In 1.0.0, the `workers` key sets the maximum number of processes that match intents in parallel. Also, a template with a wildcard has a fixed penalty of `0.15`. To get the behaviour that this page describes, install a prerelease:

    ```bash
    pip install -U --pre "padacioso>=2.5.4a1"
    ```

    The stable `ovos-workshop` requires a Padacioso version below 2.0.0. Do not install this prerelease beside it.

## Example

```python
from padacioso import IntentContainer

container = IntentContainer()

# plain samples
container.add_intent('hello', ['hello', 'hi', 'how are you', "what's up"])

# "optionally" syntax — [word] is optional
container.add_intent('hello world', ["hello [world]"])

# "one_of" syntax — any of the alternatives
container.add_intent('greeting', ["(hi|hey|hello)"])

# entity extraction with {placeholders}
container.add_intent('search', [
    'search for {query} on {engine}', 'using {engine} (search|look) for {query}',
    'find {query} (with|using) {engine}'
])
container.add_entity('engine', ['abc', 'xyz'])
container.calc_intent('find cats using xyz')
# {'name': 'search', 'entities': {'query': 'cats', 'engine': 'xyz'}, 'conf': 0.96}
# wildcards — * matches anything; the name is the registered intent name
container.add_intent('say', ["say *"])
container.calc_intent('say something, whatever')
# {'name': 'say', 'entities': {}, 'conf': 0.85}
```

Both `padacioso.IntentContainer.add_intent()`, called directly as above, and the OVOS
pipeline's `.intent`-file path share the same `ovos-spec-tools` slot-name validator, which
enforces the OVOS grammar (`{lowercase_with_underscores}`). A slot name outside that grammar,
such as `{Number}`, fails with `MalformedTemplate`.

The two paths handle that failure differently. Calling `add_intent()` directly
propagates the exception — it crashes. The pipeline plugin catches it per sample instead:
the malformed line is skipped with a `LOG.warning`, and registration only fails outright if
every sample in the file was malformed.

A typed slot is written `{type:name}`, with the type first. The expansion removes the type, and
the match binds the value under the name:

```python
container.add_intent('timer', ['set timer {number:amount}'])
container.calc_intent('set timer 5')
# {'entities': {'amount': '5'}, 'conf': 0.96, 'name': 'timer'}
```

A direct `IntentContainer` does not check the type, so the slot takes any text. The pipeline
plugin reads the typed-slot map of the utterance (`typed_slots`). When the map lists values of
the slot's type, the slot must share a word with one of them. The plugin then binds the slot to
that value. When the map lists no value of that type, the slot takes any text.

A wildcard (`*`) carries a confidence penalty proportional to how much of the template it
covers: `0.05 + 0.20 × (wildcard tokens / total tokens)`, so any wildcard costs between
`0.05` and `0.25`. For example, `"say *"` is one wildcard out of two tokens, dropping the
score from `1.0` to `0.85`. Entity placeholders like `{number}` are not wildcards and carry
no wildcard penalty. An entity whose name was never registered with `add_entity` still
matches, at a small `0.04` penalty (e.g. `0.96`). A registered entity whose parsed value is
not among the registered samples is penalized `0.1`.

!!! warning "Bracket and alternation expansion has one budget per intent"
    Each `add_intent()` call expands every line (`(a|b|c)` alternatives and `[optional]`
    words). All lines of one intent share one budget of 50000 samples. Padacioso drops no sample
    while the intent total is within the budget, whatever the size of each line. `add_entity()`
    applies the same budget to entity values.

    When the total is over the budget, a line that fits in its share keeps all its samples. The
    lines that overflow share the remainder. Padacioso logs a warning and keeps a deterministic,
    uniformly sampled subset of each overflowing line, so a dropped phrasing can stay unmatched.
    To prevent this, reduce the number of combinations in the intent. A direct container also
    accepts `IntentContainer(max_expansions=...)`. The pipeline plugin has no config key for
    this value.

## Context and keyword gating

In OVOS, declare context gates on the intent handler with the `requires_context` and
`excludes_context` arguments of `@intent_handler`. The pipeline plugin reads them from the
registration and checks them against `Session.intent_context` for each utterance. It also fills
a slot that the utterance leaves empty from a live context entry. See [Context](context.md).

A direct `IntentContainer` has its own context gates and keyword filters. The pipeline plugin
does not use these context methods:

- `set_context(intent_name, context_name, context_val=None)` / `require_context(intent_name, context_name)`: only consider the intent when the given context is active. `unset_context` / `unrequire_context` reverse them.
- `exclude_context(intent_name, context_name)`: suppress the intent while a context is active (`unexclude_context` reverses it).
- `exclude_keywords(intent_name, samples)`: drop the intent from matching when the query contains any of the given keywords.
- `require_keywords(intent_name, samples)`: drop the intent from matching when the query contains none of the given keywords. The pipeline plugin fills it from the intent's `.required` file.

These let a container activate or hide intents based on conversational state without rebuilding it.

!!! tip "When to choose Padacioso"
    Use it when you want Padatious-style example-based matching with entity extraction, but
    without a training step or model files. It suits tests, tiny scripts, or resource-constrained
    devices. Padacioso also has an optional built-in fuzzy mode. `IntentContainer(fuzz=True)`
    turns it on, and so does the `fuzz` key of the pipeline plugin. The fuzzy mode runs for an
    intent only when no template of that intent matches exactly. It tries variants of each
    template: one word replaced by a wildcard, or extra words before or after the template.
    Every other word of the template must match as written, so it does not tolerate errors in
    two words of a template. The confidence of a fuzzy match depends on a `difflib` similarity
    ratio. For a dedicated fuzzy parser, use [Nebulento](nebulento.md). For keyword-only
    matching, use [Palavreado](palavreado.md). For the full neural version, use
    [Padatious](padatious-pipeline.md).

## Pipeline config

Beyond the standalone library, the same package ships an intent-pipeline plugin:

| Entry point (`opm.pipeline`) | Class |
|---|---|
| `ovos-padacioso-pipeline-plugin` | `padacioso.opm:PadaciosoPipeline` |

Configure it under `intents.ovos-padacioso-pipeline-plugin`:

```json
{"intents": {"ovos-padacioso-pipeline-plugin": {"conf_high": 0.95}}}
```

| Key | Default | Description |
|-----|---------|-------------|
| `conf_high` | `0.95` | Threshold for the high-confidence stage. |
| `conf_med` | `0.8` | Threshold for the medium-confidence stage. |
| `conf_low` | `0.5` | Threshold for the low-confidence stage. |
| `workers` | `4` | The plugin accepts this key, but it has no effect. Matching is sequential. |
| `fuzz` | unset | Fuzzy-matching setting passed through to `IntentContainer`. |

The pipeline plugin does not match an utterance of 50 words or more. No config key changes this limit.

---

*Source code: [OpenVoiceOS/padacioso](https://github.com/OpenVoiceOS/padacioso).*

---
**Read next:** [Nebulento](nebulento.md)
**Related:** [Adapt Pipeline](adapt-pipeline.md) · [Padatious Pipeline](padatious-pipeline.md) · [Palavreado](palavreado.md)
