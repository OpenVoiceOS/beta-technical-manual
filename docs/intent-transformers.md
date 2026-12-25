# Intent Transformers
<!-- agent-hint
covers: The intent transformer chain, the two plugins of the `plugins` extra, their configuration and how to write a transformer.
source: OpenVoiceOS/ovos-core:ovos_core/transformers.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/transformer_services.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/transformers.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/intents.py, OpenVoiceOS/kw-template-matcher:kw_template_matcher/opm.py, TigreGotico/ahocorasick-ner:ahocorasick_ner/opm.py, TigreGotico/ahocorasick-ner:ahocorasick_ner/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: transformer-plugins.md
-->

!!! abstract "In a nutshell"
    Once the assistant has figured out *what you want* (your "intent," for example, "set a timer"), these plugins can add extra detail or tidy up that request before the matching feature actually runs. It gives you a chance to fill in or pull out the specifics, like spotting names, places, or numbers in what you said, in one shared place instead of repeating that work everywhere. See [Transformer Plugins](transformer-plugins.md) and the [Glossary](glossary.md) for unfamiliar terms.

??? info "📐 Formal specification"
    Intent transformers are the **`intent` chain** of **[OVOS-TRANSFORM-1: Transformer Plugins](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md) §3.4** (a formal [architecture spec](architecture-specs.md)). The spec's post-match, pre-dispatch injection point receives the `Match` a pipeline plugin produced ([OVOS-PIPELINE-1 §4.1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md): `skill_id`, `intent_name`, `slots`; the `slots` map's shape is in turn defined by [OVOS-INTENT-3](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-3.md)). It may **enrich `Match.slots`**. This is the canonical home for slot and entity injection. It **MUST NOT** change `Match.skill_id` or `Match.intent_name`, since that would re-route the handler. An orchestrator treats such a change as a shape violation and discards it. `ovos-plugin-manager` detects the change only on a new object (see the [checklist](#checklist-before-you-publish)). **Ordering:** the spec runs the chain by **ascending** `priority`, so `priority` 1 runs **first**. A prerelease `ovos-core` follows the spec. The stable `ovos-core` 2.1.1 runs the highest value first. A chain authored for the opposite, descending, convention is the exact inverse of a conformant one. Renumber such a chain before you use a prerelease `ovos-core`, or it runs backwards.

**Intent Transformers** are a pluggable mechanism in OVOS that allow you to enrich or transform intent data **after** an intent is matched by an engine ([Padatious](padatious-pipeline.md), [Adapt](adapt-pipeline.md), etc.), but **before** it is passed to the skill handler.

This is useful for:

* Named Entity Recognition (NER)


* Keyword extraction


* Slot filling


* Contextual enrichment

Each transformer subclasses `IntentTransformer` (`ovos_plugin_manager.templates.transformers`), registers under the `opm.transformer.intent` entry-point group, and operates on the `IntentHandlerMatch` object returned by the matching pipeline. They are loaded and chained by `IntentTransformersService` in `ovos-core` (`ovos_core/transformers.py`).

Transformers run in sequence, in the order of their `priority` values, and each one sees and may build on the output of the previous one. A prerelease `ovos-core` runs the lowest value first, per OVOS-TRANSFORM-1 §4. The stable `ovos-core` 2.1.1 runs the highest value first. An intent transformer lets you implement entity logic once instead of in every skill.

!!! warning "Alpha channel only"
    The ascending order, the [`order` list](#configuration) and the identity check need a prerelease `ovos-core`.
    The stable `ovos-core` release (2.1.1) runs the highest `priority` first, so a transformer with `priority` 1 runs last.
    It has no `order` list and no identity check.
    It does not pass a plugin its `intent_transformers` entry: the plugin reads the entry under its internal name.
    Its `IntentTransformersService` is a separate class. The shared `TransformersService` base needs a prerelease `ovos-plugin-manager`.

---

## Default Transformers

`ovos-core[plugins]` installs these two plugins; a bare `ovos-core` does not. Each one only *runs* when its plugin name is listed under `intent_transformers` in the configuration. The default configuration of `ovos-config` lists both:

| Plugin name (config key)        | PyPI package                | Description                                                                                         | Priority | License | Maturity |
|---------------------------------|-----------------------------| -------------------------------------------------------------------------------------------------- | -------- | ------- | -------- |
| `ovos-keyword-template-matcher` | [`keyword-template-matcher`](https://github.com/OpenVoiceOS/kw-template-matcher) | Extracts values from `{placeholder}`-style intent templates                                        | 1        | MIT in `pyproject.toml`, no LICENSE file ([see licensing](license.md)) | Alpha |
| `ovos-ahocorasick-ner-plugin`   | [`ahocorasick-ner`](https://github.com/TigreGotico/ahocorasick-ner) | Performs NER using Aho-Corasick keyword matching on the entities that skills register | 5        | Apache-2.0 | Alpha |

A transformer is loaded only if its plugin name appears under `intent_transformers`. Set `"active": false` to skip it. Do not delete the entry from your own `mycroft.conf` to disable a plugin. Your file is merged over the default, so the default entry stays. (Note: in stable `ovos-core` 2.1.1, `ahocorasick-ner` runs before `keyword-template-matcher`, since the highest `priority` runs first. A prerelease `ovos-core` runs them in the opposite order.)

--8<-- "snippets/maturity-disclaimer.md"

---

## Configuration

To enable or disable specific transformers, modify your `mycroft.conf`:

```jsonc
"intent_transformers": {
  "ovos-keyword-template-matcher": {
    "active": true
  },
  "ovos-ahocorasick-ner-plugin": {
    "active": false
  }
}

```

Use the plugin's **entry-point name** (the left column above) as the key under
`intent_transformers`. `IntentTransformersService` (`ovos-core`, in
`ovos_core/transformers.py`) is what loads intent transformers specifically. It shares
its `TransformersService` base and `load_plugins()` gating mechanism with the sibling
loaders other repos use for their own transformer chains, `ovos-audio`'s
`DialogTransformersService`/`TTSTransformersService`, `ovos-dinkum-listener`'s
`AudioTransformersService`, and so on, but each of those is its own service instance for
its own chain. `IntentTransformersService` itself is intent-chain-specific to
`ovos-core`. Every one of these services checks the entry-point name against its own
config section to decide whether to load a plugin, and passes it back as that plugin's
own `config`. Loading is opt-in. A transformer whose entry-point name is absent from its
config section, and from the `order` list of that section, is never loaded, no matter what
it calls itself internally.

With a prerelease `ovos-core` only, an `order` list of plugin names in the `intent_transformers`
section replaces the priorities. The plugins run in the listed order. A plugin in the list is loaded even
without its own entry, but `"active": false` still skips it. A loaded plugin that is not in
the list does not run.

```json
{
  "intent_transformers": {
    "order": ["ovos-ahocorasick-ner-plugin", "ovos-keyword-template-matcher"]
  }
}
```

`ovos-keyword-template-matcher` registers itself under the shorter name
`keyword-templates` (`super().__init__("keyword-templates", 1, config)`). That
internal name only matters when the plugin is instantiated with no config passed
in, or an empty dict. The deployer-facing config key is the entry-point name.


---

## How It Works

### Example Workflow

1. An utterance matches an intent via Padatious, Adapt, or another engine, producing an `IntentHandlerMatch`.


2. The `IntentService` passes that match to `IntentTransformersService.transform(match)`.


3. Each loaded transformer plugin runs its `transform()` method in `priority` order or in the `order` list, each receiving the match returned by the previous one.


4. Extracted entities are injected into the intent's `match_data`.


5. The updated `match_data` is passed to the skill via the `Message` object.

!!! warning "Alpha channel only"
    `ovos-core` checks the [required slots](intents-padatious.md#required-slots) of an intent before this chain runs.
    Thus a transformer cannot supply a required slot.
    The stable `ovos-core` release has no required-slot check.

### Skill Access

Entities that transformers add are available to your skill in the `message.data` dictionary. The key depends on the plugin:

- `ovos-keyword-template-matcher` uses the slot name from the template, for example `location`.
- `ovos-ahocorasick-ner-plugin` uses the registered entity name. For a `.entity` file, `ovos-workshop` registers `<skill_id>:<file name>`, without the `.entity` extension.

```python
# slot {location} from an intent template
location = message.data.get("location")
# entry from person.entity, found by the Aho-Corasick plugin
person = message.data.get(f"{self.skill_id}:person")
```

!!! warning "Alpha channel only"
    The `<skill_id>:<file name>` name and the automatic registration of `.entity` files need a prerelease `ovos-workshop`.
    With a stable `ovos-workshop` release, the skill must call `register_entity_file()`.
    The registered name, and thus the key, is `<skill_id>:<file name>_<MD5 hash>`.

---

## Default Plugins

### `ovos-ahocorasick-ner-plugin`

This plugin builds a per-skill Aho-Corasick automaton using keywords explicitly provided by the developer via registered entities.

> ❗ It will **only match keywords that the skill developer has accounted for**

It does **not** use external data or extract entities generically.

For a skill, the entries come from its [`.entity` files](intents-padatious.md#specific-entities). `ovos-workshop` registers them on the `padatious:register_entity` topic. The plugin does not listen to `ovos.entity.register`. For each matched intent, it searches the utterance for the entries of the skill that owns the intent.

Limits:

- An entry shorter than 5 characters never matches. The plugin has no setting for this length.
- The match ignores letter case and matches whole words only. Where entries overlap, the longest one wins.
- If two matches have the same entity name, only the last one stays.

---

### `ovos-keyword-template-matcher`

This plugin parses registered intent templates like:

```text
what's the weather in {location}

```

It uses the template structure to extract `{location}` directly from the utterance.

If the user says "what's the weather in Tokyo", the plugin will populate:

```python
match_data = {
  "location": "Tokyo"
}

```

The plugin uses only the templates that were registered for the matched intent. It fills a slot only when the engine left it empty. A value that the engine set stays. Keyword (Adapt) intents have no templates, so the plugin adds nothing to them.

!!! warning "Alpha channel only"
    The rule that keeps the engine value needs a prerelease `keyword-template-matcher`.
    The stable release (0.1.1) replaces a value that the engine set.

The library behind the plugin is described in [Core Libraries](core-libraries.md#kw-template-matcher).

---

## Writing Your Own Intent [Transformer](transformer-plugins.md)

Subclass `IntentTransformer` and implement `transform()`. The base class is not ABC-enforced, so a
subclass that omits it instantiates and registers fine — the base method just returns the intent
unchanged, a silent no-op rather than a crash. Add a unit test that asserts your override actually
runs. The method receives and must return an `IntentHandlerMatch`. Mutate its `match_data` in
place and return it. Register under the `opm.transformer.intent` entry-point group.
[Transformer Plugin Development](transformer-plugin-development.md) covers the other transformer types.

```python
from ovos_plugin_manager.templates.transformers import IntentTransformer
from ovos_plugin_manager.templates.pipeline import IntentHandlerMatch

class MyCustomTransformer(IntentTransformer):
    def __init__(self, config=None):
        super().__init__("my-transformer", priority=10, config=config)

    def transform(self, intent: IntentHandlerMatch) -> IntentHandlerMatch:
        # enrich the matched intent, e.g. inject extracted entities
        intent.match_data["my_entity"] = "value"
        return intent

```

The default `priority` is 50. Pick a priority that puts your transformer before or after the
entity extractors you depend on or feed (`ovos-keyword-template-matcher` has priority 1,
`ovos-ahocorasick-ner-plugin` has priority 5).

!!! warning "Alpha channel only"
    With a prerelease `ovos-core`, a lower `priority` runs earlier in the chain. The stable
    release (2.1.1) runs the highest `priority` first.

A full `pyproject.toml` for a standalone plugin package:

```toml
[project]
name = "ovos-intent-transformer-mycustom"
version = "0.1.0"
dependencies = ["ovos-plugin-manager"]

[project.entry-points."opm.transformer.intent"]
my-transformer = "my_module:MyCustomTransformer"
```

An `opm.transformer.intent.config` group is also available, for a dict of config
metadata an installer or GUI can read. It is optional; add it once the plugin has
settings worth advertising.

Like other transformer types, intent transformers get the messagebus attached (`bind(bus)`) when loaded, so `self.bus` is available inside `transform()`.

### Test it without OVOS

`IntentTransformer` subclasses are plain classes, so a unit test needs no bus. Pass an
explicit `config` though: when it is omitted, the base `__init__` reads the plugin's section
from the `Configuration()` singleton, which touches the on-disk config layers:

```python
from my_module import MyCustomTransformer
from ovos_plugin_manager.templates.pipeline import IntentHandlerMatch

transformer = MyCustomTransformer(config={"active": True})  # an empty dict still reads the global config
match = IntentHandlerMatch(match_type="my_skill:intent", match_data={},
                           skill_id="my_skill", utterance="hello")
result = transformer.transform(match)
assert result.match_data["my_entity"] == "value"
```

### Verify discovery

After `pip install -e .`:

```python
from ovos_plugin_manager.intent_transformers import find_intent_transformer_plugins

print(find_intent_transformer_plugins())
# {'my-transformer': <class 'my_module.MyCustomTransformer'>}
```

### Checklist before you publish

1. `transform()` accepts and returns an `IntentHandlerMatch`. Never change `skill_id` or
   `match_type` (the code field that carries the spec's `intent_name`). The orchestrator
   discards a returned object whose `skill_id` or `match_type` differs from the input. It
   does not detect a change on the input object itself. There, a changed `match_type` re-routes the
   intent, and a changed `skill_id` marks the wrong skill as active.
2. `__init__` hardcodes the plugin `name` and forwards it, plus `priority` and
   `config`, to `super().__init__()`.
3. The entry-point group in `pyproject.toml` is `opm.transformer.intent`.
4. A unit test calls `transform()` directly, with no OVOS services running.
5. `find_intent_transformer_plugins()` discovers the installed plugin under the
   expected name.

---

*Source code: [OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core), [OpenVoiceOS/ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) (the chain runner), [OpenVoiceOS/kw-template-matcher](https://github.com/OpenVoiceOS/kw-template-matcher), [TigreGotico/ahocorasick-ner](https://github.com/TigreGotico/ahocorasick-ner).*

---
**Read next:** [Dialog Transformers](dialog-transformers.md)
**Related:** [Utterance Transformers](utterance-transformers.md) · [Adapt Pipeline](adapt-pipeline.md) · [Padatious Pipeline](padatious-pipeline.md)
