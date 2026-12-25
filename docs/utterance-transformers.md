# Utterance Transformers

<!-- agent-hint
covers: the utterance transformer chain, its configuration, the utterance plugins and how to write one
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/transformer_services.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/transformers.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/text_transformers.py, OpenVoiceOS/ovos-core:ovos_core/transformers.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-utterance-normalizer:ovos_utterance_normalizer/__init__.py, OpenVoiceOS/ovos-utterance-corrections-plugin:ovos_utterance_corrections_transformer/__init__.py, OpenVoiceOS/ovos-utterance-plugin-cancel:ovos_utterance_plugin_cancel/__init__.py, OpenVoiceOS/ovos-bidirectional-translation-plugin:ovos_bidirectional_translation_plugin/__init__.py, OpenVoiceOS/ovos-transcription-validator-plugin:ovos_transcription_validator/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: transformer-plugins.md
-->

!!! abstract "In a nutshell"
    An "utterance" is simply the text of what you said, once the assistant has transcribed your speech into words. These plugins get to fix and tidy that text *before* the assistant tries to understand it — for example correcting misheard words, smoothing out the phrasing, or handling more than one language — so it matches your request more reliably. See [Transformer Plugins](transformer-plugins.md) and the [Glossary](glossary.md) for unfamiliar terms.

??? info "📐 Formal specification"
    Utterance transformers are the **`utterance` chain** of **[OVOS-TRANSFORM-1 — Transformer Plugins](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md) §3.2** (a formal [architecture spec](architecture-specs.md)). The spec's post-STT, pre-intent injection point receives the **non-empty list of candidate transcriptions** (`utterances[0]` is the primary candidate, later indices are n-best alternatives), an optional `lang`, and the full `Message.context`; it returns a possibly rewritten list plus mutated `lang`/context. Returning an empty list signals "no plausible transcription"; returning empty **with** `canceled: true` + `cancel_reason` invokes utterance cancellation (§3.2, §8). **Ordering:** the spec runs the chain by **ascending** `priority` (lowest first). A prerelease `ovos-core` follows the spec. The stable `ovos-core` 2.1.1 runs the highest value first.

**Utterance Transformers** in OpenVoiceOS (OVOS) are plugins that process and modify user utterances immediately after speech-to-text ([STT](stt-plugins.md)) conversion but before intent recognition. They serve to enhance the accuracy and flexibility of the assistant by correcting errors, normalizing input, and handling multilingual scenarios.

---

## How They Work

1. **Speech Recognition**: The user's spoken input is transcribed into text by the STT engine.


2. **Transformation Phase**: The transcribed text passes through any active utterance transformers.


3. **Intent Recognition**: The transformed text is then processed by the intent recognition system to determine the appropriate response.

This sequence ensures that any necessary preprocessing is applied to the user's input, improving the reliability of intent matching.

