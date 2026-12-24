# Plugins Index
<!-- agent-hint
covers: map of the plugin types, their entry-point groups and their catalog pages
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/__init__.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-media-classifier:ovos_media_classifier/plugins.py, OpenVoiceOS/ovos-gui:ovos_gui/service.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: choosing-plugins.md
-->

!!! abstract "In a nutshell"
    OpenVoiceOS is built from interchangeable building blocks called *plugins*: small add-ons that each handle one job, like turning speech into text or text into speech. This works much like browser extensions. You can mix and match the pieces you want and swap them out later. Below is a map of every plugin **type**, with links to the catalogs of available plugins. See the [Glossary](glossary.md) for related terms, or the [Plugin Manager](plugin-manager.md) for how they are discovered and loaded.

Every plugin registers under an **entry-point group** so the
[Plugin Manager](plugin-manager.md) can find it. The group is an `opm.*` name for every type
except the legacy audio backend. Some plugins still register under an
[older group name](plugin-types-reference.md#deprecated-types), and the Plugin Manager searches
those too. `ovos.plugin.VAD` is the exception: the stable `ovos-plugin-manager` does not search
it. Pick a type to see the available plugins, their config, and install commands.

!!! tip "Too many choices? Start with **[Choosing Plugins](choosing-plugins.md)**"
    Side-by-side comparisons for the main plugin types: the recommended default, and each
    option's maturity and offline/cloud use. The page also has a copy-paste fully-offline stack
    and scenario-based picks. The wake word, STT, TTS, translation, stream extractor, media
    playback and agent catalog pages have a license column. The index below is the *map of
    types*. That page helps you *pick one*.

## Which plugin type do I need?

- I want to speak to the assistant through a headset or a USB microphone → [Microphone](mic-plugins.md).
- I want the assistant to play on the right speakers → this is an audio system setting, not a
  plugin type. See [audio output troubleshooting](troubleshooting-audio.md#c-audio-plays-on-the-wrong-output-or-not-at-all).
- I want it to stop listening to background noise → [VAD](vad-plugins.md).
- I want to change the activation phrase or engine → [Wake word](wake-word-plugins.md).
- I want fewer false wake-ups → [Wake-word Verifiers](ww-verifier.md) (alpha releases only).
- I want more accurate transcription → [STT](stt-plugins.md).
- I want a different voice → [TTS](tts-plugins.md).
- I want mouth/viseme animation on a Mark 1-style face → [G2P](g2p-plugins.md).
- I want the assistant to detect or translate another language → [Translation & Language
  Detection](translation-plugins.md).
- I want to clean up or correct recognized text before intent matching → [Utterance
  Transformers](utterance-transformers.md).
- I want to change how utterances get routed to skills → [Pipeline matchers](pipelines-overview.md).
- I want to hook into the text/metadata/dialog/TTS stages → [Transformers](transformer-plugins.md).
- I want "play X" to search a media catalog (YouTube, radio, music services, local files) →
  [Media Providers](ocp-pipeline.md#mediaprovider-plugins) (alpha releases only).
- I want a URL (YouTube, RSS, a playlist file) to become a playable stream → [OCP Stream
  Extractors](ocp-plugins.md).
- I want media requests recognized by intent (artist, title, station) → [OCP Media
  Classifiers](media-plugins.md#ovos-media-classifier) (alpha releases only).
- I want the actual audio/video to play → [Media Playback](media-plugins.md).
- I want a custom GUI render backend → [GUI Adapters](gui-adapters.md) (alpha releases only).
- I want an LLM answering when no skill matches → [Agent Engines](agent-plugins.md) (alpha
  releases only) and [Personas](personas.md). Then add `ovos-persona-pipeline-plugin-low`
  to `intents.pipeline` and set `handle_fallback` to `true`, see [Persona Pipeline](persona-pipeline.md).
  The default pipeline has no persona stage.
- I want the assistant to remember earlier turns → [Persona Memory](persona-memory.md) (alpha
  releases only).
- I want an agent to call external functions (weather, search, …) → [Agent
  Tools](tool-plugins.md) (alpha releases only).
- I want hardware or platform integration (LEDs, buttons, displays) → [PHAL](phal.md); to write one, see [Writing PHAL Plugins](phal-authoring.md).

## Speech & Audio

The catalog pages list the plugins for microphone, VAD, wake word, wake-word verification, STT,
TTS, and G2P.

!!! tip "Recommended offline defaults"
    For a fully offline, on-device speech stack: TTS → [phoonnx](tts-plugins.md) · STT →
    [onnx-asr](stt-plugins.md) · VAD → [silero](vad-plugins.md) · Wake word →
    [precise-onnx](wake-word-plugins.md) (or [openWakeWord](wake-word-plugins.md) as a
    strong alternative). The linked pages compare the options. The STT and TTS pages also list
    cloud plugins, for when local compute or language coverage is not enough.

| Type | Entry point | What it does |
|---|---|---|
| [Microphone](mic-plugins.md) | `opm.microphone` | Captures audio from a microphone or audio source |
| [VAD](vad-plugins.md) (Voice Activity Detection) | `opm.VAD` | Detects when speech starts and stops |
| [Wake word](wake-word-plugins.md) | `opm.wake_word` | Listens for the activation phrase (e.g. "hey Mycroft") |
| [Wake-word Verifiers](ww-verifier.md) | `opm.wake_word.verifier` | Second-stage check to reject false wake-word triggers. The stable listener does not load them. **(alpha releases only)** |
| [STT](stt-plugins.md) (Speech-to-Text) | `opm.stt` | Transcribes captured speech into text |
| [TTS](tts-plugins.md) (Text-to-Speech) | `opm.tts` | Turns reply text back into spoken audio |
| [G2P](g2p-plugins.md) (Grapheme-to-Phoneme) | `opm.g2p` | Converts text to phonemes (e.g. for mouth/visemes) |

## Language

The [translation catalog](translation-plugins.md) lists the plugins for translation and language
detection.

| Type | Entry point | What it does |
|---|---|---|
| [Translation & Language Detection](translation-plugins.md) | `opm.lang.translate` / `opm.lang.detect` | Detect a text's language and translate between languages |
| [Utterance Transformers](utterance-transformers.md) | `opm.transformer.text` | Modify the recognized text before intent matching |

## Intent & Dialog Pipeline

About 15 pipeline matchers in the catalog, across the stop/converse/OCP/padatious/adapt/
fallback tiers of the default pipeline,
[`ovos-common-query-pipeline-plugin`](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin),
[`ovos-m2v-pipeline`](https://github.com/OpenVoiceOS/ovos-m2v-pipeline), the
[persona pipeline](persona-pipeline.md), and the alternative matchers (Padacioso, Nebulento,
Palavreado, Hierarchical KNN, Markov, [HiveMind](hivemind-agents.md#as-an-intent-pipeline-stage)).
For HiveMind itself, see the
[HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/).

| Type | Entry point | What it does |
|---|---|---|
| [Pipeline matchers](pipelines-overview.md) | `opm.pipeline` | Decide which skill handles an utterance (Adapt, Padatious, …) |
| [Transformers](transformer-plugins.md) | `opm.transformer.*` | Hook into the text, audio, metadata, intent, dialog and TTS stages. The typed-slots stage is in the alpha releases only |

## Media & GUI

About 17 plugins in the catalog, across OCP stream extractors and media playback backends.

!!! warning "Alpha channel only"
    The media provider type, the media classifier, the GUI adapter type and the `ovos-media`
    service, which loads the `opm.media.audio` / `.video` / `.web` players, are in the alpha
    releases. A stable install has none of them. It plays media through the legacy audio backend.
    The two GUI adapters of the OpenVoiceOS project are not on PyPI.

| Type | Entry point | What it does |
|---|---|---|
| [OCP Stream Extractors](ocp-plugins.md) | `opm.ocp.extractor` | Resolve a playable stream from a URL (YouTube, RSS, …) |
| [OCP Media Classifiers](media-plugins.md#ovos-media-classifier) | `opm.media.classifier` | Recognize media intent + entities (artist, title, station, …) in an utterance. The alpha releases of [`ovos-ocp-pipeline-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin) depend on it. See the [Media Playback](media-plugins.md#ovos-media-classifier) page. **(alpha releases only)** |
| [Media Providers](ocp-pipeline.md#mediaprovider-plugins) | `opm.media.provider` | Search a media catalog for "play X". The [OCP pipeline](ocp-pipeline.md) loads them. They [replace OCP search skills](ovos-media.md#mediaprovider-plugins-replace-ocp-skills). **(alpha releases only)** |
| [Media Playback](media-plugins.md) | `opm.media.audio` / `.video` / `.web` | Backend players for [ovos-media](ovos-media.md) |
| [OCP Audio Plugin](ocp-audio-plugin.md) | `mycroft.plugin.audioservice` (legacy, no `opm.*` name) | The default playback engine inside [ovos-audio](https://github.com/OpenVoiceOS/ovos-audio) |
| [GUI Extensions](gui-service.md) | `opm.gui` | Legacy GUI service extensions. The stable [`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui) loads them. `ovos-gui` 1.6.0a1 and later load only [GUI adapters](gui-adapters.md). See [GUI status](gui-status.md) for the state of the GUI stack, [the GUI protocol](gui-protocol.md), [ovos-shell](ovos-shell.md), [Qt5 GUI](qt5-gui.md), and [homescreens](homescreen.md) |
| [GUI Adapters](gui-adapters.md) | `opm.gui_adapter` **(alpha releases only)** | Render backends for the GUI. The two adapters of the OpenVoiceOS project are not on PyPI. The third-party [`ovos-gui-plugin-visage`](https://pypi.org/project/ovos-gui-plugin-visage/) is. See the [GUI Adapters](gui-adapters.md) page. |

## AI Agents & Personas

About 34 plugins in the catalog, across agent engines, persona-memory backends, agent tools, and
bundled personas.

!!! warning "Alpha channel only"
    Of the `opm.agents.*` groups, the stable `ovos-plugin-manager` has only memory and the
    multimodal adapter. Agent engines and agent tools need the alpha releases. Persona memory
    plugins need them too: the stable `ovos-persona` loads no memory plugin.

| Type | Entry point | What it does |
|---|---|---|
| [Agent Engines](agent-plugins.md) | `opm.agents.*` | Chat / retrieval / summarizer / reranker brains |
| [Persona Memory](persona-memory.md) | `opm.agents.memory` | What a persona remembers between turns |
| [Agent Tools](tool-plugins.md) | `opm.agents.toolbox` | Give an agent callable tools |
| [Personas](personas.md) | `opm.plugin.persona` | Bundle engines into a conversational identity |

## System & Hardware

About 20 PHAL plugins in the catalog.

| Type | Entry point | What it does |
|---|---|---|
| [PHAL](phal.md) (Platform/Hardware Abstraction Layer) | `opm.phal` / `opm.phal.admin` | Hardware and platform integrations |

## Other plugin types

These plugin types are defined by the Plugin Manager but have no dedicated catalog
page here. See [Plugin Types Reference](plugin-types-reference.md#plugin-types) for their
entry-point group and template base class:

- **Voice Clone** (`opm.vc`): converts speech audio to the voice of a reference speaker (alpha
  releases only)
- **Audio→IPA** (`opm.audio2ipa`): transcribes audio directly to phonemes (IPA)
- **Embeddings** (`opm.embeddings`, plus `opm.embeddings.text` / `.voice` / `.image` / `.face`):
  generic and modality-specific embedding backends
- **Knowledge Triples** (`opm.triples`): extracts subject-predicate-object triples from text
- **Text analysis** (`opm.keywords`, `opm.segmentation`, `opm.tokenization`, `opm.postag`):
  keyword extraction, utterance segmentation, tokenization and part-of-speech tagging
- **Control panel page** (`opm.control_panel.page`): adds a page to the control panel (alpha
  releases only)
- **Skill** (`opm.skill`): a voice application, see [Skills Overview](skills-overview.md)
- **Solvers** (`opm.solver.*`, `opm.coreference`): deprecated types. Do not use them in a new plugin

For the full machine-readable list of plugin types and template base classes, see the
**[Plugin Types Reference](plugin-types-reference.md#plugin-types)** table.

To create your own plugin, see the development page for its type:
[Microphone](mic-plugin-development.md), [Wake word](wake-word-plugin-development.md),
[STT](stt-plugin-development.md), [TTS](tts-plugin-development.md),
[Transformers](transformer-plugin-development.md),
[Pipeline matchers](pipeline-plugin-authoring.md), [OCP extractors](ocp-plugin-development.md),
[Media playback](media-plugin-development.md), [Agent engines](building-agent-plugins.md) or
[PHAL](phal-authoring.md). These pages hold their own example:
[VAD](vad-plugins.md#creating-your-own-vad-plugin), [Wake-word Verifiers](ww-verifier.md),
[G2P](g2p-plugins.md#creating-your-own-plugin),
[Translation](translation-plugins.md#creating-your-own-plugin),
[Utterance Transformers](utterance-transformers.md#writing-your-own-utterance-transformer),
[GUI Adapters](gui-adapters.md#writing-a-custom-adapter) and [Agent Tools](tool-plugins.md).

---
**Read next:** [Choosing Plugins](choosing-plugins.md)
**Related:** [Plugin Arena](plugin-arena.md) · [Plugin Manager](plugin-manager.md) · [Maturity Scale](maturity.md) · [Glossary](glossary.md)

**Source:** [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) · [ovos-media](https://github.com/OpenVoiceOS/ovos-media)
