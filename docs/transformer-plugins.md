# Transformer Plugins

<!-- agent-hint
covers: the transformer stages, their config sections, their run order and the transformer plugin list
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/transformer_services.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/transformers.py, OpenVoiceOS/ovos-core:ovos_core/transformers.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-audio:ovos_audio/transformers.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-typed-slots-transformer:ovos_typed_slots_transformer/__init__.py, OpenVoiceOS/ovos-utterance-plugin-cancel:pyproject.toml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: transformer-plugin-development.md
-->

!!! abstract "In a nutshell"
    Your voice travels through the assistant: from raw sound, to written words, to a matched
    request, to the spoken reply. Transformer plugins are optional helpers that can tidy or tweak
    the information at each step. Think of them as filters on an assembly line. One might clean
    up background noise. Another might fix a misheard word before the system tries to understand
    it. They don't take over any step. They just polish what passes between steps. See the
    [Glossary](glossary.md) for related terms.

??? info "Formal specification"
    The transformer subsystem is specified by **[OVOS-TRANSFORM-1: Transformer Plugins](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md)** (one of the formal [architecture specs](architecture-specs.md)). It defines **six ordered chains**: `audio`, `utterance`, `metadata`, `intent`, `dialog`, `tts`. These run at fixed points in the utterance lifecycle. It also defines the per-type input/output contract for each, the per-session ordering and denylist overrides, and the utterance-cancellation signal. A transformer is identified by its `(type, transformer_id)` pair. Where this manual or the current code diverges from the spec, the spec is canonical.

    **Per-session overrides.** The runner services in [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) do not apply the per-session fields of §5. These fields include `utterance_transformers`, `blacklisted_utterance_transformers` and the matching fields of the other chains. A value that a session carries has no effect on a chain. Set the chain in `mycroft.conf`.

    **Ordering.** OVOS-TRANSFORM-1 §4 orders each chain by **ascending** `priority`. A lower number runs **earlier**, and the default is `50`. The prerelease channel follows this: a plugin with `priority=1` runs first, and later plugins see and may override its output. The stable release runs the highest value first. No `mycroft.conf` key selects descending order. `sort_ascending=False` is a deprecated constructor argument of the runner classes in `ovos_plugin_manager/transformer_services.py`, and the OVOS services do not pass it. To set a different run order with a prerelease, use the `order` list of the section.

Transformer plugins let you intercept and modify data as it flows through the transformer chain. Each type is a small class with a `transform()` method that runs at a fixed stage. Examples are turning raw audio into cleaner audio, fixing transcribed text before intent matching, enriching a matched intent, or post-processing speech before playback.

A transformer never *replaces* a stage. It sits between two stages and reshapes what passes through. Several plugins of the same type can be active at once. They run in sequence, in the order of their `priority` values, so each one builds on the output of the previous. The prerelease channel runs the lowest value first, and the stable release runs the highest value first.

