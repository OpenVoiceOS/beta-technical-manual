# Dialog Transformers

<!-- agent-hint
covers: the dialog transformer chain, its configuration, the listed dialog plugins and how to write one
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/transformer_services.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/transformers.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-audio:ovos_audio/transformers.py, OpenVoiceOS/ovos-dialog-normalizer-plugin:ovos_dialog_normalizer_plugin/__init__.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/dialog_transformers.py, OpenVoiceOS/ovos-gguf-plugin:ovos_gguf_plugin/dialog_transformers.py, OpenVoiceOS/ovos-bidirectional-translation-plugin:ovos_bidirectional_translation_plugin/__init__.py, JarbasHiveMind/hivemind-core:hivemind_core/protocol.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: transformer-plugins.md
-->

!!! abstract "In a nutshell"
    These plugins give the assistant's written reply one last edit just before it's read aloud. Like a proofreader catching the text on its way out, they can adjust the tone, simplify the wording, or translate it. Because this happens in one shared place, it can change the speech of any skill without a change to that skill. See [Transformer Plugins](transformer-plugins.md) and the [Glossary](glossary.md) for unfamiliar terms.

??? info "📐 Formal specification"
    Dialog transformers are the **`dialog` chain** of **[OVOS-TRANSFORM-1 — Transformer Plugins](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md) §3.5** (a formal [architecture spec](architecture-specs.md)). The spec's post-skill, pre-TTS injection point receives the rendered dialog **string**, an optional `lang`, and the full `Message.context`. It may rewrite the string entirely (translate, persona, simplify, length-cap) and mutate `lang`/context. The spec names setting a `voice_id` context hint (for a downstream TTS transformer to act on) as a common case. Rewriting and translation belong here (against the text), not in the `tts` chain (against the audio). **Ordering:** the spec runs the chain by **ascending** `priority` (lowest first). A prerelease `ovos-audio` follows the spec. The stable `ovos-audio` 1.2.0 runs the highest value first.

**Dialog Transformers** in OpenVoiceOS (OVOS) are plugins that modify or enhance text responses just before they are sent to the [Text-to-Speech](tts-plugins.md) ([TTS](tts-plugins.md)) engine. This lets the assistant's speech adjust dynamically, such as altering tone, simplifying language, or translating content, without requiring changes to individual skills.

---

## How They Work

1. **Intent Handling**: After a user's utterance is processed and an intent is matched, the corresponding skill generates a textual response.


2. **Transformation Phase**: Before this response is vocalized, it passes through any active dialog transformers.


3. **TTS Output**: The transformed text is then sent to the TTS engine for audio synthesis.