Utterance transformers register under the `opm.transformer.text` entry-point group and subclass `UtteranceTransformer` from `ovos_plugin_manager.templates.transformers` ([ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager)). The first stable release of `ovos-plugin-manager` that searches this group is 2.1.0. Versions 1.0.3 and earlier search only the older group `neon.plugin.text`, and the stable channel has version 0.9. Version 2.1.0 and later versions search the two groups. [ovos-core](https://github.com/OpenVoiceOS/ovos-core) loads and chains them with `UtteranceTransformersService`.

---

## Configuration

A transformer loads only if its plugin name is in the `utterance_transformers` section of the merged configuration. An empty `{}` is enough. The [default configuration](https://github.com/OpenVoiceOS/ovos-config/blob/dev/ovos_config/mycroft.conf) already lists `ovos-utterance-normalizer` and `ovos-utterance-corrections-plugin`. Each of them loads when its package is installed. To disable one, set `"active": false` in its entry in your `mycroft.conf`.

!!! warning "Alpha channel only"
    The prerelease default also lists `ovos-utterance-cancel-plugin`. On a testing install, add that entry yourself. A stable install does not load the prerelease of this plugin, also with the entry.

When several are active they run in the order of their `priority` values, each operating on the output of the previous. The stable `ovos-core` 2.1.1 runs the highest value first, and a prerelease runs the lowest value first. With a prerelease only, an optional `"order"` list of plugin names in the same section overrides priority ordering entirely: plugins listed there run in that exact order (and are enabled even without their own config entry), while any loaded plugin absent from the list is not run.

!!! warning "Alpha channel only"
    Only the prerelease channel runs the chain in ascending `priority` order and reads the `order` list. A stable or testing install runs the chain in descending order, so a higher number runs first.

```jsonc
"utterance_transformers": {
  "plugin_name": {
    // plugin-specific configuration
  }
}

```

Replace `"plugin_name"` with the identifier of the desired plugin and provide any necessary configuration parameters.

---

## Available Utterance [Transformer](transformer-plugins.md) Plugins

### **OVOS Utterance Normalizer Plugin**

* **Purpose**: Gives the intent engines more candidate utterances. For each utterance it makes one with the contractions expanded, one as received, and one normalized, with number words written as digits. It removes punctuation from the start and the end of each candidate, and removes duplicates.


* **Example**:


    * Input: `["turn the volume to fifty"]`


    * Output: `["turn the volume to fifty", "turn the volume to 50"]`


* Number words change only in some languages. The stable release changes them in Azerbaijani, Catalan, English, German, Portuguese, Russian and Ukrainian. The [configuration page](https://github.com/OpenVoiceOS/ovos-utterance-normalizer/blob/dev/docs/configuration.md) lists the settings.

    !!! warning "Alpha channel only"
        The prerelease reads numbers in a [different, longer list of languages](https://github.com/OpenVoiceOS/ovos-utterance-normalizer/blob/dev/docs/languages.md). It does not change Azerbaijani number words.


* **Installation**:

```bash
pip install ovos-utterance-normalizer

```

* **Configuration**:

```jsonc
"utterance_transformers": {
  "ovos-utterance-normalizer": {}
}

```

* **Source**: [GitHub Repository](https://github.com/OpenVoiceOS/ovos-utterance-normalizer)

---

### **OVOS Utterance Corrections Plugin**

* **Purpose**: Applies the replacements that you write, to correct text that the speech engine often gets wrong. The plugin ships no corrections.


* **Features**: write each file as a JSON object of `"heard": "meant"` pairs in `~/.local/share/mycroft/`.


    * `corrections.json`: whole utterances, with fuzzy match. After a match, the plugin applies no other rule.


    * `regex_corrections.json`: regular expression and replacement.


    * `word_corrections.json`: whole words.


    The plugin reads the files when it loads, so restart `ovos-core` after a change.


* **Example**, with `{"shalter": "schalter"}` in `word_corrections.json`:


    * Input: `"shalter is a switch"`


    * Output: `"schalter is a switch"`


* **Installation**:

```bash
pip install ovos-utterance-corrections-plugin

```

* **Configuration**:

```jsonc
"utterance_transformers": {
  // this entry loads the plugin
  "ovos-utterance-corrections-plugin": {},
  // the plugin reads its settings from this entry
  "ovos-utterance-corrections": {
    "thresh": 0.85,
    "ignore_case": true
  }
}

```

The plugin name and the name of the settings entry are different. `thresh` is the minimum similarity (0 to 1) for a match in `corrections.json`. `ignore_case` applies to the regex and word rules. A log warning can say that `ovos-utterance-corrections` is not installed. The warning has no effect on the plugin.

* **Source**: [GitHub Repository](https://github.com/OpenVoiceOS/ovos-utterance-corrections-plugin)

---

### **OVOS Utterance Cancel Plugin**

* **Purpose**: Detects phrases indicating the user wishes to cancel or ignore the current command and prevents further processing.


* **Example**:


    * Input: `"Hey Mycroft, can you tell me the... umm... oh, nevermind that"`


    * Output: *The utterance is discarded and no skill runs. `ovos-core` plays the cancel sound (`sounds.cancel`, default `snd/cancel.mp3`) and emits `ovos.utterance.cancelled`.*


* The cancel phrase must be at the end of the utterance. The [`cancel.voc` files](https://github.com/OpenVoiceOS/ovos-utterance-plugin-cancel/tree/dev/ovos_utterance_plugin_cancel/locale) list the phrases.


* **Installation**:

```bash
pip install -U --pre ovos-utterance-plugin-cancel

```

!!! warning "Alpha channel only"
    Install this plugin with `--pre`. The stable release registers its entry point in the group `ovos.utterance.transformer`. The plugin manager does not search that group, so the stable release does not load. The prerelease does not cancel an utterance that starts with a phrase from its `cancel.blacklist` file, such as "say" or "define".

* **Configuration** (the installed package is `ovos-utterance-plugin-cancel`, but its registered plugin name is `ovos-utterance-cancel-plugin`):

```jsonc
"utterance_transformers": {
  "ovos-utterance-cancel-plugin": {}
}

```

* **Source**: [GitHub Repository](https://github.com/OpenVoiceOS/ovos-utterance-plugin-cancel)

---

### **OVOS Bidirectional Translation Plugin**

* **Purpose**: Translates the user's input to the assistant's primary language when the system does not handle the user's language. It reads the session language, and detects the language of the text only with `verify_lang`.


* **Features**:


    * Translation to the primary language, with optional language detection


    * Optional translation of responses back to the user's language


* **Example**:


    * Input: `"¿Cuál es el clima hoy?"` (Spanish)


    * Output: `"What is the weather today?"` (translated to English for processing)


* **Installation**:

```bash
pip install -U --pre ovos-bidirectional-translation-plugin

```

* **Configuration** (the utterance half registers under the entry-point name `ovos-utterance-translation-plugin`):

```jsonc
"utterance_transformers": {
    "ovos-utterance-translation-plugin": {
      "verify_lang": true
    }
}

```

This block alone does not make an English-only skill answer. The plugin also needs a language detection plugin and a translation plugin. Reply translation needs `ovos-dialog-translation-plugin` in `dialog_transformers`. [Bidirectional Translation](bidirectional-translation.md#set-it-up) has the full configuration.

* **Source**: [GitHub Repository](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin)

---

### **OVOS Transcription Validator Plugin**

* **Purpose**: Uses an OpenAI-compatible LLM to judge whether an STT transcription is a
  plausible utterance at all, filtering out garbled or nonsensical speech-to-text output
  before it reaches intent matching.

!!! note
    This plugin makes a network call per utterance (to the configured LLM endpoint), so
    it trades latency for robustness against noisy STT.

Without an `api_url` setting, the plugin sends each transcription to the public server `https://llama.smartgic.io/v1` (model `qwen2.5:7b`). Set `api_url` to your own server to keep the text on your network.

`mode` is `ignore` (default: drop the utterance) or `reprompt` (ask the user to say it again). `ovos-core` treats a rejected utterance as cancelled, so it plays the cancel sound. `error_sound` (default `false`) adds an error sound in `ignore` mode. If the request fails, the utterance passes unchanged. The [README](https://github.com/OpenVoiceOS/ovos-transcription-validator-plugin#configuration) describes more settings. Put them in the `ovos-transcription-validator` entry, as shown below.

!!! warning "Alpha channel only"
    The spoken question of `reprompt` and the sound of `error_sound` work only on a prerelease install. A stable or testing install does not connect utterance transformers to the messagebus. There, the plugin cancels the utterance in the two modes, and the user hears only the cancel sound.

* **Installation**:

```bash
pip install ovos-transcription-validator-plugin

```

* **Configuration**:

```jsonc
"utterance_transformers": {
  // this entry loads the plugin
  "ovos-transcription-validator-plugin": {},
  // the plugin reads its settings from this entry
  "ovos-transcription-validator": {
    "api_url": "https://llm.example.com/v1",
    "api_key": "YOUR_KEY",
    "model": "qwen2.5:7b"
  }
}

```

The plugin name and the name of the settings entry are different. The plugin does not read its settings from the `ovos-transcription-validator-plugin` entry. A log warning can say that `ovos-transcription-validator` is not installed. The warning has no effect on the plugin.

* **Source**: [GitHub Repository](https://github.com/OpenVoiceOS/ovos-transcription-validator-plugin)

---

## Writing your own Utterance Transformer

Subclass `UtteranceTransformer` (`ovos_plugin_manager.templates.transformers`) and
override its `transform(utterances, context=None) -> Tuple[List[str], dict]` method.
Register the class under the `opm.transformer.text` entry-point group.

**Create a Python Class**:

```python
from typing import List, Tuple, Optional, Dict, Any
from ovos_plugin_manager.templates.transformers import UtteranceTransformer

class MyCustomTransformer(UtteranceTransformer):
    def __init__(self, name: str = "my-custom-transformer", priority: int = 50,
                 config: Optional[Dict[str, Any]] = None):
        super().__init__(name, priority, config)

    def transform(self, utterances: List[str],
                  context: dict = None) -> Tuple[List[str], dict]:
        # utterances is a list of strings; return (utterances, extra_context)
        context = context or {}
        modified_utterances = [u.lower() for u in utterances]
        return modified_utterances, context

```

The base `UtteranceTransformer.__init__(self, name, priority=50, config=None)` requires `name`,
and the loader never supplies it: it inspects the constructor and calls
`plug(config=plugin_config)` where a `config` keyword is accepted, and `plug()` otherwise, in
which case the plugin reads its own section from `Configuration()`. Either way a plugin must
override `__init__` to supply its own `name`, as shown above, and must pass `name`, `priority`,
and `config` through to `super().__init__()` so the base class still sees them.

!!! warning "Alpha channel only"
    A stable or testing install calls `plug()` for every plugin, without a `config` argument.
    The plugin then reads the configuration section of its `name`.

Use the entry-point name as `name`, so that the plugin reads the same section that loads it.

The second return value is *additional* context that gets merged into the message context, not a
replacement for it.

To cancel the utterance, return `[], {"canceled": True, "cancel_reason": "<reason>", "cancel_word": "<word>"}`.
`ovos-core` then does not run the intent pipeline. A stable or testing install of `ovos-core`
needs the `cancel_word` string to complete the cancellation. If `transform()` raises an exception,
the chain logs a warning and continues.

!!! warning "Alpha channel only"
    A prerelease install stops the chain at a cancellation. It also ignores a pair
    whose second item is not a `dict`. A stable or testing install keeps the utterances of such a pair
    and ignores only the second item. All channels ignore a return value that is not a pair.

### Config-driven priority

The loader passes only the plugin's config block into `__init__`, not a separate `priority`
argument. To let a deployment override priority from `mycroft.conf` instead of the hard-coded
default, read it back out of `self.config` after calling `super().__init__()`:

```python
class MyCustomTransformer(UtteranceTransformer):
    def __init__(self, name: str = "my-custom-transformer", priority: int = 50,
                 config: Optional[Dict[str, Any]] = None):
        super().__init__(name, priority, config)
        self.priority = self.config.get("priority", self.priority)
```

```jsonc
"utterance_transformers": {
  "my-custom-transformer": {"priority": 10}
}
```

Without that explicit `self.config.get("priority", ...)` line, a `"priority"` key in
`mycroft.conf` is inert — the loader does not read it back into `self.priority` on its own.
The default `priority` is 50. The run order depends on the `ovos-core` release, see
[Configuration](#configuration).

!!! note "Where `lang` fits"
    The spec box above describes the transform as receiving `utterances`, `lang`, and
    `Message.context`; in the installed `UtteranceTransformer.transform()` signature
    `lang` isn't a separate parameter — it travels inside the `context` dict (e.g.
    `context.get("lang")`), matching the class actually shipped in
    `ovos_plugin_manager.templates.transformers`.

**Register as a Plugin**. A full `pyproject.toml` for a standalone plugin package:

```toml
[project]
name = "ovos-utterance-transformer-mycustom"
version = "0.1.0"
dependencies = ["ovos-plugin-manager"]

[project.entry-points."opm.transformer.text"]
my-custom-transformer = "my_module:MyCustomTransformer"
```

An `opm.transformer.text.config` group is also available, for a dict of config
metadata an installer or GUI can read. It is optional; add it once the plugin has
settings worth advertising.

**Install and Configure**:
After installation, add your transformer to the `mycroft.conf`:

```jsonc
"utterance_transformers": {
 "my-custom-transformer": {}
}

```

### Test it without OVOS

`UtteranceTransformer` subclasses are plain classes, so a unit test needs no bus. Pass an
explicit `config` though: when it is omitted, the base `__init__` reads the plugin's section
from the `Configuration()` singleton, which touches the on-disk config layers:

```python
from my_module import MyCustomTransformer

transformer = MyCustomTransformer(config={"active": True})  # an empty dict still reads Configuration()
utterances, context = transformer.transform(["Hello World"])
assert utterances == ["hello world"]
```

### Verify discovery

After `pip install -e .`:

```python
from ovos_plugin_manager.text_transformers import find_utterance_transformer_plugins

print(find_utterance_transformer_plugins())
# {'my-custom-transformer': <class 'my_module.MyCustomTransformer'>}
```

### Checklist before you publish

1. `transform()` accepts `utterances: List[str]` and returns `(utterances, context)`.
2. `__init__` hardcodes the plugin `name` and forwards `name`, `priority`, `config` to
   `super().__init__()`.
3. The entry-point group in `pyproject.toml` is `opm.transformer.text`.
4. A unit test calls `transform()` directly, with no OVOS services running.
5. `find_utterance_transformer_plugins()` discovers the installed plugin under the
   expected name.

---
**Read next:** [Intent Transformers](intent-transformers.md)
**Related:** [Transformers Overview](transformer-plugins.md) · [Writing a Transformer Plugin](transformer-plugin-development.md) · [Language Selection](lang-selection.md) · [Bidirectional Translation](bidirectional-translation.md)