!!! warning "Alpha channel only"
    This page describes the shared runners in `ovos_plugin_manager.transformer_services`.
    Only the prerelease channel has these runners, the `order` list and the
    [typed-slots stage](#7-typed-slots-transformers). A stable or testing install runs each
    chain in descending `priority` order: a higher number runs first.

!!! note "Synchronous contract: keep transformers fast"
    `transform()` (and `on_audio()`/`on_speech()`) are plain synchronous methods. The chain
    runner calls each one inline, in order, on the thread that owns the chain. A slow
    transformer blocks the owning service for its full duration. There is no background
    execution or timeout. This matters most for `AudioTransformer`, which sits on the
    real-time audio path. Keep its work fast, and offload anything heavy (model inference,
    network calls) to a background thread/process instead of doing it inside `transform()`.

    There is no async return path back into the chain. `transform()` is called inline and
    must return before the chain can proceed, so it cannot await a background job's result
    mid-chain. "Offload the heavy work" only helps if `transform()` can return
    cached/previous data immediately on each call, while the background thread/process
    updates that cache for the *next* call to pick up. The current call never blocks on
    the background job finishing.

## Transformer Types

All base classes live in `ovos_plugin_manager.templates.transformers` and share the same constructor: `__init__(self, name, priority=50, config=None)`, plus `bind(bus)` and `initialize()`. The runners call `bind(bus)` when they have a bus. They do not call `initialize()`, so do the setup in `__init__`. The loader (`TransformersService.load_plugins()` in `ovos_plugin_manager.transformer_services`) instantiates a plugin as `plug(config=plugin_config)` when its constructor takes `config` or `**kwargs`, and as `plug()` otherwise. It does not pass `name` or `priority`. A missing or empty config block makes the base class read `Configuration()`. Since the base class has no default for `name`, every plugin must override `__init__` to supply its own `name` (and usually a default `priority`). Each plugin must call `super().__init__(name, priority, config)` so the base class still gets them.

A `"priority"` key in a plugin's `mycroft.conf` block is not applied automatically. The plugin must read it back out of `self.config` itself if it wants deployments to override priority (see [Utterance Transformers: Config-driven priority](utterance-transformers.md#config-driven-priority)).

### Config shape (the six chained types)

Six of the seven sections below are *chains*: every loaded plugin runs, one after
another. The seventh, `typed_slots_transformers`, reads its section the same way
but runs only one plugin; see [Typed-slots transformers](#7-typed-slots-transformers)
for where it differs.

Every chain's `mycroft.conf` section follows the same rules (`TransformersService.load_plugins()` in `ovos_plugin_manager.transformer_services`):

- Each **key** in the section is an enabled plugin's entry-point name, except the two
  reserved keys `order` and `blacklisted_skills`, which are not plugin entries.
- `blacklisted_skills` applies to `dialog_transformers` only. The chain does not change
  dialog from a skill in this list. The default is
  `["skill-ovos-icanhazdadjokes.openvoiceos"]`. See
  [Dialog Transformers](dialog-transformers.md).
- A plugin block with `"active": false` is not loaded.
- An `"order"` key, if present, is a **list of plugin names** giving the run order
  explicitly. It wins over ascending-priority sorting; a loaded plugin absent from the
  list is not run. Plugins named in `order` are treated as enabled even with no config
  block of their own.

Two runtime behaviors from OVOS-TRANSFORM-1 apply in the shared service bases
(`transformer_services.py`):

- **Provenance stamping (§1.3), utterance and metadata chains only:** as each transformer
  runs, its name is appended to a list in the message context
  (`utterance_transformer_ids`, `metadata_transformer_ids`), so downstream consumers can
  see which plugins touched the data and in what order. The intent chain does not stamp
  provenance.
- **Wrong-shape rejection (§7), utterance, metadata, intent and typed-slots stages:** a
  transformer that returns the wrong shape or a non-dict context is logged with a warning,
  and its output is **discarded**. A chain continues with the previous output. An intent
  transformer that returns a new object with a different `match_type` or `skill_id` is
  discarded in the same way (§3.4). The runner does not detect a change on the input object
  itself, so do not change these two fields. If your transformer seems to have no effect,
  check the service log for a "returned wrong shape", "returned non-dict context" or
  "attempted to change intent identity" warning.

The audio, dialog and TTS runners do not check the shape of a return value. A value that
does not unpack into two items raises an error, and the log shows
`<name> transform exception`. These runners do not check that the second item is a
dictionary.

The default `mycroft.conf` enables these plugins:

- Utterance chain: `ovos-utterance-normalizer`, `ovos-utterance-cancel-plugin` and
  `ovos-utterance-corrections-plugin`.
- Intent chain: `ovos-keyword-template-matcher` and `ovos-ahocorasick-ner-plugin`.
- Typed slots:
  [`ovos-typed-slots-transformer`](https://github.com/OpenVoiceOS/ovos-typed-slots-transformer).

A plugin loads only when it is installed. Your configuration is merged with the default.
An `order` list must therefore name every plugin of the chain that you want to run.

```json
{
  "utterance_transformers": {
    "order": ["ovos-utterance-cancel-plugin", "ovos-utterance-normalizer", "ovos-utterance-corrections-plugin"],
    "ovos-utterance-cancel-plugin": {},
    "ovos-utterance-normalizer": {},
    "ovos-utterance-corrections-plugin": {}
  }
}
```

| Type | Stage | Base Class | Entry-point group |
|------|-------|------------|-------------------|
| **Audio** | Before STT | `AudioTransformer` | `opm.transformer.audio` |
| **Utterance** | After STT, before Intent | `UtteranceTransformer` | `opm.transformer.text` |
| **Metadata** | After Utterance, before Intent | `MetadataTransformer` | `opm.transformer.metadata` |
| **Intent** | After Intent match, before Skill | `IntentTransformer` | `opm.transformer.intent` |
| **Dialog** | Before TTS | `DialogTransformer` | `opm.transformer.dialog` |
| **TTS** | After TTS, before Playback | `TTSTransformer` | `opm.transformer.tts` |
| **Typed slots** | After Metadata, before the first matcher | `TypedSlotsTransformer` | `opm.transformer.typed_slots` |

`ovos-plugin-manager` also honors the deprecated Neon entry-point groups `neon.plugin.text`,
`neon.plugin.metadata` and `neon.plugin.audio` as aliases for `opm.transformer.text`,
`opm.transformer.metadata` and `opm.transformer.audio` (with a deprecation warning). There is
no such alias for the intent, dialog, TTS or typed-slots groups — a plugin registered only
under a legacy name for those four groups is not discovered.

The runner classes that load and chain these plugins live in `ovos-plugin-manager` (`ovos_plugin_manager.transformer_services`): `UtteranceTransformersService`, `MetadataTransformersService`, `IntentTransformersService`, `AudioTransformersService`, `DialogTransformersService`, `TTSTransformersService`. Each consumer imports the one it needs. [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) runs the utterance/metadata/intent chains, the listener runs the audio chain, and the audio/TTS stacks run the dialog/TTS chains. The typed-slots stage has its own runner, `TypedSlotsTransformersService` in `ovos_core.transformers`, because it selects rather than chains.

---

## 1. Audio Transformers
**Entry point:** `opm.transformer.audio`

Used to process or transform raw audio before it reaches the STT engine. Common use cases include noise reduction, volume normalization, or streaming language detection.

### Template

```python
from ovos_plugin_manager.templates.transformers import AudioTransformer

class MyAudioTransformer(AudioTransformer):
    def __init__(self, name="my-audio-transformer", priority=50, config=None):
        super().__init__(name, priority, config)

    def on_speech_end(self, audio_data):
        # The full utterance. The returned audio goes to transform()
        return audio_data

    def transform(self, audio_data):
        # Final transformation and optional context injection
        return audio_data, {"extra_metadata": "value"}

```

The return value of `on_audio()`, `on_hotword()` and `on_speech()` stays in the plugin. Each
hook receives the raw microphone chunk. The returned chunk goes only into the plugin's own
buffer (`noise_feed`, `hotword_feed` or `speech_feed`). To change the audio that STT reads,
return the changed audio from `on_speech_end()` or `transform()`. These two receive the full
utterance, and each plugin receives the output of the previous plugin. A streaming STT plugin
transcribes the audio that it received during recording, so this change does not reach it.
See [Audio Transformers](audio-transformers.md) for details.

---

## 2. Utterance Transformers
**Entry point:** `opm.transformer.text`

Used to modify the transcribed text (utterances) before they are sent to the intent service. Common use cases include spelling correction, filtering, or expansion. See [Utterance Transformers](utterance-transformers.md) for details.

### Template

```python
from ovos_plugin_manager.templates.transformers import UtteranceTransformer

class MyUtteranceTransformer(UtteranceTransformer):
    def __init__(self, name="my-utterance-transformer", priority=50, config=None):
        super().__init__(name, priority, config)

    def transform(self, utterances, context=None):
        # utterances is a list of strings
        transformed = [u.upper() for u in utterances]
        return transformed, context or {}

```

---

## 3. Metadata Transformers
**Entry point:** `opm.transformer.metadata`

Used to inject or modify metadata in the message context. This runs after utterance transformers but before intent matching. `transform(context)` returns a (possibly modified) context dict.

---

## 4. Intent Transformers
**Entry point:** `opm.transformer.intent`

Used to modify the `IntentHandlerMatch` object. This runs after a pipeline match is found but before the skill is triggered. See [Intent Transformers](intent-transformers.md) for details.

---

## 5. Dialog Transformers
**Entry point:** `opm.transformer.dialog`

Used to modify the text that OVOS is about to speak, just before it is sent to the TTS engine. See [Dialog Transformers](dialog-transformers.md) for details.

---

## 6. TTS Transformers
**Entry point:** `opm.transformer.tts`

Used to process the generated WAV file after TTS synthesis but before it is played back. See [TTS Transformers](tts-transformers.md) for details.

---

## 7. Typed-slots Transformers
**Entry point:** `opm.transformer.typed_slots`

Computes the typed-slots map for an utterance: the spans that intents ask for with
the `{type:name}` syntax. It runs after the utterance and metadata chains and before
the first matcher, so a matcher and a skill handler both see the same resolved
values. Skill authors read the result with `self.typed_slot()`, described in
[Padatious Intents: Typed slots](intents-padatious.md#typed-slots).

[`ovos-typed-slots-transformer`](https://github.com/OpenVoiceOS/ovos-typed-slots-transformer)
is the plugin that the bundled `mycroft.conf` enables. It computes the `number`,
`date`, `duration`, `color` and `language` types. It reads numbers with
[numtag](https://github.com/TigreGotico/numtag) and dates with
[chronologia](https://github.com/TigreGotico/chronologia). OVOS parser libraries read
the other three types. It computes only the types that the registered intents declare.
To compute every supported type, set `"all_types": true` in its config block.

This stage reads its config section like the six chains above, but it does not
chain. Four differences matter to a plugin author:

- **One plugin runs, not all of them.** The stage produces a single map, so the
  runner picks one plugin and ignores the rest: the first name in an explicit
  `order` list, or otherwise the lowest `priority` number. Two plugins loaded at
  the same priority with no `order` list is a warning, and the choice between
  them is stable but unspecified.
- **A different `transform()` signature.** It takes the candidate utterances, the
  set of types the registered intents declared, and the `Session`, and it returns
  a map of type name to a list of `{"span": [start, end], "surface": str,
  "value": ...}` entries. It must not touch `utterances` or `Message.context`;
  that is an utterance or metadata transformer's job.
- **`supported_types` describes, it does not gate.** A plugin declares the types
  it can compute, and the runner reads that as documentation only. It never
  withholds the call from a plugin whose declared types look irrelevant. A
  transformer may compute every registered type where the deployment asks for
  that, so skipping it on the strength of its declaration would discard values
  it was entitled to produce.
- **No provenance stamping.** Like the intent chain, this stage appends nothing
  to the message context.

A plugin that raises, or returns anything that is not a dictionary, is treated as
having produced nothing. That is not the same as producing an empty map: an
absent map means the value was never computed, while an empty one means the
plugin looked and found nothing.

The orchestrator drops a key that names an unregistered type. It discards the whole
map when one entry is malformed, and logs `discarding malformed typed_slots`.

---

## Standalone Usage

You can use transformers independently of the full OVOS stack. Here is an example with an `UtteranceTransformer`:

```python
from ovos_plugin_manager.text_transformers import find_utterance_transformer_plugins

# Find and load the plugin (returns {plugin_name: class})
plugins = find_utterance_transformer_plugins()
transformer_class = plugins["ovos-utterance-normalizer"]
transformer = transformer_class()  # the plugin's own __init__ supplies the name

# Transform an utterance (utterances is a list of strings)
utterances = ["hello world"]
transformed, context = transformer.transform(utterances)
print(f"Transformed: {transformed}")

```

The discovery helpers (`find_*_transformer_plugins`, `load_*_transformer_plugin`) live in
`ovos_plugin_manager.text_transformers`, `.intent_transformers`, `.metadata_transformers`,
`.audio_transformers`, `.dialog_transformers` and `.typed_slots_transformers`.

`find_tts_transformer_plugins` / `load_tts_transformer_plugin` live in their own
`ovos_plugin_manager.tts_transformers` module. `ovos_plugin_manager.dialog_transformers`
re-exports both names for backwards compatibility, but that module is not their canonical
home.

Writing a plugin instead of choosing one? See [Writing a Transformer Plugin](transformer-plugin-development.md), which covers inheriting from the base class, registering the entry point, packaging, and testing.

# Transformer plugins Reference

| Plugin | Description | Maturity |
|--------|-------------|-------|
| [ovos-dialog-normalizer-plugin](#ovos-dialog-normalizer-plugin) | a dialog transformer plugins for OVOS | Stable |
| [ovos-bidirectional-translation-plugin](#ovos-bidirectional-translation-plugin) | This package includes a UtteranceTransformer plugin and a DialogTransformer plugin, they work together to allow OVOS to speak in many languages | Alpha |
| [ovos-audio-transformer-plugin-speechbrain-langdetect](#ovos-audio-transformer-plugin-speechbrain-langdetect) | spoken language detector for ovos | Stable |
| [ovos-utterance-corrections-plugin](#ovos-utterance-corrections-plugin) | This plugin provides tools to correct or adjust speech-to-text (STT) outputs for better intent matching or improved user experience. | Stable |
| [ovos-utterance-normalizer](#ovos-utterance-normalizer) | normalizes utterances before intent parsing | Stable |
| [ovos-utterance-plugin-cancel](#ovos-utterance-plugin-cancel) | looks at the end of the transcribed phrase and drops the utterance when it ends with a cancel phrase of the session language, for example "nevermind that", "cancel it" or "forget it". | Stable |
| [ovos-audio-transformer-plugin-ggwave](#ovos-audio-transformer-plugin-ggwave) | plugin for [ggwave](https://github.com/ggerganov/ggwave) | Mature |
| [ovos-tts-transformer-sox-plugin](#ovos-tts-transformer-sox-plugin) | A Text-to-Speech (TTS) transformer that is intended to apply SoX (Sound eXchange) effects to the generated audio before playback. It applies no effects: see the warning in its section. | Beta |
| [ovos_tts_transformer_FlashSR](#ovos_tts_transformer_flashsr) | ONNX-based audio super-resolution that upsamples synthesized TTS audio before playback (not on PyPI). | Proof-of-concept |
| [ovos_tts_transformer_NovaSR](#ovos_tts_transformer_novasr) | torch-based audio super-resolution upsampler for synthesized TTS audio (not on PyPI). | Proof-of-concept |

--8<-- "snippets/maturity-disclaimer.md"

The config key of a plugin is its entry-point name. It is the same as the name in the
table, with these exceptions:

- `ovos-utterance-plugin-cancel`: the key is `ovos-utterance-cancel-plugin`.
- `ovos-bidirectional-translation-plugin`: the keys are `ovos-utterance-translation-plugin`
  in `utterance_transformers` and `ovos-dialog-translation-plugin` in `dialog_transformers`.
- `ovos_tts_transformer_FlashSR`: the key is `ovos-tts-transformer-FlashSR`.
- `ovos_tts_transformer_NovaSR`: the key is `ovos-tts-transformer-NovaSR`.

## ovos-dialog-normalizer-plugin

- **GitHub**: [OpenVoiceOS/ovos-dialog-normalizer-plugin](https://github.com/OpenVoiceOS/ovos-dialog-normalizer-plugin)


- **Description**: a dialog transformer plugins for OVOS

---

## ovos-bidirectional-translation-plugin

- **GitHub**: [OpenVoiceOS/ovos-bidirectional-translation-plugin](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin)


- **Description**: This package includes a UtteranceTransformer plugin and a DialogTransformer plugin, they work together to allow OVOS to speak in many languages

---

## ovos-audio-transformer-plugin-speechbrain-langdetect

- **GitHub**: [OpenVoiceOS/ovos-audio-transformer-plugin-speechbrain-langdetect](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-speechbrain-langdetect)


- **Description**: spoken language detector for ovos

---

## ovos-utterance-corrections-plugin

- **GitHub**: [OpenVoiceOS/ovos-utterance-corrections-plugin](https://github.com/OpenVoiceOS/ovos-utterance-corrections-plugin)


- **Description**: This plugin provides tools to correct or adjust speech-to-text (STT) outputs for better intent matching or improved user experience.

---

## ovos-utterance-normalizer

- **GitHub**: [OpenVoiceOS/ovos-utterance-normalizer](https://github.com/OpenVoiceOS/ovos-utterance-normalizer)


- **Description**: normalizes utterances before intent parsing

---

## ovos-utterance-plugin-cancel

- **GitHub**: [OpenVoiceOS/ovos-utterance-plugin-cancel](https://github.com/OpenVoiceOS/ovos-utterance-plugin-cancel)


- **Description**: looks at the end of the transcribed phrase and drops the utterance when it ends with a cancel phrase of the session language, for example "nevermind that", "cancel it" or "forget it". The [`cancel.voc` files](https://github.com/OpenVoiceOS/ovos-utterance-plugin-cancel/tree/dev/ovos_utterance_plugin_cancel/locale) list the phrases.

!!! warning "Alpha channel only"
    Install this plugin with `pip install -U --pre ovos-utterance-plugin-cancel`. The stable
    release registers its entry point in the group `ovos.utterance.transformer`. The plugin
    manager does not search that group, so the stable release does not load. The prerelease
    also keeps an utterance that starts with a phrase of the `cancel.blacklist` file, such as
    "say".

---

## ovos-audio-transformer-plugin-ggwave

- **GitHub**: [OpenVoiceOS/ovos-audio-transformer-plugin-ggwave](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-ggwave)


- **Description**: plugin for [ggwave](https://github.com/ggerganov/ggwave)

---

## ovos-tts-transformer-sox-plugin

- **GitHub**: [OpenVoiceOS/ovos-tts-transformer-sox-plugin](https://github.com/OpenVoiceOS/ovos-tts-transformer-sox-plugin)


- **Description**: A Text-to-Speech (TTS) transformer that is intended to apply SoX (Sound eXchange) effects to the generated audio before playback.

!!! warning "The plugin applies no effects"
    The module does not import `LOG` and `subprocess`, which its effect code uses. A configured
    effect raises an error, and the chain keeps the original audio. When the message context
    names no effect, the plugin can return no audio path, and the reply does not play. Do not
    enable this plugin.

---

## ovos_tts_transformer_FlashSR

- **GitHub**: [OpenVoiceOS/ovos_tts_transformer_FlashSR](https://github.com/OpenVoiceOS/ovos_tts_transformer_FlashSR)


- **Description**: ONNX-based audio super-resolution TTS transformer (`FlashSRTTSTransformer`). It upsamples synthesized audio before playback, downloading its model from the Hugging Face Hub. Entry point `ovos-tts-transformer-FlashSR` under `opm.transformer.tts`. It is not published to PyPI. The package does not install from source: `setup.py` reads the version from `chatterbox_onnx/version.py`, which is not in the repository.

---

## ovos_tts_transformer_NovaSR

- **GitHub**: [OpenVoiceOS/ovos_tts_transformer_NovaSR](https://github.com/OpenVoiceOS/ovos_tts_transformer_NovaSR)


- **Description**: torch-based super-resolution upsampler TTS transformer (`NovaSRTTSTransformer`). Entry point `ovos-tts-transformer-NovaSR` under `opm.transformer.tts`. It is not published to PyPI.

---
**Read next:** [Utterance Transformers](utterance-transformers.md)
**Related:** [Pipelines Overview](pipelines-overview.md) · [Audio Transformers](audio-transformers.md) · [Dialog Transformers](dialog-transformers.md) · [TTS Transformers](tts-transformers.md) · [Bidirectional Translation](bidirectional-translation.md) · [LLM Transformers](llm-transformers.md)

---