Dialog transformers run inside the [`ovos-audio` service](audio-service.md) ([source](https://github.com/OpenVoiceOS/ovos-audio)). They run in the `speak` handling path, just before the text goes to the TTS engine. Each loaded transformer's `transform(dialog, context)` runs in turn and receives the output of the previous one. The `priority` value of each plugin sets the run order. In the stable `ovos-audio` 1.2.0, the plugin with the highest `priority` value runs first. In the prerelease, the plugin with the lowest value runs first (ascending order).

!!! warning "Alpha channel only"
    The ascending order and the `order` list need the prerelease `ovos-audio`. It uses the `DialogTransformersService` runner of [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager). The stable release, 1.2.0, does not read the `order` list.

Not all speech passes through the transformers:

- `ovos-audio` runs them only on a `speak` message that names a skill, in `data.meta.skill` or `context.skill_id`. Speech without a skill ID, for example from `ovos-speak`, stays unchanged.
- Speech from a [blacklisted skill](#configuration) stays unchanged.
- `ovos-audio` can render audio for a remote client, on the `ovos.utterance.speak.b64` (`speak:b64_audio`) message. This path [skips the dialog transformers](https://github.com/OpenVoiceOS/ovos-audio/issues/272).

!!! warning "Alpha channel only"
    A HiveMind server has its own dialog chain. The prerelease [`hivemind-core`](https://github.com/JarbasHiveMind/hivemind-core) applies the `dialog_transformers` section of its `server.json` to its own answers to HiveMind `QUERY` and `CASCADE` messages. The `mycroft.conf` section does not enable plugins in that chain. But a plugin with an empty entry in `server.json` reads its options from its `mycroft.conf` entry. See the [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/).

---

## Configuration

To enable dialog transformers, add them to your `mycroft.conf` file under the `dialog_transformers` section. With a prerelease `ovos-audio` only, an optional `"order"` list of plugin names in the same section replaces the priority order: the plugins in the list run in that exact order (and are enabled even without their own config entry), and a loaded plugin that is not in the list does not run. The stable 1.2.0 ignores this list.

```jsonc
"dialog_transformers": {
  "plugin_name": {
    // plugin-specific configuration
  }
}

```

Replace `"plugin_name"` with the identifier of the desired plugin and provide any necessary configuration parameters.

Set `"active": false` in the entry of a plugin to disable it. `ovos-audio` loads the transformers when it starts, so restart `ovos-audio` after you change this section.

Speech from a skill in `dialog_transformers.blacklisted_skills` is not transformed. The default list holds only `skill-ovos-icanhazdadjokes.openvoiceos`. The dad joke skill loads with the ID `ovos-skill-icanhazdadjokes.openvoiceos`, so the default list does not match it. A list of your own replaces the default. This key is not `skills.blacklisted_skills`, which stops skills from loading. This example keeps the jokes as written:

```jsonc
"dialog_transformers": {
  "blacklisted_skills": ["ovos-skill-icanhazdadjokes.openvoiceos"]
}

```

---

## Available Dialog [Transformer](transformer-plugins.md) Plugins

The normalizer and the translation plugin have a `priority` of 5. The OpenAI and GGUF plugins have a `priority` of 10. None of these four dialog transformers reads a `priority` key from its configuration.

!!! warning "Alpha channel only"
    With the ascending order, the normalizer runs before the OpenAI and GGUF rewriters. It does not read the text that they write. To normalize the final text, set the `order` list. It must name each plugin that you want to run:

    ```jsonc
    "dialog_transformers": {
      "order": ["ovos-dialog-transformer-openai-plugin", "ovos-dialog-normalizer-plugin"],
      "ovos-dialog-transformer-openai-plugin": {
        "key": "sk-...",
        "rewrite_prompt": "Explain like I'm five"
      }
    }
    ```

### **OVOS Dialog Normalizer Plugin**

* **Purpose**: Prepares text for TTS. It passes each dialog to [`text2spoken`](https://github.com/TigreGotico/text2spoken) in the session language, which reads numbers, dates, times, money, units, symbols and abbreviations as spoken words.


* **Multilingual coverage**: The languages and forms that `text2spoken` supports. The plugin has no language tables of its own.


* **Example**:


    * Input: `"Dr. Smith paid 5 €"`


    * Output: `"Doctor Smith paid five euros"`


* **Installation** (Python 3.11 or later):

```bash
pip install -U --pre ovos-dialog-normalizer-plugin

```

!!! warning "Alpha channel only"
    The behavior above needs the prerelease plugin. The stable release, 0.0.1, does not use `text2spoken`. It has its own small tables for contractions and titles, and it reads bare whole numbers.

* **Configuration**:

```jsonc
"dialog_transformers": {
  "ovos-dialog-normalizer-plugin": {}
}

```

* **Source**: [GitHub Repository](https://github.com/OpenVoiceOS/ovos-dialog-normalizer-plugin)

---

### **OVOS OpenAI Dialog Transformer Plugin**

* **Purpose**: Uses OpenAI's API to rewrite responses based on a specified persona or tone.


* **Example**:


    * Rewrite Prompt: `"Explain like I'm five"`


    * Input: `"Quantum mechanics is a branch of physics that describes the behavior of particles at the smallest scales."`


    * Output: `"Quantum mechanics helps us understand really tiny things."`


* **Installation**:

```bash
pip install -U --pre ovos-openai-plugin

```

!!! warning "Alpha channel only"
    The `model` key needs the prerelease plugin. The stable release, 2.0.6, has a different module that does not read this key.

* **Configuration**:

```jsonc
"dialog_transformers": {
    "ovos-dialog-transformer-openai-plugin": {
      "key": "sk-...",
      "rewrite_prompt": "Explain like I'm five"
    }
}

```

Without a prompt, the plugin returns the dialog unchanged. The prompt is `context["prompt"]` or, if that is empty, `rewrite_prompt`. These keys are optional:

- `api_url` defaults to `https://api.openai.com/v1`. Set it to use a local OpenAI-compatible server.
- `model` defaults to `gpt-4o-mini`.
- `system_prompt` replaces the default instruction, which asks for a rewrite in the voice of a different character.

See [OpenAI Plugin: dialog transformer](openai-plugin.md#dialog-transformer-opmtransformerdialog).

* **Source**: [GitHub Repository](https://github.com/OpenVoiceOS/ovos-openai-plugin)

---

### **OVOS GGUF Dialog Transformer Plugin**

* **Purpose**: Rewrites responses with a local GGUF model. The entry point is `ovos-dialog-transformer-gguf-plugin`. Without a `rewrite_prompt`, or a `context["prompt"]`, the dialog stays unchanged.

* **Installation**:

```bash
pip install -U --pre ovos-gguf-plugin

```

!!! warning "Alpha channel only"
    `ovos-gguf-plugin` has no stable release.

* **Configuration**: see [GGUF / Local LLM: dialog transformer](gguf-plugin.md#dialog-transformer-opmtransformerdialog).

* **Source**: [GitHub Repository](https://github.com/OpenVoiceOS/ovos-gguf-plugin)

---

### **OVOS Bidirectional Translation Plugin**

* **Purpose**: Translates responses to match the user's language, enabling multilingual interactions.


* **Features**:


    * Ships two cooperating plugins: an utterance transformer (`ovos-utterance-translation-plugin`, class `UtteranceTranslator`) that translates incoming user speech, and a dialog transformer (`ovos-dialog-translation-plugin`, class `DialogTranslator`) that translates the assistant's response back into the user's language.


    * Together they enable round-trip multilingual interactions.


* **Installation**:

```bash
pip install -U --pre ovos-bidirectional-translation-plugin

```

!!! warning "Alpha channel only"
    The round trip needs the prerelease plugin. The stable release, 0.1.2, [discards the translated utterance](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin/issues/6).

* **Configuration**: enable both halves. The utterance half goes under `utterance_transformers`:

```jsonc
"utterance_transformers": {
    "ovos-utterance-translation-plugin": {}
},
"dialog_transformers": {
    "ovos-dialog-translation-plugin": {}
}

```

The dialog half translates only after the utterance half marks the message context, or after an `ovos.language.output.force` message. The plugin also needs a language detection plugin and a translation plugin. See [Bidirectional Translation](bidirectional-translation.md) for the full setup.

* **Source**: [GitHub Repository](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin)

---

## Writing your own Dialog Transformer

Subclass `DialogTransformer` (`ovos_plugin_manager.templates.transformers`) and
override its `transform(dialog, context=None) -> Tuple[str, dict]` method. Register
the class under the `opm.transformer.dialog` entry-point group.

`transform()` has no `lang` argument. In `ovos-audio`, read the language from `context["session"]["lang"]`.

!!! warning "Alpha channel only"
    A plugin that translates the text must set `context["session"]["lang"]` to the language of its output and return that context. The prerelease `ovos-audio` then sets `data.lang` of the `speak` message to that language. The TTS engine [can still get the previous language](https://github.com/OpenVoiceOS/ovos-audio/issues/284).

**Create a Python Class**:

```python
from typing import Tuple
from ovos_plugin_manager.templates.transformers import DialogTransformer


class MyCustomTransformer(DialogTransformer):
    def __init__(self, name="my-custom-transformer", priority=10, config=None):
        super().__init__(name, priority, config)

    def transform(self, dialog: str, context: dict = None) -> Tuple[str, dict]:
        """
        Optionally transform passed dialog and/or return additional context
        :param dialog: str utterance to mutate before TTS
        :returns: tuple of (mutated dialog, context)
        """
        # Modify the dialog as needed
        modified_dialog = dialog.upper()
        return modified_dialog, context
```

The base `__init__` signature is `__init__(self, name, priority=50, config=None)`. When `config` is not passed, the base class auto-loads it from `mycroft.conf` under `dialog_transformers[name]`. The default `priority` is 50. The run order depends on
the `ovos-audio` release, see [How They Work](#how-they-work).

**Register as a Plugin**. A full `pyproject.toml` for a standalone plugin package:

```toml
[project]
name = "ovos-dialog-transformer-mycustom"
version = "0.1.0"
dependencies = ["ovos-plugin-manager"]

[project.entry-points."opm.transformer.dialog"]
"my-custom-transformer" = "my_module:MyCustomTransformer"
```

An `opm.transformer.dialog.config` group is also available, for a dict of config
metadata an installer or GUI can read. It is optional; add it once the plugin has
settings worth advertising.

**Install and Configure**:
After installation, add your transformer to the `mycroft.conf`:

```jsonc
"dialog_transformers": {
  "my-custom-transformer": {}
}

```

### Test it without OVOS

`DialogTransformer` subclasses are plain classes, so a unit test needs no bus. Pass an
explicit `config` though: when it is omitted, the base `__init__` reads the plugin's section
from the `Configuration()` singleton, which touches the on-disk config layers:

```python
from my_module import MyCustomTransformer

transformer = MyCustomTransformer(config={"active": True})  # an empty dict still reads Configuration()
dialog, context = transformer.transform("hello world")
assert dialog == "HELLO WORLD"
```

### Verify discovery

After `pip install -e .`:

```python
from ovos_plugin_manager.dialog_transformers import find_dialog_transformer_plugins

print(find_dialog_transformer_plugins())
# {'my-custom-transformer': <class 'my_module.MyCustomTransformer'>}
```

### Checklist before you publish

1. `transform()` accepts a `dialog: str` and returns `(dialog, context)`.
2. `__init__` hardcodes the plugin `name` and forwards `name`, `priority`, `config`
   to `super().__init__()`.
3. The entry-point group in `pyproject.toml` is `opm.transformer.dialog`.
4. A unit test calls `transform()` directly, with no OVOS services running.
5. `find_dialog_transformer_plugins()` discovers the installed plugin under the
   expected name.

---
**Read next:** [Audio Transformers](audio-transformers.md)
**Related:** [Intent Transformers](intent-transformers.md) · [Dialog & Statements](statements.md) · [SSML](ssml.md) · [Audio Service](audio-service.md) · [Transformer Plugin Development](transformer-plugin-development.md) · [Bidirectional Translation](bidirectional-translation.md) · [OpenAI Plugin](openai-plugin.md) · [LLM Transformers](llm-transformers.md)

