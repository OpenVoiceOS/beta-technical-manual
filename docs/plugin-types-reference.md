# Plugin Types Reference

<!-- agent-hint
covers: OVOS Plugin Manager plugin types, entry point groups, base classes, deprecated groups and configuration utilities.
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/__init__.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/config.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/transformer_services.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/pipeline.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-core:ovos_core/transformers.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: plugin-manager.md
-->

!!! abstract "In a nutshell"
    The exhaustive lookup table of every plugin type the
    [OVOS Plugin Manager](plugin-manager.md) (OPM) knows how to discover: its entry
    point group, its template base class, and (for deprecated types) what to use
    instead. Use it to find the exact entry point group and base class for the kind
    of plugin you're writing. For how discovery and loading actually work, and for a
    walkthrough of writing a plugin, see [Plugin Manager](plugin-manager.md).

---

## Plugin Types

All plugin types are defined in the
[`PluginTypes` enum](https://github.com/OpenVoiceOS/ovos-plugin-manager/blob/dev/ovos_plugin_manager/utils/__init__.py)
(`ovos_plugin_manager.utils`) of
[ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager).
The entry point group is the canonical identifier used in `setup.py` / `pyproject.toml`.

!!! warning "Alpha channel only"
    The stable `ovos-plugin-manager` does not have the plugin types `opm.vc`,
    `opm.transformer.typed_slots`, `opm.media.provider` and `opm.control_panel.page`. It also
    does not have the module `ovos_plugin_manager.transformer_services`. To get them, run
    `pip install -U --pre ovos-plugin-manager`.

### Core Voice Pipeline Plugins

| Plugin type | Entry point group | Template base class |
|---|---|---|
| [STT](stt-plugins.md) ([Speech-to-Text](stt-plugins.md)) | `opm.stt` | `ovos_plugin_manager.templates.stt.STT` |
| [TTS](tts-plugins.md) ([Text-to-Speech](tts-plugins.md)) | `opm.tts` | `ovos_plugin_manager.templates.tts.TTS` |
| [Wake word](wake-word-plugins.md) | `opm.wake_word` | `ovos_plugin_manager.templates.hotwords.HotWordEngine` |
| [Wake-word Verifier](ww-verifier.md) | `opm.wake_word.verifier` | `HotWordVerifier` |
| [VAD](vad-plugins.md) ([Voice Activity Detection](vad-plugins.md)) | `opm.VAD` | `VADEngine` |
| [Microphone](mic-plugins.md) | `opm.microphone` | `Microphone` |
| [G2P](g2p-plugins.md) (Grapheme-to-Phoneme) | `opm.g2p` | `Grapheme2PhonemePlugin` |
| Audio→IPA | `opm.audio2ipa` | `Audio2IPA` |
| Voice Clone | `opm.vc` | `VoiceClonePlugin` |

### System & Hardware Plugins

| Plugin type | Entry point group | Template base class |
|---|---|---|
| [PHAL](phal.md) (user) | `opm.phal` | `PHALPlugin` |
| [PHAL](phal-authoring.md) (admin/root) | `opm.phal.admin` | `AdminPlugin` |
| GUI | `opm.gui` | `GUIExtension` |

!!! warning "Alpha channel only"
    `ovos-plugin-manager` 3.3.0a1 adds a second GUI plugin type, the
    [GUI adapter](gui-adapters.md): entry point `opm.gui_adapter`, base class
    `ovos_plugin_manager.templates.gui.AbstractGUIPlugin`. `ovos-gui` 1.6.0a1 and later load only
    this type, and every installed adapter runs. The stable `ovos-gui` loads only `opm.gui`
    (`GUIExtension`).

!!! note "How many can run at once?"
    `opm.stt`, `opm.tts`, `opm.VAD` and `opm.microphone` have one configured engine per
    service. Their factory (`OVOSSTTFactory`, `OVOSTTSFactory`, etc.) reads the `module` key of
    its config section. The STT and TTS services can also load a second engine, named by
    `fallback_module`.

    `opm.wake_word` is different: the listener loads one engine for each active entry of the
    `hotwords` section. Each entry names its own `module`. `opm.wake_word.verifier` is also
    multi-instance: the listener loads every installed verifier, unless
    `listener.ww_verifiers.<name>.enabled` is `false`.

    The six transformer chains below are multi-instance too. They run all configured plugins of
    a type in priority order. The seventh transformer type, typed slots, is a singleton: it
    produces one map, so the runner selects a single plugin.

    Discovery is also name-keyed: if two installed packages register the same entry-point
    name under the same group, OPM keys them by that name, so one silently shadows the other
    with no error. Avoid duplicate plugin names across packages.

    The factories of the core types (`OVOSSTTFactory.create()`, `OVOSTTSFactory.create()`,
    etc.) load the class that discovery returns for the configured `module` name. If two
    packages register that name, discovery silently returns only one of them. The factory
    cannot detect or warn about the collision, because it sees only that one class.

!!! warning "Alpha channel only"
    The stable `ovos-dinkum-listener` does not load wake-word verifiers.

### Transformer Plugins

Six of these are the ordered chains of [OVOS-TRANSFORM-1](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md). Each is injected at a fixed point in the utterance lifecycle (audio → utterance → metadata → intent → dialog → tts) and runs every configured plugin in the order of its `priority` value. The typed-slots type runs between metadata and the first matcher and selects one plugin instead of chaining.

| Plugin type | Entry point group | Template base class |
|---|---|---|
| [Audio Transformer](audio-transformers.md) | `opm.transformer.audio` | `AudioTransformer` |
| [Dialog Transformer](dialog-transformers.md) | `opm.transformer.dialog` | `DialogTransformer` |
| [TTS Transformer](tts-transformers.md) | `opm.transformer.tts` | `TTSTransformer` |
| [Utterance Transformer](utterance-transformers.md) | `opm.transformer.text` | `UtteranceTransformer` |
| Metadata Transformer | `opm.transformer.metadata` | `MetadataTransformer` |
| [Intent Transformer](intent-transformers.md) | `opm.transformer.intent` | `IntentTransformer` |
| Typed-slots Transformer | `opm.transformer.typed_slots` | `TypedSlotsTransformer` |

#### Canonical chain runners: `ovos_plugin_manager.transformer_services`

`ovos_plugin_manager.transformer_services` is the single shared implementation of loading,
ordering, and chaining transformer plugins. `ovos-core`, `ovos-audio`,
`ovos-dinkum-listener`, [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/),
and the OVOS TTS/STT servers all build their transformer
chains from this module rather than keeping their own copies. It exposes one runner class
for each of the six chain types. The runner for typed slots, `TypedSlotsTransformersService`,
is in `ovos-core` (`ovos_core/transformers.py`):

| Class | Transformer type |
|---|---|
| `UtteranceTransformersService` | `opm.transformer.text` |
| `MetadataTransformersService` | `opm.transformer.metadata` |
| `IntentTransformersService` | `opm.transformer.intent` |
| `DialogTransformersService` | `opm.transformer.dialog` |
| `TTSTransformersService` | `opm.transformer.tts` |
| `AudioTransformersService` | `opm.transformer.audio` |

Loading is config-gated and opt-in. Each transformer type has its own config section:
`audio_transformers`, `utterance_transformers`, `metadata_transformers`,
`intent_transformers`, `typed_slots_transformers`, `dialog_transformers` and
`tts_transformers`. The OVOS services read these top-level sections of `mycroft.conf`.
`listener.audio_transformers` is the deprecated location of `audio_transformers`.
`hivemind-core` reads the utterance, metadata and dialog sections from its own `server.json`.

A plugin runs only if its name is in its section, as a key or in the `"order"` list, and its
entry does not set `"active": false`. Ordering follows
[OVOS-TRANSFORM-1](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md) §4:
with the prerelease services, plugins run in ascending `priority` order by default. With the same prerelease
services, an explicit `"order"` list of plugin names in the section overrides that order, and
loaded plugins absent from that list are not run.

An audio, utterance, metadata, dialog or TTS transformer can cancel the rest of its chain. It
returns both `"canceled": true` and a `"cancel_reason"` in its context (§8.1). An intent
transformer cannot cancel, because `IntentTransformersService` passes only the
`IntentHandlerMatch` and reads no context.

!!! warning "Alpha channel only"
    The stable `ovos-core`, `ovos-audio` and `ovos-dinkum-listener` load and order their chains
    with their own code. Those chains run in **descending** `priority` order, so the highest
    number runs first. They read no `"order"` list, and a `"canceled"` flag does not stop a
    chain. The stable `ovos-core` drops the utterance when the utterance or metadata chain sets
    that flag. The stable `hivemind-core`, `ovos-stt-http-server` and `ovos-tts-server` run no
    transformer chain.

    The stable listener loads only the audio transformers that have a block in
    `listener.audio_transformers`. Those plugins read their settings from the top-level
    `audio_transformers` section, so put the block in both sections.
    `ovos-dinkum-listener` 0.10.1a1 and later read only the top-level `audio_transformers`.

### Language Processing Plugins

| Plugin type | Entry point group | Template base class |
|---|---|---|
| [Language Translator](translation-plugins.md) | `opm.lang.translate` | `LanguageTranslator` |
| [Language Detector](translation-plugins.md) | `opm.lang.detect` | `LanguageDetector` |
| Keyword Extraction | `opm.keywords` | `KeywordExtractor` |
| Utterance Segmentation | `opm.segmentation` | `Segmenter` |
| Tokenization | `opm.tokenization` | `Tokenizer` |
| POS Tagger | `opm.postag` | `PosTagger` |

### Intent Pipeline Plugins

A [pipeline plugin](pipeline-plugin-authoring.md) is a matcher with one method, `match(utterances, lang, message) → IntentHandlerMatch | None` (`ovos_plugin_manager.templates.pipeline.PipelinePlugin`). `ConfidenceMatcherPipeline` splits that method into `match_high`, `match_medium` and `match_low`.

[OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md) names the third argument `session`, but the shipped base classes pass the full utterance `Message`. Read the session from `message.context["session"]`. The [orchestrator](pipelines-overview.md) runs the configured set in order, **first-match-wins**, with no cross-plugin scoring.

| Plugin type | Entry point group | Template base class |
|---|---|---|
| Pipeline | `opm.pipeline` | `PipelinePlugin` |

### Media Plugins

| Plugin type | Entry point group | Template base class |
|---|---|---|
| [OCP](ocp-pipeline.md) Stream Extractor | `opm.ocp.extractor` | `OCPStreamExtractor` |
| [Audio Player](media-plugins.md) | `opm.media.audio` | `AudioPlayerBackend` |
| Video Player | `opm.media.video` | `VideoPlayerBackend` |
| Web Player | `opm.media.web` | `WebPlayerBackend` |
| Media Provider | `opm.media.provider` | `MediaProvider` |
| Legacy audio backend | `mycroft.plugin.audioservice` — deprecated but still discovered at runtime; it has no `opm.*` rename (`opm.media.audio` is a distinct type, not its replacement). Used by the classic [audio backends](ocp-audio-plugin.md) | `AudioBackend` |

### Agent Plugins

!!! warning "Alpha channel only"
    The stable `ovos-plugin-manager` has only the memory and the multimodal adapter types of this
    table. The other types need `pip install -U --pre ovos-plugin-manager`.

Every base class below is in `ovos_plugin_manager.templates.agents`, except `ToolBox`, which
the table marks. See [Agent Plugins](agent-plugins.md).

| Plugin type | Entry point group | Template base class |
|---|---|---|
| Chat | `opm.agents.chat` | `ChatEngine` |
| Chat (multimodal) | `opm.agents.chat.multimodal` | `MultimodalChatEngine` |
| Multimodal adapter | `opm.agents.multimodal_adapter` | `MultimodalAdapter` |
| Retrieval | `opm.agents.retrieval` | `RetrievalEngine` |
| Document retrieval | `opm.agents.retrieval.documents` | `DocumentIndexerEngine` |
| Q/A retrieval | `opm.agents.retrieval.qa` | `QAIndexerEngine` |
| Summarizer | `opm.agents.summarizer` | `SummarizerEngine` |
| Chat summarizer | `opm.agents.summarizer.chat` | `ChatSummarizerEngine` |
| Extractive QA | `opm.agents.extractive_qa` | `ExtractiveQAEngine` |
| NLI | `opm.agents.nli` | `NaturalLanguageInferenceEngine` |
| Reranker | `opm.agents.reranker` | `ReRankerEngine` |
| Coreference | `opm.agents.coref` | `CoreferenceEngine` |
| Yes/No | `opm.agents.yesno` | `YesNoEngine` |
| Toolbox | `opm.agents.toolbox` | `ToolBox` (in `ovos_plugin_manager.templates.agent_tools`) |
| Memory | `opm.agents.memory` | `AgentContextManager` |
| Option Matcher | `opm.agents.option_matcher` | `OptionMatcherEngine` |

### Embeddings & Knowledge Plugins

| Plugin type | Entry point group | Template base class |
|---|---|---|
| Embeddings (generic) | `opm.embeddings` | `EmbeddingsDB` |
| Text embeddings | `opm.embeddings.text` | `TextEmbedder` |
| Voice embeddings | `opm.embeddings.voice` | `VoiceEmbedder` |
| Image embeddings | `opm.embeddings.image` | `ImageEmbedder` |
| Face embeddings | `opm.embeddings.face` | `FaceEmbedder` |
| Knowledge triples | `opm.triples` | `TriplesExtractor` |

### Skill & Persona Plugins

| Plugin type | Entry point group | Template base class |
|---|---|---|
| [Skill](skill-design-guidelines.md) | `opm.skill` | None |
| [Persona](personas.md) | `opm.plugin.persona` | None |
| Control panel page | `opm.control_panel.page` | None. The plugin registers a `dict`, typed as `ControlPanelPage` (`ovos_plugin_manager.templates.control_panel`) |

### Deprecated Types

These are still recognized (mapped to canonical names internally), but do not use them in a
plugin that you write. This section covers **entry-point-level** deprecations, where an old entry
point group was renamed to a canonical one. For **repo-level** deprecations, where an entire
plugin/repository was retired in favor of a different package, see
[Deprecated & Archived Repositories](deprecated-repos.md).

| Old entry point group | Canonical |
|---|---|
| `mycroft.plugin.stt` | `opm.stt` |
| `mycroft.plugin.tts` | `opm.tts` |
| `mycroft.plugin.wake_word` | `opm.wake_word` |
| `ovos.plugin.phal` | `opm.phal` |
| `ovos.plugin.phal.admin` | `opm.phal.admin` |
| `ovos.plugin.VAD` | `opm.VAD` |
| `ovos.plugin.microphone` | `opm.microphone` |
| `ovos.plugin.skill` | `opm.skill` |
| `ovos.plugin.g2p` | `opm.g2p` |
| `ovos.plugin.audio2ipa` | `opm.audio2ipa` |
| `ovos.plugin.gui` | `opm.gui` |
| `ovos.ocp.extractor` | `opm.ocp.extractor` |
| `neon.plugin.lang.translate` | `opm.lang.translate` |
| `neon.plugin.lang.detect` | `opm.lang.detect` |
| `neon.plugin.text` | `opm.transformer.text` |
| `neon.plugin.metadata` | `opm.transformer.metadata` |
| `neon.plugin.audio` | `opm.transformer.audio` |
| `neon.plugin.solver` | `opm.solver.question` |
| `intentbox.coreference` | `opm.coreference` |
| `intentbox.keywords` | `opm.keywords` |
| `intentbox.segmentation` | `opm.segmentation` |
| `intentbox.tokenization` | `opm.tokenization` |
| `intentbox.postag` | `opm.postag` |

This table mirrors
[`ovos_plugin_manager.utils.DEPRECATED_ENTRYPOINTS`](https://github.com/OpenVoiceOS/ovos-plugin-manager/blob/dev/ovos_plugin_manager/utils/__init__.py),
the source of truth that OPM uses at runtime. Discovery also searches the old group of each
canonical group, and logs a warning for each plugin that it finds there. So plugins published
under the names above load correctly.

!!! warning "Alpha channel only"
    The stable `ovos-plugin-manager` does not search the old group `ovos.plugin.VAD`. It does
    not find a VAD plugin that registers only that group. Register the plugin under `opm.VAD`.

The `opm.agents.*` types above supersede the legacy **solver** groups
(`opm.solver.question`, `opm.solver.chat`, `opm.solver.summarization`,
`opm.solver.entailment`, `opm.solver.multiple_choice`, `opm.solver.reading_comprehension`)
and `opm.coreference`. OPM marks these legacy groups for removal in its next major release. Do
not use them in a plugin you write, with one exception: the
[Common Query pipeline](cq-pipeline.md) loads its reranker only from
`opm.solver.multiple_choice`.

---

## Configuration Utilities

`ovos_plugin_manager.utils.config` provides helpers for resolving plugin configuration
from `mycroft.conf`.

### `get_plugin_config`

```python
def get_plugin_config(
    config: Optional[dict] = None,
    section: str = None,
    module: Optional[str] = None,
) -> dict

```

Resolve a merged configuration dict for a plugin. Precedence (highest to lowest):

1. Module-specific block: `config[section][module]`


2. Section-level defaults: `config[section]` (only keys whose value is not a dictionary)


3. Top-level `lang`: `config['lang']`. The function does not add it for the sections
   `hotwords`, `VAD`, `listener` and `gui`, or when you give no section.

```python
from ovos_plugin_manager.utils.config import get_plugin_config

cfg = get_plugin_config(section="stt", module="ovos-stt-plugin-whisper")

# {'module': 'ovos-stt-plugin-whisper', 'lang': 'en-US', ...}

```

### `load_plugin_configs`

```python
def load_plugin_configs(
    plug_name: str,
    plug_type: Optional[PluginConfigTypes] = None,
    normalize_language_keys: bool = False,
) -> Union[dict, list]

```

Load the language and variant configuration that one plugin ships in its `.config` entry point.
Pass the config type, for example `PluginConfigTypes.TTS` (from `ovos_plugin_manager.utils`).
With the default `plug_type=None`, the function searches no `.config` group. It returns
`{lang: [list_of_config_dicts]}`, or `None` when it finds no config (`{}` with
`normalize_language_keys=True`).

### `load_configs_for_plugin_type`

```python
def load_configs_for_plugin_type(plug_type: PluginTypes) -> dict

```

Load configs for **all** installed plugins of the given type.
Returns `{plugin_name: {lang: [configs]}}`. A plugin that ships no config has the value `None`.

### `get_plugin_language_configs`

```python
def get_plugin_language_configs(
    plug_type: PluginTypes,
    lang: str,
    include_dialects: bool = False,
) -> dict

```

Return configs for all plugins of `plug_type` that support `lang`.
Returns `{plugin_name: [list_of_valid_config_dicts]}`.

When `include_dialects=True`, the result also contains the configs of each language tag that
`ovos_spec_tools.lang_matches` accepts (linguistic distance of 10 or less). The function does
not change the `priority` of a dialect match and does not sort the lists. So a dialect config
can come before an exact one. Sort the result with `sort_plugin_configs`, as
`get_stt_lang_configs` does. That function orders by `priority` only.

!!! warning "Alpha channel only"
    The stable `ovos-plugin-manager` has a different `get_plugin_language_configs`. It does not
    return a map of plugin names: it returns the language map of the last plugin that it reads.
    It raises `AttributeError` when a plugin ships no config. `load_plugin_configs` with
    `normalize_language_keys=True` raises the same error for such a plugin.

### `get_plugin_supported_languages`

```python
def get_plugin_supported_languages(plug_type: PluginTypes) -> dict

```

Return `{lang: [plugin_name, ...]}` mapping language codes to all plugins supporting them.

### `sort_plugin_configs`

```python
def sort_plugin_configs(configs: dict) -> dict

```

Sort each plugin's config list by the `"priority"` key (lower = higher priority).
Invalid/empty config lists are removed.

---
**Read next:** [Plugin Manager](plugin-manager.md)
**Related:** [Choosing Plugins](choosing-plugins.md) · [Formal Specifications](architecture-specs.md) · [Transformers Overview](transformer-plugins.md)
