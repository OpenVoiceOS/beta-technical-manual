# Updating Plugins From Older OVOS

<!-- agent-hint
covers: plugin template changes for a plugin maintainer
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/tts.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/audio.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/agents.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/hotwords.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/config.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/stt.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/embeddings.py, OpenVoiceOS/ovos-audio:ovos_audio/playback.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/solvers.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/__init__.py, OpenVoiceOS/ovos-bus-client:pyproject.toml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: updating-from-older-ovos.md
-->

## In a nutshell

For maintainers of [STT](stt-plugins.md), [TTS](tts-plugins.md), [wake word](wake-word-plugins.md), [audio-backend](audio-service.md), [media](media-plugins.md),
[GUI-adapter](gui-adapters.md), [PHAL](phal.md), and solver/engine plugins moving forward from an older
OVOS install. Check the versions that each entry gives. An entry applies to you
when one of its versions is between the version that you run and your target
version. For the
Big-ticket migrations (the changes with the widest blast radius, including
the wake-word signature split), see
[Updating from Older OVOS](updating-from-older-ovos.md#big-ticket-migrations).

## If you maintain plugins

A version in a table is a release of
[`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager),
unless the entry names another package.

### TTS plugin queue tuple shape (ovos-audio)

Direct mutation of `TTS.queue` used a 6-tuple
`(_, data, visemes, ident, listen, tts_id)`. The playback thread of
[`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio) expects a 5-tuple
`(data, visemes, listen, tts_id, message)`.

- Migration: push `(data, visemes, listen, tts_id, message)` tuples onto
  `PlaybackThread`'s queue.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `ovos-audio` `0.0.2` | |
| Deprecated but functional | `ovos-audio` `0.0.2` (`931784a`, #37) | logs via `log_deprecation(..., "0.1.0")` |
| Dropped | `ovos-audio` `0.3.0` (`c782ad0`, #109) | an entry of an old shape is logged as an error and does not play |

### Audio-backend template methods became abstract

The `AudioBackend`/`RemoteAudioBackend` templates in [`ovos-plugin-manager`](plugin-manager.md)
turned previously optional methods into `@abstractmethod`. They also removed the
default methods that forwarded calls to [OCP](ocp-pipeline.md) as
`ovos.common_play.*` messages.

- Migration: implement these methods on your `AudioBackend` subclass:
  `supported_uris`, `play`, `pause`, `resume`, `stop`, `lower_volume`,
  `restore_volume`, `get_track_length`, `get_track_position` and
  `set_track_position`. If one is missing, instantiation raises
  `TypeError: Can't instantiate abstract class`.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `0.1.1` | |
| Deprecated but functional | none | the methods became abstract directly |
| Dropped | `0.1.1` (`77c66a3`, 2024-05-11) | (ovos-plugin-manager `77c66a3`, #226) |

### STT legacy helper classes removed

The classic-mycroft helpers in `ovos_plugin_manager/templates/stt.py` are
removed. These are the `TokenSTT`, `GoogleJsonSTT`, `BasicSTT` and `KeySTT`
classes. The `recognizer`, `keys`, `credential` and `init_language` members of
`STT` are removed too. [`STT`, `StreamingSTT` and `StreamThread`](stt-plugin-development.md)
are the supported contract.

- Migration: subclass `STT` or `StreamingSTT`.
- Read credentials from `self.config`.
- If you need a `speech_recognition.Recognizer`, import and create it in your plugin.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `0.1.1` | |
| Deprecated but functional | `0.1.1` (`ff342fe`, #233) | logs a warning; also issues a Python `DeprecationWarning` from `0.7.1` (`dfbac90`, #291) |
| Dropped | `1.0.0` (`ce1c97b`, #314) | an import of a removed class raises `ImportError` |

### Dialect matching switched to `tag_distance`

`get_valid_plugin_configs` in `ovos_plugin_manager/utils/config.py` selects
dialect configs with `langcodes.tag_distance` (threshold `< 10`), not with a
language prefix. The functions that list the [config](config-reference.md)
entries of [STT](stt-plugins.md), [TTS](tts-plugins.md),
[wake word](wake-word-plugins.md) and tokenization plugins for a language call
`get_plugin_language_configs`. In the stable releases that function does not
return the matches. It returns the language map of the last plugin that it
reads, also when `include_dialects` is true.

- Migration: no code change needed for callers of the public
  `get_plugin_config` family. Re-verify locale resolution after upgrading
  if you pinned plugin configs to exact locale strings, since dialect
  fallback selection can differ.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | behavior-only change, no removal | |
| Deprecated but functional | n/a | |
| Dropped | `0.4.0a1`, first stable `0.5.0` (`08ad348`, 2024-10-12) | in `get_valid_plugin_configs` only (ovos-plugin-manager `08ad348`, #267) |

!!! warning "Alpha channel only"
    From `ovos-plugin-manager` `2.3.0a1` (`1a39311`, #376),
    `get_plugin_language_configs` returns a map of plugin names to the matched
    configs. With `include_dialects`, it matches with `langcodes.tag_distance`.
    `ovos_spec_tools.lang_distance` replaces `langcodes.tag_distance` in
    `2.4.0a2` (`35919b7`, #391), with the same `< 10`
    threshold. `ovos_spec_tools.lang_matches` replaces that comparison in
    `2.11.2a1` (`685efc4`, #428). It accepts a distance of 10 or less, so a
    dialect at a distance of exactly 10 matches. `ovos-plugin-manager` installs
    [`ovos-spec-tools`](https://github.com/OpenVoiceOS/ovos-spec-tools) itself,
    so your plugin needs no extra package. No stable release has these changes.

### G2P moved from the TTS template to ovos-audio

The `TTS` template does not load a [G2P plugin](g2p-plugins.md). The playback
thread of `ovos-audio` (`0.3.0` and later) loads it when the `g2p.module` config
key is set. It uses the plugin for mouth movements when the TTS engine gives no
visemes. The `opm.g2p` plugin type is supported.

- Migration for G2P plugins: none.
- Migration for TTS plugins: do not read or set `self.g2p`. Do not rely on the
  `g2p_module` TTS config key.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `0.5.3` | |
| Deprecated but functional | `0.5.3` (`c102889`, #277) | `self.g2p` logs a deprecation warning and returns `None` |
| Dropped | `1.0.0` (`ce1c97b`, #314) | `TTS` has no `g2p` attribute |

### TTS and wake-word constructors have no `lang` parameter

`TTS.__init__` takes `config`, `validator`, `audio_ext`, `phonetic_spelling` and
`ssml_tags`. `HotWordEngine.__init__` takes `key_phrase` and `config`, and
`key_phrase` has no default. `HotWordEngine` does not set the `lang`,
`num_phonemes`, `expected_duration` or `listener_config` attributes. The
`RemoteTTS` and `PlaybackThread` classes are not in
`ovos_plugin_manager.templates.tts`.

- Migration: remove `lang` from your `__init__` and from the `super().__init__()`
  call, also when you pass it by position.
- A TTS plugin reads the language from the `lang` argument of `get_tts`, or from
  `self.lang`.
- Subclass `TTS` in place of `RemoteTTS`.
- A wake-word plugin also needs the
  [split `HotWordEngine` contract](migration-opm-2.md).

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | `TTS`: before `0.1.1`; `HotWordEngine`: `0.9.0` and before | |
| Deprecated but functional | `TTS` only: `0.1.1` (`f29fed1`, #195) | `TTS` logs a deprecation warning and ignores `lang`; `RemoteTTS` logs a deprecation warning |
| Dropped | `1.0.0` (`ce1c97b`, #314) | a `lang=` argument to the base constructor raises `TypeError` |

### `EmbeddingsDB` gains required collection methods

`EmbeddingsDB` gains five abstract methods: `create_collection`,
`get_collection`, `delete_collection`, `list_collections` and
`count_embeddings_in_collection`. The `add_embeddings`, `get_embeddings`,
`delete_embeddings` and `query` methods take a `collection_name` argument.
`get_embeddings` also takes `return_metadata`.

The `TextEmbeddingsStore`, `FaceEmbeddingsStore` and `VoiceEmbeddingsStore`
classes are removed. The `TextEmbedder`, `ImageEmbedder`, `FaceEmbedder` and
`VoiceEmbedder` classes only compute vectors.

- Migration: implement the five methods on your `EmbeddingsDB` subclass, and add
  the arguments to your data methods. A single-collection plugin can wrap a fixed
  default collection name.
- The base class does not use `ABCMeta`. A missing method does not stop the
  plugin from loading. A call of that method raises `NotImplementedError`.
- Replace a `*EmbeddingsStore` subclass with the matching `*Embedder` class.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `2.0.0a1` | |
| Deprecated but functional | none | added directly as abstract |
| Dropped | `2.0.0a1`, first stable `2.1.0` (`15beb84`, 2025-07-22) | (ovos-plugin-manager `15beb84`, #333) |

### `opm.*` canonical entry-point rename

Every `PluginTypes`/`PluginConfigTypes` entry-point group string that had
carried a `# TODO rename` comment was flipped to the canonical `opm.*`
form. Old groups keep working through a `DEPRECATED_ENTRYPOINTS` alias
table (with a warning), but comparing `PluginTypes.STT.value` against the
old literal string breaks.

| Old group | New canonical group |
|---|---|
| `mycroft.plugin.stt` | `opm.stt` |
| `mycroft.plugin.tts` | `opm.tts` |
| `mycroft.plugin.wake_word` | `opm.wake_word` |
| `ovos.plugin.gui` | `opm.gui` |
| `ovos.plugin.phal` | `opm.phal` |
| `ovos.plugin.phal.admin` | `opm.phal.admin` |
| `ovos.plugin.skill` | `opm.skill` |
| `ovos.plugin.microphone` | `opm.microphone` |
| `ovos.plugin.VAD` | `opm.VAD` |
| `ovos.plugin.g2p` | `opm.g2p` |
| `ovos.plugin.audio2ipa` | `opm.audio2ipa` |
| `neon.plugin.solver` | `opm.solver.question` |
| `neon.plugin.text` / `.metadata` / `.audio` | `opm.transformer.text` / `.metadata` / `.audio` |
| `neon.plugin.lang.translate` / `.detect` | `opm.lang.translate` / `.detect` |
| `intentbox.coreference` / `.keywords` / `.segmentation` / `.tokenization` / `.postag` | `opm.coreference` / `opm.keywords` / `opm.segmentation` / `opm.tokenization` / `opm.postag` |
| `ovos.ocp.extractor` | `opm.ocp.extractor` |

- Migration: update `entry_points` in your plugin's `setup.py`/
  `pyproject.toml`. An old plugin group still works through the alias table.
- An old `.config` group does not work. Rename it, for example
  `mycroft.plugin.tts.config` to `opm.tts.config`
  (`neon.plugin.solver.config` becomes `opm.solver.config`). Without the
  rename, OVOS does not find the configurations that your plugin ships.
- Code that compares enum values as raw strings should compare against
  `PluginTypes.STT` (the enum member), not the literal old string.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `2.0.0a1` | |
| Deprecated but functional | `2.0.0a1`, first stable `2.1.0` (`15beb84`, 2025-07-22) | aliased, with a warning |
| Dropped | no stated removal version | treat as indefinitely deprecated (ovos-plugin-manager `15beb84`, #333) |

A case-sensitivity bug in the alias table (`ovos.plugin.VAD` mapped to
lowercase `opm.vad` instead of `opm.VAD`) silently breaks discovery of
un-migrated VAD plugins. The stable releases `2.1.0` to `2.2.0` have this bug:
on them, a VAD plugin must declare `opm.VAD`.

!!! warning "Alpha channel only"
    The fix is in `ovos-plugin-manager` `2.6.1a2` (`3a7a330`, #401). No stable
    release has it.

### Solver plugin family deprecated in favor of agent engines

!!! warning "Alpha channel only"
    This deprecation and the agent engine classes that replace the solvers start
    in `ovos-plugin-manager` `2.2.1a5`. No stable release has them. Install with
    `pip install -U --pre ovos-plugin-manager`.

The entire `templates/solvers.py` family (`QuestionSolver`, `CorpusSolver`,
`TldrSolver`, `EvidenceSolver`, `MultipleChoiceSolver`, `EntailmentSolver`)
is deprecated with a stated removal target of the next major version.

| Deprecated | Replacement |
|---|---|
| `QuestionSolver` | `ChatEngine` / `RetrievalEngine` |
| `CorpusSolver` | `DocumentIndexerEngine` / `QAIndexerEngine` |
| `TldrSolver` | `SummarizerEngine` |
| `EvidenceSolver` | `ExtractiveQAEngine` |
| `MultipleChoiceSolver` | `ReRankerEngine` |
| `EntailmentSolver` | `NaturalLanguageInferenceEngine` |

- Migration: move to the matching `templates/agents.py` [agent engine](agent-plugins.md) class
  before the removal version ships.
- Declare the class in the matching entry point group: `opm.agents.chat`,
  `opm.agents.retrieval` (`.documents`, `.qa`), `opm.agents.summarizer`,
  `opm.agents.extractive_qa`, `opm.agents.reranker` or `opm.agents.nli`.
- For the steps, see
  [Move From Solver Plugins to Agent Engines](persona-solver-migration.md).

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `2.2.1a5` | |
| Deprecated but functional | `2.2.1a5` (`53564ce`, 2026-01-29) | `opm.solver.*` entry points still discoverable |
| Dropped | removal target is the next major version | (ovos-plugin-manager, #365) |

!!! warning "Alpha channel only"
    [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client) `2.0.0a1`
    removes its parallel `opm.py` chat class (`d526e99`, #207), which was a
    `neon.plugin.solver` plugin. Migrate to
    [`ovos-messagebus-chat-plugin`](https://github.com/OpenVoiceOS/ovos-messagebus-chat-plugin):
    `pip install -U --pre ovos-messagebus-chat-plugin`. The plugin has only
    pre-releases. A stable `ovos-bus-client` still has the class.

### `MediaBackend` v2

!!! warning "Alpha channel only"
    This contract starts in `ovos-plugin-manager` `3.0.0a1` (`4d6424c`, #442) and
    `ovos-media` `3.0.0a1` (`28d0e06`, #194). No stable release has it.

    A [media plugin](media-plugins.md) reports playback events (`PlaybackEvent`)
    with `self.report()`, and the `ovos-media` daemon sends all playback state
    messages. The `ocp_*` methods, `seek_forward()` and `seek_backward()` are
    removed.

    - Migration: implement `_stop()`, not `stop()`. Implement `load_track()`, and
      return `True` or `False` from it. Do not emit `ovos.common_play.*` state
      messages. See
      [Writing a Media Playback Backend Plugin](media-plugin-development.md).

### Plugin types that only alpha releases have

!!! warning "Alpha channel only"
    The [`MediaProvider`](ovos-media.md#mediaprovider-plugins-replace-ocp-skills) type starts in `ovos-plugin-manager` 2.8.0a1. No stable release has it.

    The [GUI adapter](gui-adapters.md) type, whose template handlers take a `session_id`, starts
    in `ovos-plugin-manager` 3.3.0a1. No stable release has it.

---

**Read next:** [Version-Compatible Skills & Plugins](version-compat-guide.md)
**Related:** [Updating from Older OVOS](updating-from-older-ovos.md) · [Media Service (ovos-media)](ovos-media.md)
