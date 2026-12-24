# OVOS Repository Index
<!-- agent-hint
covers: the public repositories of the OpenVoiceOS GitHub organization, by category, with what each one does and what loads it
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/__init__.py, OpenVoiceOS/ovos-core:ovos_core/transformers.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-persona:ovos_persona/solvers.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: deprecated-repos.md
-->

!!! abstract "In a nutshell"
    OVOS is a large ecosystem of small, focused repositories: core services, plus hundreds of swappable [plugins](plugins-index.md) and [skills](skills-overview.md). The map below lists **public**, non-archived repositories in the [OpenVoiceOS GitHub organization](https://github.com/OpenVoiceOS), grouped by what it does. For each one: why it exists, what it does, and which part of the stack consumes it. The page also lists some archived repositories, marked **Archived.** See [Deprecated & Archived Repositories](deprecated-repos.md).

To list every public, non-archived repository in the [`OpenVoiceOS`](https://github.com/OpenVoiceOS) organization, run `gh repo list OpenVoiceOS --visibility public --no-archived --limit 1000`. Browse them by category below. Click any name to open it on GitHub. Entries marked ⚠️ are experimental or pre-release. Read the repository's own README before you adopt them. An entry names the `opm.*` group of a plugin. The stable release of some plugins registers under the legacy name of that group (`mycroft.plugin.*`, `neon.plugin.*` or `ovos.plugin.*`), and the plugin manager loads it as the same plugin type, unless the entry says otherwise.

!!! warning "Alpha channel only"
    These packages have no stable release. Install them with `pip install -U --pre <name>`: `ovos-control-panel`, `ovos-google-translate-plugin`, `ovos-localize`, `ovos-markov-pipeline-plugin`, `ovos-media`, `ovos-media-classifier`, `ovos-media-plugin-cli`, `ovos-media-plugin-ffplay`, `ovos-media-plugin-mass`, `ovos-media-plugin-mplayer`, `ovos-media-plugin-mpv`, `ovos-media-plugin-vlc`, `ovos-messagebus-chat-plugin`, `ovos-microphone-plugin-pyaudio`, `ovos-PHAL-plugin-app-launcher`, `ovos-PHAL-plugin-gpsd`, `ovos-phal-plugin-sj201-leds`, `ovos-PHAL-plugin-tools`, `ovos-PHAL-sensors`, `ovos-plugin-linguonnx`, `ovos-qdrant-embeddings-plugin`, `ovos-spec-tools`, `ovos-stt-plugin-azure`, `ovos-tts-plugin-beepspeak`, `ovos-tts-plugin-omnivoice`, `ovos-voice-embeddings-plugin`, `ovos-wikipedia-plugin`, `ovos-wolfram-alpha-plugin`, `ovos-ww-plugin-efficientword-net`, `ovos-ww-plugin-local-wake`, `ovos-ww-plugin-microwakeword` and `ovos-ww-verifier-plugin-speaker`.

    No stable `ovos-persona` release loads chat or retrieval plugins from the `opm.agents.*` groups. To use such a plugin in a persona, install `ovos-persona` with `--pre` too.

!!! warning "Not on PyPI"
    These packages have no PyPI release. Install them from their repository: `ovos-coreferee-plugin`, `ovos-legacy-mycroft-gui-plugin`, `ovos-PHAL-plugin-termux`, `ovos-stt-plugin-coreml`, `ovos-tts-transformer-audiosr`, `ovos_tts_transformer_FlashSR`, `ovos_tts_transformer_NovaSR`, `ovos-vad-plugin-vadonnx` and `ovos-ww-plugin-wakewordlab`.

??? note "Alphabetical index (all repos)"
    | Repo | Description | Category |
    |---|---|---|
    | [.github](https://github.com/OpenVoiceOS/.github) | The organization-wide `.github` repository: issue/PR templates and the profile README... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [aiy-bonnet-dkms](https://github.com/OpenVoiceOS/aiy-bonnet-dkms) | ⚠️ Linux 6.12 DKMS drivers for the Google AIY Vision Bonnet, with patterns for its LED and... | [Hardware / OS images](#hardware-os-images-16) |
    | [architecture](https://github.com/OpenVoiceOS/architecture) | Formal, implementation-agnostic specifications for the voice-OS application binary... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [beta-technical-manual](https://github.com/OpenVoiceOS/beta-technical-manual) | The beta technical manual: the working copy of the developer documentation, kept in step with... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [buildroot](https://github.com/OpenVoiceOS/buildroot) | Buildroot is a simple, efficient and easy-to-use tool to generate embedded Linux systems... | [Hardware / OS images](#hardware-os-images-16) |
    | [DrQA](https://github.com/OpenVoiceOS/DrQA) | A PyTorch implementation of the "Reading Wikipedia to Answer Open-Domain Questions"... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [gh-automations](https://github.com/OpenVoiceOS/gh-automations) | Reusable GitHub Actions workflows and Python scripts for the OpenVoiceOS ecosystem. | [Tooling & CI](#tooling-ci-17) |
    | [intent-test-set](https://github.com/OpenVoiceOS/intent-test-set) | A curated dataset of labeled utterances for benchmarking intent pipeline plugins against... | [Pipeline / Intent plugins](#pipeline-intent-plugins-11) |
    | [kw-template-matcher](https://github.com/OpenVoiceOS/kw-template-matcher) | A standalone template-expansion and fuzzy-matching utility: it expands templates with... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [linha-fina](https://github.com/OpenVoiceOS/linha-fina) | An SVM-based intent engine that adds and removes intents at run time without retraining... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [message_spec](https://github.com/OpenVoiceOS/message_spec) | Reference material describing OVOS messagebus message shapes. Superseded in practice by... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [mycroft-classic-listener](https://github.com/OpenVoiceOS/mycroft-classic-listener) | The original Mycroft-core listener, adapted to run on OVOS packages. Kept... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [mycroft-gui-qt6](https://github.com/OpenVoiceOS/mycroft-gui-qt6) | A Qt6 port of the Qt5 Mycroft GUI client, aiming for full feature parity. Acts as a GUI... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [mycroft-mark1-dkms](https://github.com/OpenVoiceOS/mycroft-mark1-dkms) | ⚠️ Linux DKMS drivers for the Mycroft Mark 1: eyes, mouth, button and audio... | [Hardware / OS images](#hardware-os-images-16) |
    | [mycroft-mark1-firmware](https://github.com/OpenVoiceOS/mycroft-mark1-firmware) | This repository holds the code run on the Arduino within a Mycroft unit. It manages the... | [Hardware / OS images](#hardware-os-images-16) |
    | [mycroft-sj201-dkms](https://github.com/OpenVoiceOS/mycroft-sj201-dkms) | ⚠️ Linux DKMS drivers for the SJ201 board of the Mycroft Mark II: LED ring, microphones and... | [Hardware / OS images](#hardware-os-images-16) |
    | [nebulento](https://github.com/OpenVoiceOS/nebulento) | A lightweight fuzzy-matching intent parser built on rapidfuzz. Available as an... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ngi0-notebooks](https://github.com/OpenVoiceOS/ngi0-notebooks) | Notebooks that train and measure wake words and text-to-speech voices for OVOS. Each notebook... | [Tooling & CI](#tooling-ci-17) |
    | [OpenVoiceOS](https://github.com/OpenVoiceOS/OpenVoiceOS) | The organization's release tracker - high-level release notes across the ecosystem's many... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-a2a-agent-plugin](https://github.com/OpenVoiceOS/ovos-a2a-agent-plugin) | An OVOS ChatEngine plugin that lets an ovos-persona delegate its reasoning to any... | [Agent Engine plugins](#agent-engine-plugins-10) |
    | [ovos-adapt-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-adapt-pipeline-plugin) | The Adapt Intent Parser is a flexible and extensible intent definition and determination... | [Pipeline / Intent plugins](#pipeline-intent-plugins-11) |
    | [ovos-agentic-loop](https://github.com/OpenVoiceOS/ovos-agentic-loop) | Agent-loop ChatEngine plugins for OVOS. Implements eight agentic reasoning patterns... | [Agent Engine plugins](#agent-engine-plugins-10) |
    | [ovos-audio](https://github.com/OpenVoiceOS/ovos-audio) | The "mouth" of the OVOS assistant: it handles text-to-speech generation and audio... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-audio-transformer-plugin-bandpass](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-bandpass) | An audio transformer that band-pass filters captured speech before STT, attenuating... | [Transformer plugins](#transformer-plugins-8) |
    | [ovos-audio-transformer-plugin-ggwave](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-ggwave) | Audio transformer plugin wrapping ggwave (data-over-sound) so OVOS can receive audio QR... | [Transformer plugins](#transformer-plugins-8) |
    | [ovos-audio-transformer-plugin-speechbrain-langdetect](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-speechbrain-langdetect) | spoken language detector for ovos. | [Transformer plugins](#transformer-plugins-8) |
    | [ovos-bidirectional-translation-plugin](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin) | Early-stage - bundles an utterance-transformer and a dialog-transformer plugin that... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-blogs](https://github.com/OpenVoiceOS/ovos-blogs) | This is the existing blog-starter plus TypeScript. | [Project infrastructure (web/blog)](#project-infrastructure-webblog-4) |
    | [ovos-buildroot](https://github.com/OpenVoiceOS/ovos-buildroot) | A minimalistic Linux OS bringing the open source voice assistant ovos-core to embedded,... | [Hardware / OS images](#hardware-os-images-16) |
    | [ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client) | A Python client for the OVOS messagebus. Connect to OVOS, emit messages, and react to... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-busmon](https://github.com/OpenVoiceOS/ovos-busmon) | Live monitor, capture, and injection tool for the OpenVoiceOS messagebus. Stream every... | [Tooling & CI](#tooling-ci-17) |
    | [ovos-chromadb-embeddings-plugin](https://github.com/OpenVoiceOS/ovos-chromadb-embeddings-plugin) | A ChromaDB-backed vector-store plugin implementing the `EmbeddingsDB` interface. Loaded... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-color-parser](https://github.com/OpenVoiceOS/ovos-color-parser) | Turn natural-language color descriptions into color objects, and color objects back into... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-common-query-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin) | The OVOS Common Query Framework is designed to answer questions by gathering answers from... | [Pipeline / Intent plugins](#pipeline-intent-plugins-11) |
    | [ovos-config](https://github.com/OpenVoiceOS/ovos-config) | helper package to interact with mycroft config. Core runtime component of the OVOS stack.... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-control-panel](https://github.com/OpenVoiceOS/ovos-control-panel) | A local web UI that runs on an OVOS device. It shows device health, changes settings, installs... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-core](https://github.com/OpenVoiceOS/ovos-core) | The skills and intents service. It loads the skills, matches each utterance to an intent... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-coreferee-plugin](https://github.com/OpenVoiceOS/ovos-coreferee-plugin) | Coreference resolution plugin built on spaCy and coreferee. It rewrites text so pronouns point... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-datasets](https://github.com/OpenVoiceOS/ovos-datasets) | Text datasets for OVOS: OCP entities, media types and sentences, utterance tags... | [Datasets & Models](#datasets-models-3) |
    | [ovos-date-parser](https://github.com/OpenVoiceOS/ovos-date-parser) | Parse and format dates, times and durations. To read them, call chronologia... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-ddg-plugin](https://github.com/OpenVoiceOS/ovos-ddg-plugin) | A DuckDuckGo Instant Answers plugin. Registers a retrieval engine... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-dialog-normalizer-plugin](https://github.com/OpenVoiceOS/ovos-dialog-normalizer-plugin) | A dialog-transformer plugin that normalizes the text OVOS is about to speak (expanding... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener) | The OVOS speech-recognition daemon: it owns the microphone, wake-word detection,... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-docker](https://github.com/OpenVoiceOS/ovos-docker) | Dockerfiles, Buildx Bake configuration and compose files for the OVOS container images... | [Tooling & CI](#tooling-ci-17) |
    | [ovos-docker-stt](https://github.com/OpenVoiceOS/ovos-docker-stt) | Docker/Podman compose files that run an OVOS STT plugin as a standalone speech-to-text... | [Tooling & CI](#tooling-ci-17) |
    | [ovos-docker-tts](https://github.com/OpenVoiceOS/ovos-docker-tts) | Docker/Podman compose files that run an OVOS TTS plugin as a standalone text-to-speech... | [Tooling & CI](#tooling-ci-17) |
    | [ovos-docker-tx](https://github.com/OpenVoiceOS/ovos-docker-tx) | Docker/Podman compose files that run an OVOS translation plugin as a standalone... | [Tooling & CI](#tooling-ci-17) |
    | [ovos-docs-viewer](https://github.com/OpenVoiceOS/ovos-docs-viewer) | in terminal docs viewer. | [Tooling & CI](#tooling-ci-17) |
    | [ovos-document-chunkers](https://github.com/OpenVoiceOS/ovos-document-chunkers) | A Python library that splits plain text, Markdown, HTML, PDF, DOC and DOCX documents into... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-eot-plugin-cuelight](https://github.com/OpenVoiceOS/ovos-eot-plugin-cuelight) | ⚠️ Experimental. An end-of-turn plugin that wraps CueLight, an English-only turn... | [VAD plugins](#vad-plugins-5) |
    | [ovos-flashrank-reranker-plugin](https://github.com/OpenVoiceOS/ovos-flashrank-reranker-plugin) | Reranker plugins built on FlashRank. As a multiple-choice solver, it picks the best answer... | [Agent Engine plugins](#agent-engine-plugins-10) |
    | [ovos-gguf-plugin](https://github.com/OpenVoiceOS/ovos-gguf-plugin) | A unified GGUF/llama-cpp-python wrapper providing chat, summarization, dialog rewriting,... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-good-manners-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-good-manners-pipeline-plugin) | ⚠️ Being rewritten from a Mycroft skill. A pipeline plugin that observes each utterance... | [Pipeline / Intent plugins](#pipeline-intent-plugins-11) |
    | [ovos-google-translate-plugin](https://github.com/OpenVoiceOS/ovos-google-translate-plugin) | The plugin is used in a wider context to translate utterances/texts on demand (e.g. from... | [Translation plugins](#translation-plugins-7) |
    | [ovos-gui](https://github.com/OpenVoiceOS/ovos-gui) | GUI messagebus service, manages GUI state and implements the gui protocol. Core runtime... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-gui-api-client](https://github.com/OpenVoiceOS/ovos-gui-api-client) | The client library for GUI and enclosure messages. `GUIInterface` sends GUI data as page... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-hardware-helpers](https://github.com/OpenVoiceOS/ovos-hardware-helpers) | A small library to help with specific hardware. | [Hardware / OS images](#hardware-os-images-16) |
    | [ovos-hierarchical-knn-pipeline](https://github.com/OpenVoiceOS/ovos-hierarchical-knn-pipeline) | An intent matching pipeline for OpenVoiceOS (OVOS), powered by a two-stage hierarchical... | [Pipeline / Intent plugins](#pipeline-intent-plugins-11) |
    | [ovos-hivemind-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-hivemind-pipeline-plugin) | Sends an utterance that reaches it in the pipeline to a remote HiveMind server... | [Pipeline / Intent plugins](#pipeline-intent-plugins-11) |
    | [ovos-i2c-detection](https://github.com/OpenVoiceOS/ovos-i2c-detection) | A small repo containing auto-detection scripts for i2c devices. | [Hardware / OS images](#hardware-os-images-16) |
    | [ovos-i2csound](https://github.com/OpenVoiceOS/ovos-i2csound) | Script for i2c HAT detection and configuration on a Raspberry Pi. | [Hardware / OS images](#hardware-os-images-16) |
    | [ovos-installer](https://github.com/OpenVoiceOS/ovos-installer) | Installer for Open Voice OS (OVOS) and HiveMind on Linux and macOS. Supports interactive... | [Tooling & CI](#tooling-ci-17) |
    | [ovos-landing-page](https://github.com/OpenVoiceOS/ovos-landing-page) | A community-driven, open-source AI voice platform. | [Project infrastructure (web/blog)](#project-infrastructure-webblog-4) |
    | [ovos-lang-detector-classics-plugin](https://github.com/OpenVoiceOS/ovos-lang-detector-classics-plugin) | Language detectors built on CLD2, CLD3, fastlang and langdetect, plus a voting detector... | [Translation plugins](#translation-plugins-7) |
    | [ovos-lang-detector-fasttext-plugin](https://github.com/OpenVoiceOS/ovos-lang-detector-fasttext-plugin) | fasttext-language-identification is the companion language detector for the NLLB model. | [Translation plugins](#translation-plugins-7) |
    | [ovos-lang-parser](https://github.com/OpenVoiceOS/ovos-lang-parser) | Map spoken and written language names to standard IETF/BCP-47 language codes - and back -... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-legacy-mycroft-gui-plugin](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin) | Reference `opm.gui_adapter` implementation: renders OVOS SYSTEM_* templates over the legacy mycroft-gui Qt protocol for existing Qt clients | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-localize](https://github.com/OpenVoiceOS/ovos-localize) | A GitHub-native localization platform purpose-built for OVOS skill and plugin locale... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-m2v-pipeline](https://github.com/OpenVoiceOS/ovos-m2v-pipeline) | An intent matching pipeline for OpenVoiceOS (OVOS), powered by the Model2Vec model for... | [Pipeline / Intent plugins](#pipeline-intent-plugins-11) |
    | [ovos-mark1-utils](https://github.com/OpenVoiceOS/ovos-mark1-utils) | small library to interact with a Mycroft Mark1 faceplate via the messagebus. | [Hardware / OS images](#hardware-os-images-16) |
    | [ovos-markov-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-markov-pipeline-plugin) | An intent pipeline plugin that trains one word-level Markov chain per intent and picks... | [Pipeline / Intent plugins](#pipeline-intent-plugins-11) |
    | [ovos-media](https://github.com/OpenVoiceOS/ovos-media) | **Work in progress** - pre-release software, under active development and not yet... | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-classifier](https://github.com/OpenVoiceOS/ovos-media-classifier) | a self-describing, pluggable media-intent classifier, deployed as a dependency of ovos-ocp-pipeline-plugin... | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-plugin-chromecast](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast) | chromecast plugin for ovos-audio and ovos-media. | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-plugin-cli](https://github.com/OpenVoiceOS/ovos-media-plugin-cli) | A generic command-line playback backend: it shells out to any CLI media player, or... | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-plugin-ffplay](https://github.com/OpenVoiceOS/ovos-media-plugin-ffplay) | A playback backend plugin wrapping ffplay (the FFmpeg player). Loaded by ovos-media (or... | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-plugin-mass](https://github.com/OpenVoiceOS/ovos-media-plugin-mass) | Music Assistant playback backend. It controls Music Assistant players and plays the... | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-plugin-mplayer](https://github.com/OpenVoiceOS/ovos-media-plugin-mplayer) | Mplayer plugin for ovos-media. | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-plugin-mpv](https://github.com/OpenVoiceOS/ovos-media-plugin-mpv) | An audio/video backend plugin that drives the MPV media player, with play/pause/stop/seek... | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-plugin-spotify](https://github.com/OpenVoiceOS/ovos-media-plugin-spotify) | spotify plugin for ovos-audio and ovos-media. | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-plugin-vlc](https://github.com/OpenVoiceOS/ovos-media-plugin-vlc) | vlc plugin for ovos-media. | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-provider-bandcamp](https://github.com/OpenVoiceOS/ovos-media-provider-bandcamp) | OVOS MediaProvider plugin for Bandcamp (replaces ovos-skill-bandcamp). | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-provider-local](https://github.com/OpenVoiceOS/ovos-media-provider-local) | OVOS MediaProvider plugin for locally stored media files. | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-provider-mass](https://github.com/OpenVoiceOS/ovos-media-provider-mass) | OVOS MediaProvider plugin for Music Assistant (replaces ovos-skill-music-assistant). | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-provider-news](https://github.com/OpenVoiceOS/ovos-media-provider-news) | OVOS MediaProvider plugin for broadcast news feeds (replaces ovos-skill-news). | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-provider-pyradios](https://github.com/OpenVoiceOS/ovos-media-provider-pyradios) | OVOS MediaProvider plugin for radio-browser/pyradios (replaces ovos-skill-pyradios). | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-provider-somafm](https://github.com/OpenVoiceOS/ovos-media-provider-somafm) | OVOS MediaProvider plugin for SomaFM (replaces ovos-skill-somafm). | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-provider-soundcloud](https://github.com/OpenVoiceOS/ovos-media-provider-soundcloud) | OVOS MediaProvider plugin for SoundCloud (replaces ovos-skill-soundcloud). | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-provider-spotify](https://github.com/OpenVoiceOS/ovos-media-provider-spotify) | OVOS MediaProvider plugin for Spotify (replaces the search half of ovos-skill-spotify). | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-provider-tunein](https://github.com/OpenVoiceOS/ovos-media-provider-tunein) | OVOS MediaProvider plugin for TuneIn (replaces ovos-skill-tunein). | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-provider-youtube](https://github.com/OpenVoiceOS/ovos-media-provider-youtube) | OVOS MediaProvider plugin for YouTube (replaces ovos-skill-youtube). | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-media-provider-youtube-music](https://github.com/OpenVoiceOS/ovos-media-provider-youtube-music) | OVOS MediaProvider plugin for YouTube Music (replaces ovos-skill-youtube-music). | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-memory-plugins](https://github.com/OpenVoiceOS/ovos-memory-plugins) | Give your OpenVoiceOS persona a memory. Loaded by ovos-persona as the memory of a persona. | [Agent Engine plugins](#agent-engine-plugins-10) |
    | [ovos-messagebus](https://github.com/OpenVoiceOS/ovos-messagebus) | messagebus service, the nervous system of OpenVoiceOS. Core runtime component of the OVOS... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-messagebus-chat-plugin](https://github.com/OpenVoiceOS/ovos-messagebus-chat-plugin) | A ChatEngine agent plugin (`opm.agents.chat`) that proxies chat turns through a connected... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-microphone-plugin-alsa](https://github.com/OpenVoiceOS/ovos-microphone-plugin-alsa) | OpenVoiceOS Microphone plugin. Registers under `opm.microphone`; loaded by... | [Microphone plugins](#microphone-plugins-4) |
    | [ovos-microphone-plugin-files](https://github.com/OpenVoiceOS/ovos-microphone-plugin-files) | OpenVoiceOS Microphone Files plugin. Registers under `opm.microphone`; loaded by... | [Microphone plugins](#microphone-plugins-4) |
    | [ovos-microphone-plugin-pyaudio](https://github.com/OpenVoiceOS/ovos-microphone-plugin-pyaudio) | OpenVoiceOS Microphone plugin. Registers under `opm.microphone`; loaded by... | [Microphone plugins](#microphone-plugins-4) |
    | [ovos-microphone-plugin-sounddevice](https://github.com/OpenVoiceOS/ovos-microphone-plugin-sounddevice) | Open Voice OS microphone plugin for python-sounddevice library. Registers under... | [Microphone plugins](#microphone-plugins-4) |
    | [ovos-number-parser](https://github.com/OpenVoiceOS/ovos-number-parser) | Convert numbers between digits and spoken words. To do this, call numtag... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-ocp-audio-plugin](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin) | OVOS Common Play is a full-fledged voice media player packaged as a mycroft audio plugin. | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-ocp-bandcamp-plugin](https://github.com/OpenVoiceOS/ovos-ocp-bandcamp-plugin) | allows OCP to play bandcamp urls, streams will be extracted at playback time. | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-ocp-files-plugin](https://github.com/OpenVoiceOS/ovos-ocp-files-plugin) | Packaging of the audio-metadata library for OVOS, adding MP4 support and a maintained... | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-ocp-m3u-plugin](https://github.com/OpenVoiceOS/ovos-ocp-m3u-plugin) | allows OCP to play .m3u playlist urls. | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-ocp-news-plugin](https://github.com/OpenVoiceOS/ovos-ocp-news-plugin) | allows OCP to play urls for some news providers, this plugin will extract the real stream... | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-ocp-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin) | OVOS plugin for specialized media handling. | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-ocp-rss-plugin](https://github.com/OpenVoiceOS/ovos-ocp-rss-plugin) | allows OCP to play rss feeds, the plugin will extract the first playable stream. | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-ocp-youtube-plugin](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin) | allows OCP to play youtube urls. | [Media / OCP plugins](#media-ocp-plugins-29) |
    | [ovos-openai-plugin](https://github.com/OpenVoiceOS/ovos-openai-plugin) | Provides OpenAI-Chat-Completions-compatible solver/persona plugins, usable against OpenAI... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-opendata-server](https://github.com/OpenVoiceOS/ovos-opendata-server) | An optional FastAPI server that receives opt-in telemetry from OVOS devices... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-option-matcher-fuzzy-plugin](https://github.com/OpenVoiceOS/ovos-option-matcher-fuzzy-plugin) | A fuzzy-matching `OptionMatcherEngine` plugin, used to pick the closest matching item... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-org-website](https://github.com/OpenVoiceOS/ovos-org-website) | Test repo for ovos webpage. | [Project infrastructure (web/blog)](#project-infrastructure-webblog-4) |
    | [ovos-padatious-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-padatious-pipeline-plugin) | An efficient and agile neural network intent parser. | [Pipeline / Intent plugins](#pipeline-intent-plugins-11) |
    | [ovos-persona](https://github.com/OpenVoiceOS/ovos-persona) | The persona pipeline (the `PersonaService` class) brings multi-persona management to OpenVoiceOS (OVOS), enabling... | [Agent Engine plugins](#agent-engine-plugins-10) |
    | [ovos-persona-marketplace](https://github.com/OpenVoiceOS/ovos-persona-marketplace) | A gallery of ready-made persona configurations for ovos-persona. Users preview... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-persona-server](https://github.com/OpenVoiceOS/ovos-persona-server) | A single HTTP server that exposes one or more OVOS personas as eight concurrent API... | [Agent Engine plugins](#agent-engine-plugins-10) |
    | [ovos-PHAL](https://github.com/OpenVoiceOS/ovos-PHAL) | Plugin based Hardware Abstraction Layer. | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-alsa](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-alsa) | controls system volume with alsa. | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-app-launcher](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-app-launcher) | PHAL plugin for OpenVoiceOS that handles OS-level desktop application management on... | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-camera](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-camera) | This plugin allows users to interact with cameras using OpenCV or libcamera, take... | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-connectivity-events](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-connectivity-events) | Monitors network state and exposes it via messagebus. | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-dkms-patterns](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-dkms-patterns) | ⚠️ Shows the listener states on the pattern LEDs of the DKMS drivers for the SJ201, Mark 1... | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-dotstar](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-dotstar) | PHAL plugin driving DotStar-type LEDs on ReSpeaker 2/4/6/8-mic HATs and the Adafruit... | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-gpsd](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-gpsd) | Exposes location readings from the `gpsd` daemon (USB/serial GPS receivers) to the... | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-hotkeys](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-hotkeys) | plugin for Keyboard hotkeys, define key combos to trigger bus events. | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-ipgeo](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-ipgeo) | Autoconfigure default location based on ip address via ip-api.com. | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1) | handles integration with the Mycroft Mark1 hardware. | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-mk2-v6-fan-control](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk2-v6-fan-control) | **Archived.** PHAL plugin controlling the cooling fan on the Mycroft Mark II v6 development kit. | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-network-info](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-network-info) | ⚠️ A placeholder for a PHAL plugin that reports the IP addresses and Wi-Fi network of the... | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-network-manager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-network-manager) | Provides the network-management interface for NetworkManager-based systems, using `nmcli`... | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-oauth](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-oauth) | Early-stage - bridges the `oauth.*` bus messages so a skill can register an OAuth... | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-pulseaudio](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-pulseaudio) | controls system volume with pulseaudio. | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-system](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-system) | Provides system specific commands to OVOS. The dbus interface for this plugin is not yet... | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-termux](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-termux) | A PHAL plugin that translates volume, vibration and camera bus messages into `termux-api`... | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-tools](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-tools) | A PHAL (Platform / Hardware Abstraction Layer) service provider that exposes all... | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-plugin-wallpaper-manager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-wallpaper-manager) | This PHAL plugin provides a central wallpaper management interface for homescreens and... | [PHAL plugins](#phal-plugins-21) |
    | [ovos-PHAL-sensors](https://github.com/OpenVoiceOS/ovos-PHAL-sensors) | Expose sensor data from your OVOS device to various systems. | [PHAL plugins](#phal-plugins-21) |
    | [ovos-plugin-arena](https://github.com/OpenVoiceOS/ovos-plugin-arena) | A GitHub-native benchmarking and voting arena for OVOS plugins: reproducible benchmark scripts... | [Tooling & CI](#tooling-ci-17) |
    | [ovos-plugin-linguonnx](https://github.com/OpenVoiceOS/ovos-plugin-linguonnx) | One package with two plugins built on linguonnx: a language detector (`opm.lang.detect`) and a... | [Translation plugins](#translation-plugins-7) |
    | [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) | OPM can be used to load and create plugins for the OpenVoiceOS ecosystem! Core runtime... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-pydantic-models](https://github.com/OpenVoiceOS/ovos-pydantic-models) | Typed Pydantic v2 models for the messages of the OVOS messagebus, for message validation... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-qdrant-embeddings-plugin](https://github.com/OpenVoiceOS/ovos-qdrant-embeddings-plugin) | A Qdrant-backed vector-store plugin implementing the `EmbeddingsDB` interface, an... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-simple-listener](https://github.com/OpenVoiceOS/ovos-simple-listener) | A small alternative to ovos-dinkum-listener. It combines wake-word... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-skill-alerts](https://github.com/OpenVoiceOS/ovos-skill-alerts) | A skill to manage alarms, timers, reminders, events and todos and optionally sync them... | [Skills](#skills-53) |
    | [ovos-skill-application-launcher](https://github.com/OpenVoiceOS/ovos-skill-application-launcher) | Application Launcher. | [Skills](#skills-53) |
    | [ovos-skill-audio-recording](https://github.com/OpenVoiceOS/ovos-skill-audio-recording) | Record audio to file, requires ovos-dinkum-listener. | [Skills](#skills-53) |
    | [ovos-skill-bandcamp](https://github.com/OpenVoiceOS/ovos-skill-bandcamp) | **Archived.** Bandcamp skill for your hipster music needs; see [ovos-media-provider-bandcamp](https://github.com/OpenVoiceOS/ovos-media-provider-bandcamp). | [Skills](#skills-53) |
    | [ovos-skill-boot-finished](https://github.com/OpenVoiceOS/ovos-skill-boot-finished) | The Finished Booting skill provides notifications when OpenVoiceOS (OVOS) has fully... | [Skills](#skills-53) |
    | [ovos-skill-camera](https://github.com/OpenVoiceOS/ovos-skill-camera) | Camera skill for OpenVoiceOS, needs the companion plugin ovos-PHAL-plugin-camera or... | [Skills](#skills-53) |
    | [ovos-skill-cmd](https://github.com/OpenVoiceOS/ovos-skill-cmd) | A simple OVOS skill for running shell scripts and other commands. The commands execute... | [Skills](#skills-53) |
    | [ovos-skill-color-picker](https://github.com/OpenVoiceOS/ovos-skill-color-picker) | Look up colors by voice. Powered by ovos-color-parser. | [Skills](#skills-53) |
    | [ovos-skill-confucius-quotes](https://github.com/OpenVoiceOS/ovos-skill-confucius-quotes) | Quote from Confucius. | [Skills](#skills-53) |
    | [ovos-skill-count](https://github.com/OpenVoiceOS/ovos-skill-count) | CountSkill is a simple skill for Open Voice OS (OVOS) that counts from 1 to any... | [Skills](#skills-53) |
    | [ovos-skill-date-time](https://github.com/OpenVoiceOS/ovos-skill-date-time) | Get the time, date, day of the week. | [Skills](#skills-53) |
    | [ovos-skill-days-in-history](https://github.com/OpenVoiceOS/ovos-skill-days-in-history) | Informs you of historical tidbits about a given calendar day. | [Skills](#skills-53) |
    | [ovos-skill-ddg](https://github.com/OpenVoiceOS/ovos-skill-ddg) | Answer factual questions using DuckDuckGo Instant Answers. | [Skills](#skills-53) |
    | [ovos-skill-diagnostics](https://github.com/OpenVoiceOS/ovos-skill-diagnostics) | Retrieve system information such as CPU, memory, and language settings. | [Skills](#skills-53) |
    | [ovos-skill-dictation](https://github.com/OpenVoiceOS/ovos-skill-dictation) | continuously transcribes user speech to text file while enabled, made for... | [Skills](#skills-53) |
    | [ovos-skill-easter-eggs](https://github.com/OpenVoiceOS/ovos-skill-easter-eggs) | pop culture references skill. | [Skills](#skills-53) |
    | [ovos-skill-fallback-unknown](https://github.com/OpenVoiceOS/ovos-skill-fallback-unknown) | Capture unrecognized Utterances. | [Skills](#skills-53) |
    | [ovos-skill-fuster-quotes](https://github.com/OpenVoiceOS/ovos-skill-fuster-quotes) | A skill that answers questions about Joan Fuster, a Valencian essayist, poet, and... | [Skills](#skills-53) |
    | [ovos-skill-ggwave](https://github.com/OpenVoiceOS/ovos-skill-ggwave) | Voice interface for ggwave plugin. | [Skills](#skills-53) |
    | [ovos-skill-hello-world](https://github.com/OpenVoiceOS/ovos-skill-hello-world) | Introductory Skill so that Skill Authors can see how an OVOS Skill is put together. | [Skills](#skills-53) |
    | [ovos-skill-homescreen](https://github.com/OpenVoiceOS/ovos-skill-homescreen) | **Archived**, see [Deprecated repositories](deprecated-repos.md). The home screen is the central place for all your tasks. It is the first thing you will... | [Skills](#skills-53) |
    | [ovos-skill-icanhazdadjokes](https://github.com/OpenVoiceOS/ovos-skill-icanhazdadjokes) | A skill that tells dad jokes on request, sourced from the icanhazdadjoke.com API. | [Skills](#skills-53) |
    | [ovos-skill-ip](https://github.com/OpenVoiceOS/ovos-skill-ip) | Network connection information. | [Skills](#skills-53) |
    | [ovos-skill-iss-location](https://github.com/OpenVoiceOS/ovos-skill-iss-location) | Track the location of the ISS. | [Skills](#skills-53) |
    | [ovos-skill-laugh](https://github.com/OpenVoiceOS/ovos-skill-laugh) | Makes your voice assistant laugh like a maniac. | [Skills](#skills-53) |
    | [ovos-skill-local-media](https://github.com/OpenVoiceOS/ovos-skill-local-media) | **Archived.** File Browser For Open Voice OS; see [ovos-media-provider-local](https://github.com/OpenVoiceOS/ovos-media-provider-local). | [Skills](#skills-53) |
    | [ovos-skill-mark1-ctrl](https://github.com/OpenVoiceOS/ovos-skill-mark1-ctrl) | Controls the enclosure api vocally. | [Skills](#skills-53) |
    | [ovos-skill-moviemaster](https://github.com/OpenVoiceOS/ovos-skill-moviemaster) | OVOS skill to query The Movie Database (TMDb) about movies. | [Skills](#skills-53) |
    | [ovos-skill-naptime](https://github.com/OpenVoiceOS/ovos-skill-naptime) | Put the assistant to sleep when you don't want to be disturbed. | [Skills](#skills-53) |
    | [ovos-skill-news](https://github.com/OpenVoiceOS/ovos-skill-news) | **Deprecated.** News Streams catalog; see [ovos-media-provider-news](https://github.com/OpenVoiceOS/ovos-media-provider-news). | [Skills](#skills-53) |
    | [ovos-skill-number-facts](https://github.com/OpenVoiceOS/ovos-skill-number-facts) | Facts about numbers. | [Skills](#skills-53) |
    | [ovos-skill-parrot](https://github.com/OpenVoiceOS/ovos-skill-parrot) | Turn OpenVoiceOS into a echoing parrot! | [Skills](#skills-53) |
    | [ovos-skill-personal](https://github.com/OpenVoiceOS/ovos-skill-personal) | Learn history and personality of the assistant. | [Skills](#skills-53) |
    | [ovos-skill-pokepedia](https://github.com/OpenVoiceOS/ovos-skill-pokepedia) | A child-friendly OpenVoiceOS (OVOS) skill that allows users to query Pokémon data via... | [Skills](#skills-53) |
    | [ovos-skill-pyradios](https://github.com/OpenVoiceOS/ovos-skill-pyradios) | **Deprecated.** OCP skill for Pyradios, a client for the Radio Browser API; see [ovos-media-provider-pyradios](https://github.com/OpenVoiceOS/ovos-media-provider-pyradios). | [Skills](#skills-53) |
    | [ovos-skill-randomness](https://github.com/OpenVoiceOS/ovos-skill-randomness) | A skill for all kinds of chance - make a choice, roll a die, flip a coin, pick between... | [Skills](#skills-53) |
    | [ovos-skill-screenshot](https://github.com/OpenVoiceOS/ovos-skill-screenshot) | Take screenshots by voice. | [Skills](#skills-53) |
    | [ovos-skill-somafm](https://github.com/OpenVoiceOS/ovos-skill-somafm) | **Deprecated.** OCP skill for SomaFM; see [ovos-media-provider-somafm](https://github.com/OpenVoiceOS/ovos-media-provider-somafm). | [Skills](#skills-53) |
    | [ovos-skill-soundcloud](https://github.com/OpenVoiceOS/ovos-skill-soundcloud) | **Archived.** soundcloud skill for OCP; see [ovos-media-provider-soundcloud](https://github.com/OpenVoiceOS/ovos-media-provider-soundcloud). | [Skills](#skills-53) |
    | [ovos-skill-speedtest](https://github.com/OpenVoiceOS/ovos-skill-speedtest) | Ask OVOS to run a simple speedtest. | [Skills](#skills-53) |
    | [ovos-skill-spelling](https://github.com/OpenVoiceOS/ovos-skill-spelling) | Let OVOS help you spell words. | [Skills](#skills-53) |
    | [ovos-skill-spotify](https://github.com/OpenVoiceOS/ovos-skill-spotify) | **Archived.** OCP skill for spotify; see [ovos-media-provider-spotify](https://github.com/OpenVoiceOS/ovos-media-provider-spotify). | [Skills](#skills-53) |
    | [ovos-skill-tunein](https://github.com/OpenVoiceOS/ovos-skill-tunein) | **Archived.** OCP skill for TuneIn; see [ovos-media-provider-tunein](https://github.com/OpenVoiceOS/ovos-media-provider-tunein). | [Skills](#skills-53) |
    | [ovos-skill-volume](https://github.com/OpenVoiceOS/ovos-skill-volume) | Control the volume of your system. | [Skills](#skills-53) |
    | [ovos-skill-wallpapers](https://github.com/OpenVoiceOS/ovos-skill-wallpapers) | Skill that fetches and sets desktop wallpapers from wallhaven.cc by voice command. | [Skills](#skills-53) |
    | [ovos-skill-weather](https://github.com/OpenVoiceOS/ovos-skill-weather) | Weather conditions and forecasts. | [Skills](#skills-53) |
    | [ovos-skill-wikihow](https://github.com/OpenVoiceOS/ovos-skill-wikihow) | How to do nearly everything. | [Skills](#skills-53) |
    | [ovos-skill-wikipedia](https://github.com/OpenVoiceOS/ovos-skill-wikipedia) | Wikipedia skill for OpenVoiceOS. Adds a voice interface for Wikipedia search and retrieval. | [Skills](#skills-53) |
    | [ovos-skill-wolfie](https://github.com/OpenVoiceOS/ovos-skill-wolfie) | Wolfram Alpha skill for OpenVoiceOS. Adds a voice interface for Wolfram Alpha queries. | [Skills](#skills-53) |
    | [ovos-skill-word-of-the-day](https://github.com/OpenVoiceOS/ovos-skill-word-of-the-day) | Get Word of the Day from Dictionary.com., Dicionário Priberam, Portal das Palabras or... | [Skills](#skills-53) |
    | [ovos-skill-wordnet](https://github.com/OpenVoiceOS/ovos-skill-wordnet) | WordNet skill for OpenVoiceOS. Adds a voice interface for WordNet lookups. | [Skills](#skills-53) |
    | [ovos-skill-youtube](https://github.com/OpenVoiceOS/ovos-skill-youtube) | **Archived.** simple youtube skill for better-cps; see [ovos-media-provider-youtube](https://github.com/OpenVoiceOS/ovos-media-provider-youtube). | [Skills](#skills-53) |
    | [ovos-skill-youtube-music](https://github.com/OpenVoiceOS/ovos-skill-youtube-music) | **Deprecated.** Youtube Music OCP Skill; see [ovos-media-provider-youtube-music](https://github.com/OpenVoiceOS/ovos-media-provider-youtube-music). | [Skills](#skills-53) |
    | [OVOS-skills-store](https://github.com/OpenVoiceOS/OVOS-skills-store) | A community list where developers submit skills. It publishes a JSON feed... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-solver-BM25-plugin](https://github.com/OpenVoiceOS/ovos-solver-BM25-plugin) | Solver plugins that retrieve answers from a corpus of documents with the BM25 algorithm. They... | [Agent Engine plugins](#agent-engine-plugins-10) |
    | [ovos-solver-failure-plugin](https://github.com/OpenVoiceOS/ovos-solver-failure-plugin) | Extreme fallback, just complains it does not have a brain. Loaded by ovos-persona... | [Agent Engine plugins](#agent-engine-plugins-10) |
    | [ovos-solver-plugin-aiml](https://github.com/OpenVoiceOS/ovos-solver-plugin-aiml) | A rule-based chatbot answer engine for OVOS, using AIML pattern matching. Used by... | [Agent Engine plugins](#agent-engine-plugins-10) |
    | [ovos-solver-plugin-rivescript](https://github.com/OpenVoiceOS/ovos-solver-plugin-rivescript) | A rule-based chatbot answer engine for OVOS, using RiveScript pattern matching. Used by... | [Agent Engine plugins](#agent-engine-plugins-10) |
    | [ovos-spec-tools](https://github.com/OpenVoiceOS/ovos-spec-tools) | Reference implementation of the OVOS [formal specifications](architecture-specs.md) - the... | [Tooling & CI](#tooling-ci-17) |
    | [ovos-start](https://github.com/OpenVoiceOS/ovos-start) | The web setup wizard at start.openvoiceos.org: the user picks language, device and voice... | [Hardware / OS images](#hardware-os-images-16) |
    | [ovos-start-launcher](https://github.com/OpenVoiceOS/ovos-start-launcher) | The device-side launcher of OVOS Start. Its `v2.sh` script checks the wizard choices, starts... | [Hardware / OS images](#hardware-os-images-16) |
    | [ovos-stt-plugin-azure](https://github.com/OpenVoiceOS/ovos-stt-plugin-azure) | OpenVoiceOS plugin for Microsoft Azure. | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-plugin-chromium](https://github.com/OpenVoiceOS/ovos-stt-plugin-chromium) | A stt plugin for mycroft using the google chrome browser api. | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-plugin-citrinet](https://github.com/OpenVoiceOS/ovos-stt-plugin-citrinet) | OpenVoiceOS STT plugin for Nemo Citrinet. | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-plugin-coreml](https://github.com/OpenVoiceOS/ovos-stt-plugin-coreml) | STT plugin that runs speech recognition models on Apple devices with CoreML, on-device. One... | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-plugin-fasterwhisper](https://github.com/OpenVoiceOS/ovos-stt-plugin-fasterwhisper) | OpenVoiceOS STT plugin for Faster Whisper. | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-plugin-nemo](https://github.com/OpenVoiceOS/ovos-stt-plugin-nemo) | OpenVoiceOS STT plugin for Nemo, GPU is strongly recommended. | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-plugin-onnx-asr](https://github.com/OpenVoiceOS/ovos-stt-plugin-onnx-asr) | Offline STT plugin built on the `onnx-asr` library. It runs ASR models exported to ONNX, such... | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-plugin-pocketsphinx](https://github.com/OpenVoiceOS/ovos-stt-plugin-pocketsphinx) | STT plugin for CMU PocketSphinx, an offline recognizer. Registers under `opm.stt`; loaded by... | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-plugin-rover](https://github.com/OpenVoiceOS/ovos-stt-plugin-rover) | A meta STT engine that runs several STT backends in parallel and combines their transcripts... | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-plugin-sherpa-onnx](https://github.com/OpenVoiceOS/ovos-stt-plugin-sherpa-onnx) | Offline STT plugin built on Sherpa-ONNX from k2-fsa. It supports Transducer, Whisper,... | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-plugin-vosk](https://github.com/OpenVoiceOS/ovos-stt-plugin-vosk) | Mycroft STT plugin for Vosk. | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-plugin-wav2vec2](https://github.com/OpenVoiceOS/ovos-stt-plugin-wav2vec2) | OVOS plugin for Wav2Vec2. | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-plugin-whisper](https://github.com/OpenVoiceOS/ovos-stt-plugin-whisper) | STT plugin that runs Whisper models through the `transformers` library, optionally on a GPU.... | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-plugin-whisper-lm](https://github.com/OpenVoiceOS/ovos-stt-plugin-whisper-lm) | OpenVoiceOS STT plugin for Whisper-LM-transformers, KenLM and Large language model... | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-plugin-whispercpp](https://github.com/OpenVoiceOS/ovos-stt-plugin-whispercpp) | OpenVoiceOS STT plugin for whispercpp. | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-server](https://github.com/OpenVoiceOS/ovos-stt-server) | Wraps any OVOS STT plugin as a standalone HTTP microservice for speech-to-text and... | [STT plugins](#stt-plugins-17) |
    | [ovos-stt-server-plugin](https://github.com/OpenVoiceOS/ovos-stt-server-plugin) | A client-side STT plugin that forwards audio to a remote ovos-stt-server instance over... | [STT plugins](#stt-plugins-17) |
    | [ovos-systemd](https://github.com/OpenVoiceOS/ovos-systemd) | A legacy, unmaintained set of example systemd unit files written for the old... | [Hardware / OS images](#hardware-os-images-16) |
    | [ovos-technical-manual](https://github.com/OpenVoiceOS/ovos-technical-manual) | the OVOS project documentation is written and maintained by users just like you! | [Project infrastructure (web/blog)](#project-infrastructure-webblog-4) |
    | [ovos-test-harness](https://github.com/OpenVoiceOS/ovos-test-harness) | The executable conformance test framework for the specifications in the architecture... | [Tooling & CI](#tooling-ci-17) |
    | [ovos-tool-adapters](https://github.com/OpenVoiceOS/ovos-tool-adapters) | Bridges MCP (Model Context Protocol) and UTCP (Universal Tool Calling Protocol) servers... | [Pipeline / Intent plugins](#pipeline-intent-plugins-11) |
    | [ovos-tools](https://github.com/OpenVoiceOS/ovos-tools) | A grab-bag of helper scripts for developing, testing, and administering OVOS devices. | [Tooling & CI](#tooling-ci-17) |
    | [ovos-transcription-validator-plugin](https://github.com/OpenVoiceOS/ovos-transcription-validator-plugin) | An utterance transformer that asks an OpenAI-compatible LLM (OpenAI API, Ollama or a custom... | [Transformer plugins](#transformer-plugins-8) |
    | [ovos-translate-plugin-nllb](https://github.com/OpenVoiceOS/ovos-translate-plugin-nllb) | Language Plugin for NLLB200 language translator. | [Translation plugins](#translation-plugins-7) |
    | [ovos-translate-server](https://github.com/OpenVoiceOS/ovos-translate-server) | Wraps any OVOS translation/language-detection plugin as a standalone HTTP microservice.... | [Translation plugins](#translation-plugins-7) |
    | [ovos-translate-server-plugin](https://github.com/OpenVoiceOS/ovos-translate-server-plugin) | A client-side translation/language-detection plugin that forwards text to a remote... | [Translation plugins](#translation-plugins-7) |
    | [ovos-tts-plugin-ahotts](https://github.com/OpenVoiceOS/ovos-tts-plugin-ahotts) | OVOS TTS plugin for AhoTTS. | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-plugin-azure](https://github.com/OpenVoiceOS/ovos-tts-plugin-azure) | Text-to-speech through Microsoft Azure. Needs an Azure Speech resource and its API key... | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-plugin-beepspeak](https://github.com/OpenVoiceOS/ovos-tts-plugin-beepspeak) | OpenVoiceOS R2D2 TTS plugin. | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-plugin-coqui](https://github.com/OpenVoiceOS/ovos-tts-plugin-coqui) | OVOS TTS plugin for Coqui TTS. | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-plugin-cotovia](https://github.com/OpenVoiceOS/ovos-tts-plugin-cotovia) | OVOS TTS plugin for Cotovia TTS. | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-plugin-edge-tts](https://github.com/OpenVoiceOS/ovos-tts-plugin-edge-tts) | TTS plugin for OVOS based on Edge-TTS. | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-plugin-espeakNG](https://github.com/OpenVoiceOS/ovos-tts-plugin-espeakNG) | OpenVoiceOS TTS plugin for espeak-ng. | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-plugin-google-tx](https://github.com/OpenVoiceOS/ovos-tts-plugin-google-tx) | OVOS TTS plugin for gTTS. | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-plugin-lux](https://github.com/OpenVoiceOS/ovos-tts-plugin-lux) | **Archived**, see [Deprecated repositories](deprecated-repos.md). LuxTTS plugin for OpenVoiceOS voice assistant platform. | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-plugin-marytts](https://github.com/OpenVoiceOS/ovos-tts-plugin-marytts) | TTS Plugin for MaryTTS. | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-plugin-mimic](https://github.com/OpenVoiceOS/ovos-tts-plugin-mimic) | OVOS TTS plugin for Mimic. | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-plugin-omnivoice](https://github.com/OpenVoiceOS/ovos-tts-plugin-omnivoice) | A TTS plugin wrapping OmniVoice, a massively multilingual (600+... | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-plugin-pico](https://github.com/OpenVoiceOS/ovos-tts-plugin-pico) | OpenVoiceOS TTS plugin for PicoTTS. | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-plugin-polly](https://github.com/OpenVoiceOS/ovos-tts-plugin-polly) | Text-to-speech through Amazon Polly. Needs an Amazon Web Services access key. | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-plugin-SAM](https://github.com/OpenVoiceOS/ovos-tts-plugin-SAM) | OpenVoiceOS TTS plugin for S.A.M - Software Automatic Mouth. | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server) | Wraps any OVOS TTS plugin as a standalone microservice - a small, stateless FastAPI app... | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-server-plugin](https://github.com/OpenVoiceOS/ovos-tts-server-plugin) | A client-side TTS plugin that forwards text to a remote ovos-tts-server instance over... | [TTS plugins](#tts-plugins-18) |
    | [ovos-tts-transformer-audiosr](https://github.com/OpenVoiceOS/ovos-tts-transformer-audiosr) | An engine-agnostic TTS transformer that upscales the waveform from any TTS plugin to 48... | [Transformer plugins](#transformer-plugins-8) |
    | [ovos-tts-transformer-sox-plugin](https://github.com/OpenVoiceOS/ovos-tts-transformer-sox-plugin) | A TTS transformer that applies SoX (Sound eXchange) effects to the generated audio... | [TTS plugins](#tts-plugins-18) |
    | [ovos-typed-slots-transformer](https://github.com/OpenVoiceOS/ovos-typed-slots-transformer) | ⚠️ Early-stage. A typed-slots transformer that marks `number`, `date`, `duration`... | [Transformer plugins](#transformer-plugins-8) |
    | [ovos-ui-enclosure-protocol](https://github.com/OpenVoiceOS/ovos-ui-enclosure-protocol) | The consumer/listener half of the legacy Mark 1 hardware-enclosure protocol: it defines... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-utils](https://github.com/OpenVoiceOS/ovos-utils) | collection of simple utilities for use across the mycroft ecosystem. Core runtime... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-utterance-corrections-plugin](https://github.com/OpenVoiceOS/ovos-utterance-corrections-plugin) | An utterance-transformer plugin that applies user-defined find/replace corrections to STT... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-utterance-normalizer](https://github.com/OpenVoiceOS/ovos-utterance-normalizer) | An utterance-transformer plugin that normalizes recognized text (casing, punctuation,... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-utterance-plugin-cancel](https://github.com/OpenVoiceOS/ovos-utterance-plugin-cancel) | An utterance-transformer plugin that cancels an in-progress utterance when the user... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-vad-plugin-noise](https://github.com/OpenVoiceOS/ovos-vad-plugin-noise) | simple VAD plugin extracted from the old ovos-listener. Loaded by ovos-dinkum-listener... | [VAD plugins](#vad-plugins-5) |
    | [ovos-vad-plugin-silero](https://github.com/OpenVoiceOS/ovos-vad-plugin-silero) | Silero Voice Activity Detection (VAD) plugin. Registers under `opm.VAD`; loaded by... | [VAD plugins](#vad-plugins-5) |
    | [ovos-vad-plugin-vadonnx](https://github.com/OpenVoiceOS/ovos-vad-plugin-vadonnx) | VAD plugin that exposes every model of vadonnx; the `model` config key selects one. All models... | [VAD plugins](#vad-plugins-5) |
    | [ovos-vad-plugin-webrtcvad](https://github.com/OpenVoiceOS/ovos-vad-plugin-webrtcvad) | WebRTC VAD plugin for OpenVoiceOS. Loaded by ovos-dinkum-listener to decide when speech... | [VAD plugins](#vad-plugins-5) |
    | [ovos-voice-embeddings-plugin](https://github.com/OpenVoiceOS/ovos-voice-embeddings-plugin) | Voice embeddings plugin that turns a speech clip into a speaker embedding with speakeronnx.... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-wikipedia-plugin](https://github.com/OpenVoiceOS/ovos-wikipedia-plugin) | Wikipedia integration exposing both a retrieval engine for RAG pipelines and a tool-use... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-wolfram-alpha-plugin](https://github.com/OpenVoiceOS/ovos-wolfram-alpha-plugin) | Marked alpha upstream - Wolfram Alpha integration providing a retrieval engine and an... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-wordnet-plugin](https://github.com/OpenVoiceOS/ovos-wordnet-plugin) | Exposes WordNet as a retrieval engine and an agent toolbox with lookup tools... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop) | Base classes, decorators, and helpers for building skills and applications for... | [Core services & libraries](#core-services-libraries-20) |
    | [ovos-ww-community-dataset](https://github.com/OpenVoiceOS/ovos-ww-community-dataset) | Wake-word training data provided by the OpenVoiceOS/Mycroft Community. | [Datasets & Models](#datasets-models-3) |
    | [ovos-ww-plugin-efficientword-net](https://github.com/OpenVoiceOS/ovos-ww-plugin-efficientword-net) | Few-shot wake-word plugin built on EfficientWord-Net: give it 4 or more recordings of the wake... | [Wake-word plugins](#wake-word-plugins-11) |
    | [ovos-ww-plugin-local-wake](https://github.com/OpenVoiceOS/ovos-ww-plugin-local-wake) | Few-shot wake-word plugin built on local-wake: give it 3 or 4 recordings of the wake word and... | [Wake-word plugins](#wake-word-plugins-11) |
    | [ovos-ww-plugin-microwakeword](https://github.com/OpenVoiceOS/ovos-ww-plugin-microwakeword) | OVOS wake-word plugin wrapping microWakeWord TFLite streaming models from the ESPHome... | [Wake-word plugins](#wake-word-plugins-11) |
    | [ovos-ww-plugin-openWakeWord](https://github.com/OpenVoiceOS/ovos-ww-plugin-openWakeWord) | This is an OVOS plugin for openWakeWord, an open-source wake word or phrase detection... | [Wake-word plugins](#wake-word-plugins-11) |
    | [ovos-ww-plugin-pocketsphinx](https://github.com/OpenVoiceOS/ovos-ww-plugin-pocketsphinx) | Wake-word plugin for PocketSphinx. It guesses the phonemes of the wake word automatically and... | [Wake-word plugins](#wake-word-plugins-11) |
    | [ovos-ww-plugin-precise-onnx](https://github.com/OpenVoiceOS/ovos-ww-plugin-precise-onnx) | OpenVoiceOS wake-word plugin for Precise using onnxruntime instead of tflite, paired with... | [Wake-word plugins](#wake-word-plugins-11) |
    | [ovos-ww-plugin-vosk](https://github.com/OpenVoiceOS/ovos-ww-plugin-vosk) | Mycroft wake-word plugin for Vosk. Registers under `opm.wake_word`; loaded by... | [Wake-word plugins](#wake-word-plugins-11) |
    | [ovos-ww-plugin-wakeforge](https://github.com/OpenVoiceOS/ovos-ww-plugin-wakeforge) | Wake-word plugin that runs models made with wakeforge. The stable release ships ready models in... | [Wake-word plugins](#wake-word-plugins-11) |
    | [ovos-ww-plugin-wakewordlab](https://github.com/OpenVoiceOS/ovos-ww-plugin-wakewordlab) | OVOS wake-word plugin using wakewordlab - compact neural wake-word detection with Silero... | [Wake-word plugins](#wake-word-plugins-11) |
    | [ovos-ww-verifier-plugin-speaker](https://github.com/OpenVoiceOS/ovos-ww-verifier-plugin-speaker) | A wake-word verifier plugin that rejects wake-word triggers from voices that are not... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos-wyoming-docker](https://github.com/OpenVoiceOS/ovos-wyoming-docker) | A collection of Docker images for running OVOS services using the Wyoming Protocol. | [Tooling & CI](#tooling-ci-17) |
    | [ovos-yaml-editor](https://github.com/OpenVoiceOS/ovos-yaml-editor) | The OpenVoiceOS Config Editor is a web-based application for managing and editing the... | [Tooling & CI](#tooling-ci-17) |
    | [ovos-YesNo-plugin](https://github.com/OpenVoiceOS/ovos-YesNo-plugin) | A heuristic yes/no answer classifier for OpenVoiceOS. Skills use it to interpret a... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos_assets](https://github.com/OpenVoiceOS/ovos_assets) | Shared images, icons, and artwork used across OpenVoiceOS repositories and documentation.... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [ovos_tts_transformer_FlashSR](https://github.com/OpenVoiceOS/ovos_tts_transformer_FlashSR) | Audio super-resolution for OpenVoiceOS speech synthesis. FlashSR upsamples the audio... | [Transformer plugins](#transformer-plugins-8) |
    | [ovos_tts_transformer_NovaSR](https://github.com/OpenVoiceOS/ovos_tts_transformer_NovaSR) | Audio super-resolution for OpenVoiceOS speech synthesis. NovaSR upsamples the audio... | [Transformer plugins](#transformer-plugins-8) |
    | [ovoscope](https://github.com/OpenVoiceOS/ovoscope) | An end-to-end testing framework for OVOS skills: it runs a full ovos-core pipeline... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [padacioso](https://github.com/OpenVoiceOS/padacioso) | A lightweight, dependency-light regex-based intent parser, file-format compatible with... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [padatious_cache](https://github.com/OpenVoiceOS/padatious_cache) | Pre-trained Padatious intent classifiers to significantly accelerate the first boot and... | [Pipeline / Intent plugins](#pipeline-intent-plugins-11) |
    | [palavreado](https://github.com/OpenVoiceOS/palavreado) | A keyword-based intent parser, an alternative to Adapt. | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [pi-gen](https://github.com/OpenVoiceOS/pi-gen) | A fork of the official tool that builds Raspberry Pi OS images (formerly Raspbian).... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [precise-lite-models](https://github.com/OpenVoiceOS/precise-lite-models) | **Archived**, see [Deprecated repositories](deprecated-repos.md). Free wake-word model files for precise-lite. It is not a plugin... | [Wake-word plugins](#wake-word-plugins-11) |
    | [pyhtmx-gui-client](https://github.com/OpenVoiceOS/pyhtmx-gui-client) | A GUI client for OpenVoiceOS built with HTMX, TailwindCSS, and daisyUI instead of Qt.... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [quebra_frases](https://github.com/OpenVoiceOS/quebra_frases) | A small utility library that chunks strings into byte-sized pieces (sentences, words,... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [raspOVOS](https://github.com/OpenVoiceOS/raspOVOS) | raspOVOS is the flagship OpenVoiceOS experience for the Raspberry Pi: ready-to-flash... | [Hardware / OS images](#hardware-os-images-16) |
    | [raspovos-audio-setup](https://github.com/OpenVoiceOS/raspovos-audio-setup) | Automatic audio configuration for Raspberry Pi devices running OpenVoiceOS. | [Hardware / OS images](#hardware-os-images-16) |
    | [renovate-config](https://github.com/OpenVoiceOS/renovate-config) | Shared Renovate bot configuration for dependency-update pull requests across OpenVoiceOS... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [respeaker-2mic-dkms](https://github.com/OpenVoiceOS/respeaker-2mic-dkms) | ⚠️ Linux 6.12 DKMS driver for the Seeed ReSpeaker 2-Mic Pi HAT: LED patterns, button and... | [Hardware / OS images](#hardware-os-images-16) |
    | [rpi-linux](https://github.com/OpenVoiceOS/rpi-linux) | A fork of the Raspberry Pi Foundation's Linux kernel source tree. ovos-buildroot takes... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [status](https://github.com/OpenVoiceOS/status) | The open-source uptime monitor and public status page for OpenVoiceOS-hosted services,... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [VocalFusionDriver](https://github.com/OpenVoiceOS/VocalFusionDriver) | A Linux kernel driver for the XMOS VocalFusion microphone array, built for kernel 5.10.... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [voices_demo](https://github.com/OpenVoiceOS/voices_demo) | Audio samples demonstrating available TTS voices, for comparing options before... | [Datasets & Models](#datasets-models-3) |
    | [wallpaper_changer](https://github.com/OpenVoiceOS/wallpaper_changer) | A Python library that changes the desktop wallpaper programmatically across several Linux... | [Meta & infrastructure / other components](#meta-infrastructure-other-components-47) |
    | [wyoming-ovos-stt](https://github.com/OpenVoiceOS/wyoming-ovos-stt) | expose OVOS STT plugins via wyoming for usage with the Home Assistant Voice PE. | [Tooling & CI](#tooling-ci-17) |
    | [wyoming-ovos-tts](https://github.com/OpenVoiceOS/wyoming-ovos-tts) | expose OVOS TTS plugins via wyoming for usage with the Home Assistant Voice PE. | [Tooling & CI](#tooling-ci-17) |
    | [wyoming-ovos-wakeword](https://github.com/OpenVoiceOS/wyoming-ovos-wakeword) | A Wyoming server that exposes OVOS wake-word plugins, for use with Home Assistant Voice PE... | [Wake-word plugins](#wake-word-plugins-11) |

## Core services & libraries (20)

**[ovos-control-panel](https://github.com/OpenVoiceOS/ovos-control-panel)**
:   A local web UI that runs on an OVOS device. It shows device health, changes settings, installs skills and plugins, and makes backups, with no cloud account or internet connection.

**[ovos-simple-listener](https://github.com/OpenVoiceOS/ovos-simple-listener)**
:   A small alternative to ovos-dinkum-listener. It combines wake-word detection, VAD and STT plugins, and it is a compact reference for use of OVOS audio plugins in other applications. The [hivemind-audio-binary-protocol](https://github.com/JarbasHiveMind/hivemind-audio-binary-protocol) plugin of [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) uses it.

**[ovos-ui-enclosure-protocol](https://github.com/OpenVoiceOS/ovos-ui-enclosure-protocol)**
:   The consumer/listener half of the legacy Mark 1 hardware-enclosure protocol: it defines `EnclosureProtocolListener`, a mix-in that wires the `enclosure.*` bus messages (LED eyes, mouth/faceplate, system LEDs) to overridable handlers. The producer half (`EnclosureAPI`) lives in ovos-gui-api-client. A hardware enclosure plugin can inherit the mix-in. [ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1) does not import this package. It gets its `enclosure.*` command subscriptions from the `PHALPlugin` base class of ovos-plugin-manager.

    !!! warning "Alpha channel only"
        In the prerelease (`pip install -U --pre ovos-ui-enclosure-protocol`), `EnclosureProtocolListener` is not a mix-in. A plugin creates an instance and passes one callback for each message that it handles.

**[ovos-audio](https://github.com/OpenVoiceOS/ovos-audio)**
:   The "mouth" of the OVOS assistant: it handles text-to-speech generation and audio playback of the resulting speech. Core runtime component of the OVOS stack. Other services and skills import it directly or run it as a daemon.

**[ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client)**
:   A Python client for the OVOS messagebus. Connect to OVOS, emit messages, and react to system events. Core runtime component of the OVOS stack. Other services and skills import it directly.

**[ovos-color-parser](https://github.com/OpenVoiceOS/ovos-color-parser)**
:   Turn natural-language color descriptions into color objects, and color objects back into names. Pure Python, zero network, no ML model — just bundled wordlists and color math. Its [README](https://github.com/OpenVoiceOS/ovos-color-parser) lists the languages. Core runtime component of the OVOS stack. Other services and skills import it directly.

**[ovos-config](https://github.com/OpenVoiceOS/ovos-config)**
:   helper package to interact with mycroft config. Core runtime component of the OVOS stack. Other services and skills import it directly.

**[ovos-core](https://github.com/OpenVoiceOS/ovos-core)**
:   The skills and intents service. It loads the skills, matches each utterance to an intent through an ordered pipeline, and sends the match to the skill that handles it. Core runtime component of the OVOS stack. See [ovos-core Internals](core.md).

**[ovos-date-parser](https://github.com/OpenVoiceOS/ovos-date-parser)**
:   Parse and format dates, times and durations. To read them, call [chronologia](https://github.com/TigreGotico/chronologia), with `extract_timespans` and `extract_duration`. ovos-date-parser writes them as words with its `nice_*` functions. Core runtime component of the OVOS stack. Other services and skills import it directly. See [Dates & Time](date-parser.md).

**[ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener)**
:   The OVOS speech-recognition daemon: it owns the microphone, wake-word detection, voice-activity detection and STT, and emits the recognized utterance onto the messagebus for the intent service to handle. Core runtime component of the OVOS stack. Other services and skills import it directly or run it as a daemon.

**[ovos-gui](https://github.com/OpenVoiceOS/ovos-gui)**
:   GUI messagebus service, manages GUI state and implements the gui protocol. Core runtime component of the OVOS stack. Other services and skills import it directly or run it as a daemon.

**[ovos-gui-api-client](https://github.com/OpenVoiceOS/ovos-gui-api-client)**
:   The client library for GUI and enclosure messages. `GUIInterface` sends GUI data as page templates, and `EnclosureAPI` sends `enclosure.*` messages. A template defines what kind of information is being presented, not how it looks. The display layer (Qt/web/terminal/etc.) owns all rendering decisions. Skills own only the semantic data they provide. Core runtime component of the OVOS stack. Other services and skills import it directly.

    !!! warning "Alpha channel only"
        The `ovos-workshop` prerelease builds `self.enclosure` from this package. A stable `ovos-workshop` release imports `EnclosureAPI` from ovos-bus-client.

**[ovos-lang-parser](https://github.com/OpenVoiceOS/ovos-lang-parser)**
:   Map spoken and written language names to standard IETF/BCP-47 language codes — and back — in many languages, offline, with a two-function API. Core runtime component of the OVOS stack. Other services and skills import it directly.

**[ovos-messagebus](https://github.com/OpenVoiceOS/ovos-messagebus)**
:   messagebus service, the nervous system of OpenVoiceOS. Core runtime component of the OVOS stack. Other services and skills import it directly or run it as a daemon.

**[ovos-number-parser](https://github.com/OpenVoiceOS/ovos-number-parser)**
:   Convert numbers between digits and spoken words. To do this, call [numtag](https://github.com/TigreGotico/numtag): `tag_numbers` reads numbers, and `spell` writes a value as words in many of its languages. ovos-number-parser stays for existing callers. See its [language support table](https://github.com/OpenVoiceOS/ovos-number-parser/blob/dev/docs/languages.md). Core runtime component of the OVOS stack. Other services and skills import it directly.

    !!! warning "Alpha channel only"
        numtag has no stable release. Install it with `pip install -U --pre numtag`.

**[ovos-opendata-server](https://github.com/OpenVoiceOS/ovos-opendata-server)**
:   An optional FastAPI server that receives opt-in telemetry from OVOS devices: wake-word audio, STT utterances and intent matches. `ovos-core` does not anonymize the text of the utterances that it sends. The server publishes the data as open datasets and has a web dashboard. A device sends nothing unless its user turns this on.

**[ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager)**
:   OPM can be used to load and create plugins for the OpenVoiceOS ecosystem! Core runtime component of the OVOS stack. Other services and skills import it directly.

**[ovos-pydantic-models](https://github.com/OpenVoiceOS/ovos-pydantic-models)**
:   Typed Pydantic v2 models for the messages of the OVOS messagebus, for message validation and type checking. [ovoscope](https://github.com/OpenVoiceOS/ovoscope) can use it through its `pydantic` extra.

**[ovos-utils](https://github.com/OpenVoiceOS/ovos-utils)**
:   collection of simple utilities for use across the mycroft ecosystem. Core runtime component of the OVOS stack. Other services and skills import it directly.

**[ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop)**
:   Base classes, decorators, and helpers for building skills and applications for OpenVoiceOS. Core runtime component of the OVOS stack. Other services and skills import it directly or run it as a daemon.


## Skills (53)

Every entry below is an installable OVOS skill, loaded by ovos-core's skill loader and dispatched
to by the intent service once installed on a device.

**[ovos-skill-alerts](https://github.com/OpenVoiceOS/ovos-skill-alerts)**
:   A skill to manage alarms, timers, reminders, events and todos and optionally sync them with a CalDAV service.

**[ovos-skill-application-launcher](https://github.com/OpenVoiceOS/ovos-skill-application-launcher)**
:   Application Launcher.

**[ovos-skill-audio-recording](https://github.com/OpenVoiceOS/ovos-skill-audio-recording)**
:   Record audio to file, requires ovos-dinkum-listener.

**[ovos-skill-bandcamp](https://github.com/OpenVoiceOS/ovos-skill-bandcamp)**
:   **Archived.** Replaced by the MediaProvider plugin [ovos-media-provider-bandcamp](https://github.com/OpenVoiceOS/ovos-media-provider-bandcamp). See [Deprecated & Archived Repositories](deprecated-repos.md).

**[ovos-skill-boot-finished](https://github.com/OpenVoiceOS/ovos-skill-boot-finished)**
:   The Finished Booting skill provides notifications when OpenVoiceOS (OVOS) has fully started and all core services are ready. Notifications can be spoken, played as a sound, or simply logged, based on the user's preferences.

**[ovos-skill-camera](https://github.com/OpenVoiceOS/ovos-skill-camera)**
:   Camera skill for OpenVoiceOS, needs the companion plugin ovos-PHAL-plugin-camera or ovos-PHAL-plugin-termux.

**[ovos-skill-cmd](https://github.com/OpenVoiceOS/ovos-skill-cmd)**
:   A simple OVOS skill for running shell scripts and other commands. The commands execute quietly without requiring confirmation from OVOS.

**[ovos-skill-color-picker](https://github.com/OpenVoiceOS/ovos-skill-color-picker)**
:   Look up colors by voice. Powered by ovos-color-parser.

**[ovos-skill-confucius-quotes](https://github.com/OpenVoiceOS/ovos-skill-confucius-quotes)**
:   Quote from Confucius.

**[ovos-skill-count](https://github.com/OpenVoiceOS/ovos-skill-count)**
:   CountSkill is a simple skill for Open Voice OS (OVOS) that counts from 1 to any user-specified number — or even infinitely — speaking each number aloud. It supports both cardinal and ordinal formats and works offline.

**[ovos-skill-date-time](https://github.com/OpenVoiceOS/ovos-skill-date-time)**
:   Get the time, date, day of the week.

**[ovos-skill-days-in-history](https://github.com/OpenVoiceOS/ovos-skill-days-in-history)**
:   Informs you of historical tidbits about a given calendar day.

**[ovos-skill-ddg](https://github.com/OpenVoiceOS/ovos-skill-ddg)**
:   Answer factual questions using DuckDuckGo Instant Answers.

**[ovos-skill-diagnostics](https://github.com/OpenVoiceOS/ovos-skill-diagnostics)**
:   Retrieve system information such as CPU, memory, and language settings.

**[ovos-skill-dictation](https://github.com/OpenVoiceOS/ovos-skill-dictation)**
:   continuously transcribes user speech to text file while enabled, made for ovos-dinkum-listener.

**[ovos-skill-easter-eggs](https://github.com/OpenVoiceOS/ovos-skill-easter-eggs)**
:   pop culture references skill.

**[ovos-skill-fallback-unknown](https://github.com/OpenVoiceOS/ovos-skill-fallback-unknown)**
:   Capture unrecognized Utterances.

**[ovos-skill-fuster-quotes](https://github.com/OpenVoiceOS/ovos-skill-fuster-quotes)**
:   A skill that answers questions about Joan Fuster, a Valencian essayist, poet, and philosopher known for his work on Catalan culture and identity, providing quotes and biographical facts.

**[ovos-skill-ggwave](https://github.com/OpenVoiceOS/ovos-skill-ggwave)**
:   Voice interface for ggwave plugin.

**[ovos-skill-hello-world](https://github.com/OpenVoiceOS/ovos-skill-hello-world)**
:   Introductory Skill so that Skill Authors can see how an OVOS Skill is put together.

**[ovos-skill-homescreen](https://github.com/OpenVoiceOS/ovos-skill-homescreen)**
:   **Archived**, see [Deprecated repositories](deprecated-repos.md). The home screen is the central place for all your tasks. It is the first thing you will see after completing the onboarding process. It supports a variety of pre-defined widgets which provide you with a quick overview of information you need to know like the current date, time and weather. ⚠️ The upstream repository is archived, but the skill remains the shipped default `gui.idle_display_skill` in `mycroft.conf`.

**[ovos-skill-icanhazdadjokes](https://github.com/OpenVoiceOS/ovos-skill-icanhazdadjokes)**
:   A skill that tells dad jokes on request, sourced from the icanhazdadjoke.com API.

**[ovos-skill-ip](https://github.com/OpenVoiceOS/ovos-skill-ip)**
:   Network connection information.

**[ovos-skill-iss-location](https://github.com/OpenVoiceOS/ovos-skill-iss-location)**
:   Track the location of the ISS.

**[ovos-skill-laugh](https://github.com/OpenVoiceOS/ovos-skill-laugh)**
:   Makes your voice assistant laugh like a maniac.

**[ovos-skill-local-media](https://github.com/OpenVoiceOS/ovos-skill-local-media)**
:   **Archived.** Replaced by the MediaProvider plugin [ovos-media-provider-local](https://github.com/OpenVoiceOS/ovos-media-provider-local). See [Deprecated & Archived Repositories](deprecated-repos.md).

**[ovos-skill-mark1-ctrl](https://github.com/OpenVoiceOS/ovos-skill-mark1-ctrl)**
:   Controls the enclosure api vocally.

**[ovos-skill-moviemaster](https://github.com/OpenVoiceOS/ovos-skill-moviemaster)**
:   OVOS skill to query The Movie Database (TMDb) about movies.

**[ovos-skill-naptime](https://github.com/OpenVoiceOS/ovos-skill-naptime)**
:   Put the assistant to sleep when you don't want to be disturbed.

**[ovos-skill-news](https://github.com/OpenVoiceOS/ovos-skill-news)**
:   **Deprecated.** Replaced by the MediaProvider plugin [ovos-media-provider-news](https://github.com/OpenVoiceOS/ovos-media-provider-news). See [MediaProvider plugins](#mediaprovider-plugins).

**[ovos-skill-number-facts](https://github.com/OpenVoiceOS/ovos-skill-number-facts)**
:   Facts about numbers.

**[ovos-skill-parrot](https://github.com/OpenVoiceOS/ovos-skill-parrot)**
:   Turn OpenVoiceOS into a echoing parrot!

**[ovos-skill-personal](https://github.com/OpenVoiceOS/ovos-skill-personal)**
:   Learn history and personality of the assistant.

**[ovos-skill-pokepedia](https://github.com/OpenVoiceOS/ovos-skill-pokepedia)**
:   A child-friendly OpenVoiceOS (OVOS) skill that allows users to query Pokémon data via voice commands. The skill interfaces with the public PokeAPI to retrieve stats, types, moves, and abilities, and provides simplified battle predictions.

**[ovos-skill-pyradios](https://github.com/OpenVoiceOS/ovos-skill-pyradios)**
:   **Deprecated.** Replaced by the MediaProvider plugin [ovos-media-provider-pyradios](https://github.com/OpenVoiceOS/ovos-media-provider-pyradios). See [MediaProvider plugins](#mediaprovider-plugins).

**[ovos-skill-randomness](https://github.com/OpenVoiceOS/ovos-skill-randomness)**
:   A skill for all kinds of chance - make a choice, roll a die, flip a coin, pick between two choices, etc.

**[ovos-skill-screenshot](https://github.com/OpenVoiceOS/ovos-skill-screenshot)**
:   Take screenshots by voice.

**[ovos-skill-somafm](https://github.com/OpenVoiceOS/ovos-skill-somafm)**
:   **Deprecated.** Replaced by the MediaProvider plugin [ovos-media-provider-somafm](https://github.com/OpenVoiceOS/ovos-media-provider-somafm). See [MediaProvider plugins](#mediaprovider-plugins).

**[ovos-skill-soundcloud](https://github.com/OpenVoiceOS/ovos-skill-soundcloud)**
:   **Archived.** Replaced by the MediaProvider plugin [ovos-media-provider-soundcloud](https://github.com/OpenVoiceOS/ovos-media-provider-soundcloud). See [Deprecated & Archived Repositories](deprecated-repos.md).

**[ovos-skill-speedtest](https://github.com/OpenVoiceOS/ovos-skill-speedtest)**
:   Ask OVOS to run a simple speedtest.

**[ovos-skill-spelling](https://github.com/OpenVoiceOS/ovos-skill-spelling)**
:   Let OVOS help you spell words.

**[ovos-skill-spotify](https://github.com/OpenVoiceOS/ovos-skill-spotify)**
:   **Archived.** Replaced by the MediaProvider plugin [ovos-media-provider-spotify](https://github.com/OpenVoiceOS/ovos-media-provider-spotify). See [Deprecated & Archived Repositories](deprecated-repos.md).

**[ovos-skill-tunein](https://github.com/OpenVoiceOS/ovos-skill-tunein)**
:   **Archived.** Replaced by the MediaProvider plugin [ovos-media-provider-tunein](https://github.com/OpenVoiceOS/ovos-media-provider-tunein). See [Deprecated & Archived Repositories](deprecated-repos.md).

**[ovos-skill-volume](https://github.com/OpenVoiceOS/ovos-skill-volume)**
:   Control the volume of your system.

**[ovos-skill-wallpapers](https://github.com/OpenVoiceOS/ovos-skill-wallpapers)**
:   Skill that fetches and sets desktop wallpapers from wallhaven.cc by voice command.

**[ovos-skill-weather](https://github.com/OpenVoiceOS/ovos-skill-weather)**
:   Weather conditions and forecasts.

**[ovos-skill-wikihow](https://github.com/OpenVoiceOS/ovos-skill-wikihow)**
:   How to do nearly everything.

**[ovos-skill-wikipedia](https://github.com/OpenVoiceOS/ovos-skill-wikipedia)**
:   Wikipedia skill for OpenVoiceOS. Adds a voice interface for Wikipedia search and retrieval.

    !!! warning "Alpha channel only"
        The prerelease (`pip install -U --pre ovos-skill-wikipedia`) uses ovos-wikipedia-plugin for Wikipedia search and article retrieval. The stable release uses a different package, `ovos-wikipedia-solver`.

**[ovos-skill-wolfie](https://github.com/OpenVoiceOS/ovos-skill-wolfie)**
:   Wolfram Alpha skill for OpenVoiceOS. Adds a voice interface for Wolfram Alpha queries.

    !!! warning "Alpha channel only"
        The prerelease (`pip install -U --pre ovos-skill-wolfie`) uses ovos-wolfram-alpha-plugin for all Wolfram Alpha queries. The stable release uses a different package, `ovos-wolfram-alpha-solver`.

**[ovos-skill-word-of-the-day](https://github.com/OpenVoiceOS/ovos-skill-word-of-the-day)**
:   Get Word of the Day from Dictionary.com., Dicionário Priberam, Portal das Palabras or RodaMots.cat.

**[ovos-skill-wordnet](https://github.com/OpenVoiceOS/ovos-skill-wordnet)**
:   WordNet skill for OpenVoiceOS. Adds a voice interface for WordNet lookups.

    !!! warning "Alpha channel only"
        The prerelease (`pip install -U --pre ovos-skill-wordnet`) uses ovos-wordnet-plugin for all WordNet lookups and for the translation of definitions. The stable release has its own WordNet solver in the skill.

**[ovos-skill-youtube](https://github.com/OpenVoiceOS/ovos-skill-youtube)**
:   **Archived.** Replaced by the MediaProvider plugin [ovos-media-provider-youtube](https://github.com/OpenVoiceOS/ovos-media-provider-youtube). See [Deprecated & Archived Repositories](deprecated-repos.md).

**[ovos-skill-youtube-music](https://github.com/OpenVoiceOS/ovos-skill-youtube-music)**
:   **Deprecated.** Replaced by the MediaProvider plugin [ovos-media-provider-youtube-music](https://github.com/OpenVoiceOS/ovos-media-provider-youtube-music). See [MediaProvider plugins](#mediaprovider-plugins).


## STT plugins (17)

Each registers under the `opm.stt` entry-point group and is loaded by ovos-dinkum-listener (or ovos-stt-server) when selected as the active speech-to-text engine, unless noted otherwise. See [STT plugins](stt-plugins.md).

**[ovos-stt-plugin-azure](https://github.com/OpenVoiceOS/ovos-stt-plugin-azure)**
:   OpenVoiceOS plugin for Microsoft Azure.

**[ovos-stt-plugin-chromium](https://github.com/OpenVoiceOS/ovos-stt-plugin-chromium)**
:   A stt plugin for mycroft using the google chrome browser api.

**[ovos-stt-plugin-citrinet](https://github.com/OpenVoiceOS/ovos-stt-plugin-citrinet)**
:   OpenVoiceOS STT plugin for Nemo Citrinet.

**[ovos-stt-plugin-coreml](https://github.com/OpenVoiceOS/ovos-stt-plugin-coreml)**
:   STT plugin that runs speech recognition models on Apple devices with CoreML, on-device. One plugin class reads the model's `metadata.json` and detects which of four model families it holds. Registers under `opm.stt`.

**[ovos-stt-plugin-fasterwhisper](https://github.com/OpenVoiceOS/ovos-stt-plugin-fasterwhisper)**
:   OpenVoiceOS STT plugin for Faster Whisper.

**[ovos-stt-plugin-nemo](https://github.com/OpenVoiceOS/ovos-stt-plugin-nemo)**
:   OpenVoiceOS STT plugin for Nemo, GPU is strongly recommended.

**[ovos-stt-plugin-onnx-asr](https://github.com/OpenVoiceOS/ovos-stt-plugin-onnx-asr)**
:   Offline STT plugin built on the `onnx-asr` library. It runs ASR models exported to ONNX, such as Nvidia Canary and Parakeet, OpenAI Whisper and GigaAM, on ONNX Runtime without PyTorch. Registers under `opm.stt`.

**[ovos-stt-plugin-pocketsphinx](https://github.com/OpenVoiceOS/ovos-stt-plugin-pocketsphinx)**
:   STT plugin for CMU PocketSphinx, an offline recognizer. Registers under `opm.stt`; loaded by ovos-dinkum-listener when selected as the speech-to-text engine.

**[ovos-stt-plugin-rover](https://github.com/OpenVoiceOS/ovos-stt-plugin-rover)**
:   A meta STT engine that runs several STT backends in parallel and combines their transcripts with the ROVER voting algorithm to get one more accurate result, at the cost of running more than one engine. Registers under `opm.stt`.

**[ovos-stt-plugin-sherpa-onnx](https://github.com/OpenVoiceOS/ovos-stt-plugin-sherpa-onnx)**
:   Offline STT plugin built on Sherpa-ONNX from k2-fsa. It supports Transducer, Whisper, Moonshine, Paraformer and CTC models, and downloads a model by ID or loads local model files. Registers under `opm.stt`.

**[ovos-stt-plugin-vosk](https://github.com/OpenVoiceOS/ovos-stt-plugin-vosk)**
:   Mycroft STT plugin for Vosk.

**[ovos-stt-plugin-wav2vec2](https://github.com/OpenVoiceOS/ovos-stt-plugin-wav2vec2)**
:   OVOS plugin for Wav2Vec2.

**[ovos-stt-plugin-whisper](https://github.com/OpenVoiceOS/ovos-stt-plugin-whisper)**
:   STT plugin that runs Whisper models through the `transformers` library, optionally on a GPU. Registers under the legacy `mycroft.plugin.stt` group, which the plugin manager loads as an STT plugin; loaded by ovos-dinkum-listener or ovos-stt-server when selected as the speech-to-text engine.

**[ovos-stt-plugin-whisper-lm](https://github.com/OpenVoiceOS/ovos-stt-plugin-whisper-lm)**
:   OpenVoiceOS STT plugin for Whisper-LM-transformers, KenLM and Large language model integration with Whisper ASR models implemented in Hugging Face library.

**[ovos-stt-plugin-whispercpp](https://github.com/OpenVoiceOS/ovos-stt-plugin-whispercpp)**
:   OpenVoiceOS STT plugin for whispercpp.

**[ovos-stt-server](https://github.com/OpenVoiceOS/ovos-stt-server)**
:   Wraps any OVOS STT plugin as a standalone HTTP microservice for speech-to-text and spoken-language detection, so STT can run off-device. Called over HTTP by ovos-stt-server-plugin (or any client speaking its API) instead of loading an STT plugin in-process.

**[ovos-stt-server-plugin](https://github.com/OpenVoiceOS/ovos-stt-server-plugin)**
:   A client-side STT plugin that forwards audio to a remote ovos-stt-server instance over HTTP instead of running recognition locally. Registers under the `opm.stt` entry-point group; loaded by ovos-dinkum-listener when configured to use a remote STT server.


## TTS plugins (18)

Most register under the `opm.tts` entry-point group and are loaded by ovos-audio (or ovos-tts-server) when selected as the active text-to-speech engine, unless noted otherwise. See [TTS plugins](tts-plugins.md).

**[ovos-tts-plugin-omnivoice](https://github.com/OpenVoiceOS/ovos-tts-plugin-omnivoice)**
:   A TTS plugin wrapping OmniVoice, a massively multilingual (600+ language) zero-shot text-to-speech model with no fixed speaker catalog, supporting auto voice selection, free-text voice design, and short-clip voice cloning. Registers under `opm.tts`; loaded by ovos-audio when selected as the active TTS engine.

**[ovos-tts-plugin-SAM](https://github.com/OpenVoiceOS/ovos-tts-plugin-SAM)**
:   OpenVoiceOS TTS plugin for S.A.M - Software Automatic Mouth.

**[ovos-tts-plugin-ahotts](https://github.com/OpenVoiceOS/ovos-tts-plugin-ahotts)**
:   OVOS TTS plugin for AhoTTS.

**[ovos-tts-plugin-azure](https://github.com/OpenVoiceOS/ovos-tts-plugin-azure)**
:   Text-to-speech through Microsoft Azure. Needs an Azure Speech resource and its API key. Registers under `opm.tts`.

    !!! warning "Alpha channel only"
        This plugin has no stable release. Install it with `pip install -U --pre ovos-tts-plugin-azure`.

**[ovos-tts-plugin-beepspeak](https://github.com/OpenVoiceOS/ovos-tts-plugin-beepspeak)**
:   OpenVoiceOS R2D2 TTS plugin.

**[ovos-tts-plugin-coqui](https://github.com/OpenVoiceOS/ovos-tts-plugin-coqui)**
:   OVOS TTS plugin for Coqui TTS.

**[ovos-tts-plugin-cotovia](https://github.com/OpenVoiceOS/ovos-tts-plugin-cotovia)**
:   OVOS TTS plugin for Cotovia TTS.

**[ovos-tts-plugin-edge-tts](https://github.com/OpenVoiceOS/ovos-tts-plugin-edge-tts)**
:   TTS plugin for OVOS based on Edge-TTS.

**[ovos-tts-plugin-espeakNG](https://github.com/OpenVoiceOS/ovos-tts-plugin-espeakNG)**
:   OpenVoiceOS TTS plugin for espeak-ng.

**[ovos-tts-plugin-google-tx](https://github.com/OpenVoiceOS/ovos-tts-plugin-google-tx)**
:   OVOS TTS plugin for gTTS.

**[ovos-tts-plugin-lux](https://github.com/OpenVoiceOS/ovos-tts-plugin-lux)**
:   **Archived.** LuxTTS plugin for OpenVoiceOS voice assistant platform.

**[ovos-tts-plugin-marytts](https://github.com/OpenVoiceOS/ovos-tts-plugin-marytts)**
:   TTS Plugin for MaryTTS.

**[ovos-tts-plugin-mimic](https://github.com/OpenVoiceOS/ovos-tts-plugin-mimic)**
:   OVOS TTS plugin for Mimic.

**[ovos-tts-plugin-pico](https://github.com/OpenVoiceOS/ovos-tts-plugin-pico)**
:   OpenVoiceOS TTS plugin for PicoTTS.

**[ovos-tts-plugin-polly](https://github.com/OpenVoiceOS/ovos-tts-plugin-polly)**
:   Text-to-speech through Amazon Polly. Needs an Amazon Web Services access key.

**[ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server)**
:   Wraps any OVOS TTS plugin as a standalone microservice — a small, stateless FastAPI app that exposes text-to-speech over HTTP, so TTS can run off-device. Called over HTTP by ovos-tts-server-plugin (or any client speaking its API) instead of loading a TTS plugin in-process.

**[ovos-tts-server-plugin](https://github.com/OpenVoiceOS/ovos-tts-server-plugin)**
:   A client-side TTS plugin that forwards text to a remote ovos-tts-server instance over HTTP instead of synthesizing speech locally. Registers under the `opm.tts` entry-point group; loaded by ovos-audio when configured to use a remote TTS server.

**[ovos-tts-transformer-sox-plugin](https://github.com/OpenVoiceOS/ovos-tts-transformer-sox-plugin)**
:   A TTS transformer that applies SoX (Sound eXchange) effects to the generated audio before playback. It is not a TTS engine: it registers under `opm.transformer.tts`, and ovos-audio loads it. See [TTS transformers](tts-transformers.md).

    !!! warning "Alpha channel only"
        This plugin has no stable release. Install it with `pip install -U --pre ovos-tts-transformer-sox-plugin`.


## Wake-word plugins (11)

See [Wake-word plugins](wake-word-plugins.md).

**[ovos-ww-plugin-efficientword-net](https://github.com/OpenVoiceOS/ovos-ww-plugin-efficientword-net)**
:   Few-shot wake-word plugin built on EfficientWord-Net: give it 4 or more recordings of the wake word and it detects that word without training, by comparing audio embeddings. It needs only `onnxruntime` and `numpy` and ships the quantized model. Registers under `opm.wake_word`.

**[ovos-ww-plugin-local-wake](https://github.com/OpenVoiceOS/ovos-ww-plugin-local-wake)**
:   Few-shot wake-word plugin built on local-wake: give it 3 or 4 recordings of the wake word and it detects that word without training, by dynamic time warping over speech-embedding frames. It needs only `onnxruntime` and `numpy`. Registers under `opm.wake_word`.

**[ovos-ww-plugin-microwakeword](https://github.com/OpenVoiceOS/ovos-ww-plugin-microwakeword)**
:   OVOS wake-word plugin wrapping microWakeWord TFLite streaming models from the ESPHome ecosystem. Registers under `opm.wake_word`; loaded by ovos-dinkum-listener when configured as the active wake-word engine.

**[ovos-ww-plugin-openWakeWord](https://github.com/OpenVoiceOS/ovos-ww-plugin-openWakeWord)**
:   This is an OVOS plugin for openWakeWord, an open-source wake word or phrase detection system. It has competitive performance compared to Mycroft Precise or Picovoice Porcupine, can be trained on 100% synthetic data, and can run on a single Raspberry Pi 3 core. Registers under `opm.wake_word`; loaded by ovos-dinkum-listener when configured as the active wake-word engine.

**[ovos-ww-plugin-pocketsphinx](https://github.com/OpenVoiceOS/ovos-ww-plugin-pocketsphinx)**
:   Wake-word plugin for PocketSphinx. It guesses the phonemes of the wake word automatically and accepts a custom acoustic model, so a language other than English works without a change to core. Registers under `opm.wake_word`; loaded by ovos-dinkum-listener.

**[ovos-ww-plugin-precise-onnx](https://github.com/OpenVoiceOS/ovos-ww-plugin-precise-onnx)**
:   OpenVoiceOS wake-word plugin for Precise using onnxruntime instead of tflite, paired with pre-trained models from precise-lite-models. Registers under `opm.wake_word`; loaded by ovos-dinkum-listener when configured as the active wake-word engine.

**[ovos-ww-plugin-vosk](https://github.com/OpenVoiceOS/ovos-ww-plugin-vosk)**
:   Mycroft wake-word plugin for Vosk. Registers under `opm.wake_word`; loaded by ovos-dinkum-listener when configured as the active wake-word engine.

**[ovos-ww-plugin-wakeforge](https://github.com/OpenVoiceOS/ovos-ww-plugin-wakeforge)**
:   Wake-word plugin that runs models made with wakeforge. The stable release ships ready models in the package. Registers under `opm.wake_word`; loaded by ovos-dinkum-listener.

**[ovos-ww-plugin-wakewordlab](https://github.com/OpenVoiceOS/ovos-ww-plugin-wakewordlab)**
:   OVOS wake-word plugin using wakewordlab — compact neural wake-word detection with Silero VAD pre-filtering. Registers under `opm.wake_word`; loaded by ovos-dinkum-listener when configured as the active wake-word engine.

**[precise-lite-models](https://github.com/OpenVoiceOS/precise-lite-models)**
:   **Archived.** Free wake-word model files for precise-lite. It is not a plugin. The [ovos-ww-plugin-precise-onnx](https://github.com/OpenVoiceOS/ovos-ww-plugin-precise-onnx) plugin runs ONNX Precise models.

**[wyoming-ovos-wakeword](https://github.com/OpenVoiceOS/wyoming-ovos-wakeword)**
:   A Wyoming server that exposes OVOS wake-word plugins, for use with Home Assistant Voice PE. It reads the `hotwords` section of `mycroft.conf`. See [Wyoming Wake-word Bridge](wyoming-wakeword-bridge.md).


## VAD plugins (5)

See [VAD plugins](vad-plugins.md).

**[ovos-eot-plugin-cuelight](https://github.com/OpenVoiceOS/ovos-eot-plugin-cuelight)**
:   ⚠️ Experimental. An end-of-turn plugin that wraps CueLight, an English-only turn detector. It registers under `opm.end_of_turn`, a plugin type that `ovos-plugin-manager` does not have, so no OVOS listener loads it. It is not on PyPI.

**[ovos-vad-plugin-noise](https://github.com/OpenVoiceOS/ovos-vad-plugin-noise)**
:   simple VAD plugin extracted from the old ovos-listener. Loaded by ovos-dinkum-listener to decide when speech starts and stops.

    !!! warning "Alpha channel only"
        The stable `ovos-plugin-manager` does not find the stable release of this plugin. The prerelease (`pip install -U --pre ovos-vad-plugin-noise`) registers under `opm.VAD`.

**[ovos-vad-plugin-silero](https://github.com/OpenVoiceOS/ovos-vad-plugin-silero)**
:   Silero Voice Activity Detection (VAD) plugin. Registers under `opm.VAD`; loaded by ovos-dinkum-listener to decide when speech starts and stops.

**[ovos-vad-plugin-vadonnx](https://github.com/OpenVoiceOS/ovos-vad-plugin-vadonnx)**
:   VAD plugin that exposes every model of vadonnx; the `model` config key selects one. All models run on ONNX Runtime without PyTorch. Registers under `opm.VAD`; loaded by ovos-dinkum-listener.

**[ovos-vad-plugin-webrtcvad](https://github.com/OpenVoiceOS/ovos-vad-plugin-webrtcvad)**
:   WebRTC VAD plugin for OpenVoiceOS. Loaded by ovos-dinkum-listener to decide when speech starts and stops.

    !!! warning "Alpha channel only"
        The stable `ovos-plugin-manager` does not find the stable release of this plugin. The prerelease (`pip install -U --pre ovos-vad-plugin-webrtcvad`) registers under `opm.VAD`.


## Microphone plugins (4)

See [Microphone plugins](mic-plugins.md).

**[ovos-microphone-plugin-alsa](https://github.com/OpenVoiceOS/ovos-microphone-plugin-alsa)**
:   OpenVoiceOS Microphone plugin. Registers under `opm.microphone`; loaded by ovos-dinkum-listener as the audio input source.

**[ovos-microphone-plugin-files](https://github.com/OpenVoiceOS/ovos-microphone-plugin-files)**
:   OpenVoiceOS Microphone Files plugin. Registers under `opm.microphone`; loaded by ovos-dinkum-listener as the audio input source.

**[ovos-microphone-plugin-pyaudio](https://github.com/OpenVoiceOS/ovos-microphone-plugin-pyaudio)**
:   OpenVoiceOS Microphone plugin. Registers under `opm.microphone`; loaded by ovos-dinkum-listener as the audio input source.

**[ovos-microphone-plugin-sounddevice](https://github.com/OpenVoiceOS/ovos-microphone-plugin-sounddevice)**
:   Open Voice OS microphone plugin for python-sounddevice library. Registers under `opm.microphone`; loaded by ovos-dinkum-listener as the audio input source.


## Agent Engine plugins (10)

See [Agent engines](agent-plugins.md).

**[ovos-a2a-agent-plugin](https://github.com/OpenVoiceOS/ovos-a2a-agent-plugin)**
:   An OVOS ChatEngine plugin that lets an ovos-persona delegate its reasoning to any external agent that speaks the Agent2Agent (A2A) protocol. It registers one plugin, `ovos-a2a-solver`, in the `opm.agents.chat` entry-point group. ovos-persona loads it as a persona handler.

    !!! warning "Alpha channel only"
        This plugin has no stable release, and only the `ovos-persona` prerelease loads the `opm.agents.chat` group. Install both with `pip install -U --pre ovos-persona ovos-a2a-solver-plugin`.

**[ovos-agentic-loop](https://github.com/OpenVoiceOS/ovos-agentic-loop)**
:   Agent-loop ChatEngine plugins for OVOS. Implements eight agentic reasoning patterns (ReAct, Native-ToolCall, Plan-and-Execute, Reflexion, Self-Ask, Chain-of-Thought, CRITIC, Tree-of-Thoughts), six built-in toolboxes, SKILL.md integration, and AGENTS.md context management — all as standard OPM plugins. Loaded by ovos-persona, which answers free-form questions with it.

    !!! warning "Alpha channel only"
        These plugins register under `opm.agents.chat`. Only the `ovos-persona` prerelease loads that group. The Native-ToolCall pattern is not in the stable `ovos-agentic-loop` release. Install both with `pip install -U --pre ovos-persona ovos-agentic-loop`.

**[ovos-flashrank-reranker-plugin](https://github.com/OpenVoiceOS/ovos-flashrank-reranker-plugin)**
:   Reranker plugins built on FlashRank. As a multiple-choice solver, it picks the best answer from a list of candidates, and the common query framework can use it to rank skill answers. It can also extract the most relevant sentence from a passage.

**[ovos-memory-plugins](https://github.com/OpenVoiceOS/ovos-memory-plugins)**
:   Give your OpenVoiceOS persona a memory. Loaded by ovos-persona as the memory of a persona.

    !!! warning "Alpha channel only"
        This package has no stable release, and no stable `ovos-persona` release loads memory plugins. Install both with `pip install -U --pre ovos-persona ovos-memory-plugins`.

**[ovos-persona](https://github.com/OpenVoiceOS/ovos-persona)**
:   The persona pipeline (the `PersonaService` class) brings multi-persona management to OpenVoiceOS (OVOS), enabling interactive conversations with virtual assistants. 🎙️ With personas, you can customize how queries are handled by assigning specific solvers to each persona.

**[ovos-persona-server](https://github.com/OpenVoiceOS/ovos-persona-server)**
:   A single HTTP server that exposes one or more OVOS personas as eight concurrent API surfaces — so any LLM client (OpenAI SDK, LangChain, Ollama tools, Anthropic SDK, Google Gemini SDK, Cohere SDK, HuggingFace TGI client, AWS Bedrock client, or any A2A agent) can talk to your OVOS persona without changes.

    !!! warning "Alpha channel only"
        The stable release serves one persona through the OpenAI and Ollama APIs only. The eight API surfaces and more than one persona need `pip install -U --pre ovos-persona-server`.

**[ovos-solver-BM25-plugin](https://github.com/OpenVoiceOS/ovos-solver-BM25-plugin)**
:   Solver plugins that retrieve answers from a corpus of documents with the BM25 algorithm. They give a lightweight baseline for question answering, summarization and reranking. Registers under the `opm.solver.question`, `opm.solver.summarization`, `opm.solver.reading_comprehension` and `opm.solver.multiple_choice` groups.

**[ovos-solver-failure-plugin](https://github.com/OpenVoiceOS/ovos-solver-failure-plugin)**
:   Extreme fallback, just complains it does not have a brain. Loaded by ovos-persona, which answers free-form questions with it.

**[ovos-solver-plugin-aiml](https://github.com/OpenVoiceOS/ovos-solver-plugin-aiml)**
:   A rule-based chatbot answer engine for OVOS, using AIML pattern matching. Loaded by ovos-persona, which answers free-form questions with it.

**[ovos-solver-plugin-rivescript](https://github.com/OpenVoiceOS/ovos-solver-plugin-rivescript)**
:   A rule-based chatbot answer engine for OVOS, using RiveScript pattern matching. Loaded by ovos-persona, which answers free-form questions with it.


## PHAL plugins (21)

Each is a PHAL (Platform/Hardware Abstraction Layer) plugin, loaded by ovos-PHAL to bridge hardware or OS-level events onto the messagebus. See [PHAL](phal.md).

**[ovos-PHAL](https://github.com/OpenVoiceOS/ovos-PHAL)**
:   Plugin based Hardware Abstraction Layer.

**[ovos-PHAL-plugin-alsa](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-alsa)**
:   controls system volume with alsa.

**[ovos-PHAL-plugin-app-launcher](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-app-launcher)**
:   PHAL plugin for OpenVoiceOS that handles OS-level desktop application management on behalf of ovos-skill-application-launcher (or any other bus client).

**[ovos-PHAL-plugin-camera](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-camera)**
:   This plugin allows users to interact with cameras using OpenCV or libcamera, take snapshots, and serve video streams over HTTP. It also provides methods for handling camera operations via messagebus events.

**[ovos-PHAL-plugin-connectivity-events](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-connectivity-events)**
:   Monitors network state and exposes it via messagebus.

**[ovos-PHAL-plugin-dkms-patterns](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-dkms-patterns)**
:   ⚠️ Shows the listener states on the pattern LEDs of the DKMS drivers for the SJ201, Mark 1, AIY and ReSpeaker 2-Mic boards. It plays a sound on the wake word when the driver has a buzzer. It is not on PyPI.

**[ovos-PHAL-plugin-dotstar](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-dotstar)**
:   PHAL plugin driving DotStar-type LEDs on ReSpeaker 2/4/6/8-mic HATs and the Adafruit VoiceBonnet.

**[ovos-PHAL-plugin-gpsd](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-gpsd)**
:   Exposes location readings from the `gpsd` daemon (USB/serial GPS receivers) to the assistant.

**[ovos-PHAL-plugin-hotkeys](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-hotkeys)**
:   plugin for Keyboard hotkeys, define key combos to trigger bus events.

**[ovos-PHAL-plugin-ipgeo](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-ipgeo)**
:   Autoconfigure default location based on ip address via ip-api.com.

**[ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1)**
:   handles integration with the Mycroft Mark1 hardware.

**[ovos-PHAL-plugin-mk2-v6-fan-control](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk2-v6-fan-control)**
:   **Archived.** PHAL plugin controlling the cooling fan on the Mycroft Mark II v6 development kit.

**[ovos-PHAL-plugin-network-info](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-network-info)**
:   ⚠️ A placeholder for a PHAL plugin that reports the IP addresses and Wi-Fi network of the device. The default branch holds only a license file.

**[ovos-PHAL-plugin-network-manager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-network-manager)**
:   Provides the network-management interface for NetworkManager-based systems, using `nmcli` for all communication with NetworkManager.

**[ovos-PHAL-plugin-oauth](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-oauth)**
:   ⚠️ Early-stage — bridges the `oauth.*` bus messages so a skill can register an OAuth application and have the OVOS shell drive the authorization flow, storing the resulting credentials.

**[ovos-PHAL-plugin-pulseaudio](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-pulseaudio)**
:   controls system volume with pulseaudio.

**[ovos-PHAL-plugin-system](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-system)**
:   Provides system specific commands to OVOS. The dbus interface for this plugin is not yet established.

**[ovos-PHAL-plugin-termux](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-termux)**
:   A PHAL plugin that translates volume, vibration and camera bus messages into `termux-api` calls, so those commands work on an Android device that runs Termux. Pairs with ovos-skill-volume for voice control of volume.

**[ovos-PHAL-plugin-tools](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-tools)**
:   A PHAL (Platform / Hardware Abstraction Layer) service provider that exposes all installed OPM ToolBox plugins (opm.agents.toolbox entry-point group) as a unified bus API.

**[ovos-PHAL-plugin-wallpaper-manager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-wallpaper-manager)**
:   This PHAL plugin provides a central wallpaper management interface for homescreens and other desktops.

**[ovos-PHAL-sensors](https://github.com/OpenVoiceOS/ovos-PHAL-sensors)**
:   Expose sensor data from your OVOS device to various systems.


## Media / OCP plugins (29)

Unless noted otherwise, these are part of the OVOS Common Play (OCP) media stack; loaded by ovos-media (or the legacy ovos-audio service) to resolve or play a given media type. See [Media playback plugins](media-plugins.md).

### MediaProvider plugins

These register under the `opm.media.provider` plugin type (see [ovos-media](ovos-media.md)). The OCP pipeline calls `search()` on them directly, in-process, taking over the catalog/search half of the OCP skill each one names.

!!! note "Loaded by the OCP pipeline"
    All eleven MediaProvider repositories ship PyPI alphas. The OCP pipeline
    (`ovos-ocp-pipeline-plugin`) loads every installed `opm.media.provider` plugin and
    calls `search()` on it in-process. Set `media_providers.enabled` to `false` in the OCP
    pipeline config to turn this off.

!!! warning "Alpha channel only"
    No MediaProvider plugin has a stable release, and no stable `ovos-ocp-pipeline-plugin`
    release loads them. Install both with `pip install -U --pre <name>`.

**[ovos-media-provider-bandcamp](https://github.com/OpenVoiceOS/ovos-media-provider-bandcamp)**
:   MediaProvider plugin for Bandcamp, replacing [ovos-skill-bandcamp](https://github.com/OpenVoiceOS/ovos-skill-bandcamp).

**[ovos-media-provider-local](https://github.com/OpenVoiceOS/ovos-media-provider-local)**
:   MediaProvider plugin for locally stored media files.

**[ovos-media-provider-pyradios](https://github.com/OpenVoiceOS/ovos-media-provider-pyradios)**
:   MediaProvider plugin for radio-browser/pyradios, replacing [ovos-skill-pyradios](https://github.com/OpenVoiceOS/ovos-skill-pyradios).

**[ovos-media-provider-somafm](https://github.com/OpenVoiceOS/ovos-media-provider-somafm)**
:   MediaProvider plugin for SomaFM, replacing [ovos-skill-somafm](https://github.com/OpenVoiceOS/ovos-skill-somafm).

**[ovos-media-provider-soundcloud](https://github.com/OpenVoiceOS/ovos-media-provider-soundcloud)**
:   MediaProvider plugin for SoundCloud, replacing [ovos-skill-soundcloud](https://github.com/OpenVoiceOS/ovos-skill-soundcloud).

**[ovos-media-provider-tunein](https://github.com/OpenVoiceOS/ovos-media-provider-tunein)**
:   MediaProvider plugin for TuneIn, replacing [ovos-skill-tunein](https://github.com/OpenVoiceOS/ovos-skill-tunein).

**[ovos-media-provider-youtube](https://github.com/OpenVoiceOS/ovos-media-provider-youtube)**
:   MediaProvider plugin for YouTube, replacing [ovos-skill-youtube](https://github.com/OpenVoiceOS/ovos-skill-youtube).

**[ovos-media-provider-youtube-music](https://github.com/OpenVoiceOS/ovos-media-provider-youtube-music)**
:   MediaProvider plugin for YouTube Music, replacing [ovos-skill-youtube-music](https://github.com/OpenVoiceOS/ovos-skill-youtube-music).

**[ovos-media-provider-mass](https://github.com/OpenVoiceOS/ovos-media-provider-mass)**
:   MediaProvider plugin for [Music Assistant](https://www.music-assistant.io), the catalog/search half of the Music Assistant integration; superseding the search half of `ovos-skill-music-assistant`. Playback is handled separately by the companion `ovos-media-plugin-mass` backend.

**[ovos-media-provider-news](https://github.com/OpenVoiceOS/ovos-media-provider-news)**
:   MediaProvider plugin for broadcast news feeds, replacing [ovos-skill-news](https://github.com/OpenVoiceOS/ovos-skill-news). Ships its own curated feed catalog and scores each feed against query title, language, and region.

**[ovos-media-provider-spotify](https://github.com/OpenVoiceOS/ovos-media-provider-spotify)**
:   MediaProvider plugin for [Spotify](https://spotify.com), replacing the search half of [ovos-skill-spotify](https://github.com/OpenVoiceOS/ovos-skill-spotify). Queries the Spotify Web API for tracks, artists, and albums; playback is handled separately by the companion [ovos-media-plugin-spotify](https://github.com/OpenVoiceOS/ovos-media-plugin-spotify) backend.

### Playback backends and legacy OCP plugins

**[ovos-media-plugin-mass](https://github.com/OpenVoiceOS/ovos-media-plugin-mass)**
:   Music Assistant playback backend. It controls Music Assistant players and plays the `library://<type>/<id>` URIs from the Music Assistant catalog. One package serves both the legacy ovos-audio service and the ovos-media service.

**[ovos-media-classifier](https://github.com/OpenVoiceOS/ovos-media-classifier)**
:   A self-describing, pluggable media-intent classifier that decides what kind of media a request wants ("play some music", "watch an anime") so the OCP pipeline can route it to the right provider. Registers under the `opm.media.classifier` entry point; not loaded by the `ovos-media` daemon itself.

    !!! warning "Alpha channel only"
        The `ovos-ocp-pipeline-plugin` prerelease (`pip install -U --pre ovos-ocp-pipeline-plugin`) installs this classifier as a dependency. A stable `ovos-ocp-pipeline-plugin` release does not use it.

**[ovos-media-plugin-mpv](https://github.com/OpenVoiceOS/ovos-media-plugin-mpv)**
:   An audio/video backend plugin that drives the MPV media player, with play/pause/stop/seek controls and volume management. Loaded by ovos-media (or the legacy ovos-audio service) when MPV is configured as the active playback backend.

**[ovos-media-plugin-ffplay](https://github.com/OpenVoiceOS/ovos-media-plugin-ffplay)**
:   A playback backend plugin wrapping ffplay (the FFmpeg player). Loaded by ovos-media (or the legacy ovos-audio service) when ffplay is configured as the active playback backend.

**[ovos-media-plugin-cli](https://github.com/OpenVoiceOS/ovos-media-plugin-cli)**
:   A generic command-line playback backend: it shells out to any CLI media player, or auto-detects the best available one (sox, mpg123, paplay, aplay, afplay) per platform. Loaded by ovos-media (or the legacy ovos-audio service) as a fallback or explicit backend.

**[ovos-media](https://github.com/OpenVoiceOS/ovos-media)**
:   ⚠️ **Work in progress** — pre-release software, under active development and not yet deployed in OpenVoiceOS; APIs may change without notice. Published in the open for transparency; do not depend on it in production yet.

**[ovos-media-plugin-chromecast](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast)**
:   chromecast plugin for ovos-audio and ovos-media.

**[ovos-media-plugin-mplayer](https://github.com/OpenVoiceOS/ovos-media-plugin-mplayer)**
:   Mplayer plugin for ovos-media.

**[ovos-media-plugin-spotify](https://github.com/OpenVoiceOS/ovos-media-plugin-spotify)**
:   spotify plugin for ovos-audio and ovos-media.

**[ovos-media-plugin-vlc](https://github.com/OpenVoiceOS/ovos-media-plugin-vlc)**
:   vlc plugin for ovos-media.

**[ovos-ocp-audio-plugin](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin)**
:   OVOS Common Play is a full-fledged voice media player packaged as a mycroft audio plugin.

**[ovos-ocp-bandcamp-plugin](https://github.com/OpenVoiceOS/ovos-ocp-bandcamp-plugin)**
:   allows OCP to play bandcamp urls, streams will be extracted at playback time.

**[ovos-ocp-files-plugin](https://github.com/OpenVoiceOS/ovos-ocp-files-plugin)**
:   Packaging of the audio-metadata library for OVOS, adding MP4 support and a maintained PyPI release; used to read audio file tags.

**[ovos-ocp-m3u-plugin](https://github.com/OpenVoiceOS/ovos-ocp-m3u-plugin)**
:   allows OCP to play .m3u playlist urls. The plugin returns the first stream URL in the playlist.

**[ovos-ocp-news-plugin](https://github.com/OpenVoiceOS/ovos-ocp-news-plugin)**
:   allows OCP to play urls for some news providers, this plugin will extract the real stream at playback time.

**[ovos-ocp-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin)**
:   OVOS plugin for specialized media handling.

**[ovos-ocp-rss-plugin](https://github.com/OpenVoiceOS/ovos-ocp-rss-plugin)**
:   allows OCP to play rss feeds, the plugin will extract the first playable stream.

**[ovos-ocp-youtube-plugin](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin)**
:   allows OCP to play youtube urls.


## Translation plugins (7)

Unless noted otherwise, these register under `opm.lang.translate` / `opm.lang.detect` and are used wherever OVOS needs to detect or translate free text, including skills and transformer plugins. See [Translation plugins](translation-plugins.md).

**[ovos-google-translate-plugin](https://github.com/OpenVoiceOS/ovos-google-translate-plugin)**
:   The plugin is used in a wider context to translate utterances/texts on demand (e.g. from solvers and ovos-bidirectional-translation-plugin).

**[ovos-lang-detector-classics-plugin](https://github.com/OpenVoiceOS/ovos-lang-detector-classics-plugin)**
:   Language detectors built on CLD2, CLD3, fastlang and langdetect, plus a voting detector that averages their predictions.

    !!! warning "Alpha channel only"
        This plugin has no stable release. Install it with `pip install -U --pre ovos-lang-detector-classics-plugin`.

**[ovos-lang-detector-fasttext-plugin](https://github.com/OpenVoiceOS/ovos-lang-detector-fasttext-plugin)**
:   fasttext-language-identification is the companion language detector for the NLLB model.

**[ovos-plugin-linguonnx](https://github.com/OpenVoiceOS/ovos-plugin-linguonnx)**
:   One package with two plugins built on linguonnx: a language detector (`opm.lang.detect`) and a translator (`opm.lang.translate`). Both run offline on `onnxruntime` without PyTorch.

**[ovos-translate-plugin-nllb](https://github.com/OpenVoiceOS/ovos-translate-plugin-nllb)**
:   Language Plugin for NLLB200 language translator.

**[ovos-translate-server](https://github.com/OpenVoiceOS/ovos-translate-server)**
:   Wraps any OVOS translation/language-detection plugin as a standalone HTTP microservice. Called over HTTP by ovos-translate-server-plugin (or any client speaking its API) instead of loading a translation plugin in-process.

**[ovos-translate-server-plugin](https://github.com/OpenVoiceOS/ovos-translate-server-plugin)**
:   A client-side translation/language-detection plugin that forwards text to a remote ovos-translate-server instance over HTTP.


## Pipeline / Intent plugins (11)

Unless noted otherwise, these register under `opm.pipeline` and are loaded by ovos-core's intent service to match utterances to skills. See [Pipelines](pipelines-overview.md).

**[ovos-good-manners-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-good-manners-pipeline-plugin)**
:   ⚠️ Being rewritten from a Mycroft skill. A pipeline plugin that observes each utterance without matching it: it detects polite phrases and foul language with per-language vocabulary files, then speaks a compliment after a streak of polite requests or a reprimand after foul language, once the utterance is handled. Each session keeps its own streak. Add `ovos-good-manners-pipeline-plugin` as the first item of `intents.pipeline` in `mycroft.conf`.

**[ovos-markov-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-markov-pipeline-plugin)**
:   An intent pipeline plugin that trains one word-level Markov chain per intent and picks the intent whose model has the lowest perplexity for a given utterance, sitting between pattern-matchers (Adapt, padacioso) and trained classifiers (Padatious) in modeling approach.

**[intent-test-set](https://github.com/OpenVoiceOS/intent-test-set)**
:   A curated dataset of labeled utterances for benchmarking intent pipeline plugins against each other. Consumed by benchmarking pipelines and test suites; not loaded at runtime.

**[ovos-adapt-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-adapt-pipeline-plugin)**
:   The Adapt Intent Parser is a flexible and extensible intent definition and determination framework. It is intended to parse natural language text into a structured intent that can then be invoked programatically.

**[ovos-common-query-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin)**
:   The OVOS Common Query Framework is designed to answer questions by gathering answers from several skills and selecting the best one.

**[ovos-hierarchical-knn-pipeline](https://github.com/OpenVoiceOS/ovos-hierarchical-knn-pipeline)**
:   An intent matching pipeline for OpenVoiceOS (OVOS), powered by a two-stage hierarchical k-NN classifier backed by IBM Granite embeddings and a FAISS index.

**[ovos-hivemind-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-hivemind-pipeline-plugin)**
:   Sends an utterance that reaches it in the pipeline to a remote [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) server (hivemind-core), which answers with its own skills or agent.

    !!! warning "Alpha channel only"
        The stable release does not complete the connection to hivemind-core. Install the prerelease with `pip install -U --pre ovos-hivemind-pipeline-plugin`.

**[ovos-m2v-pipeline](https://github.com/OpenVoiceOS/ovos-m2v-pipeline)**
:   An intent matching pipeline for OpenVoiceOS (OVOS), powered by the Model2Vec model for intent classification.

**[ovos-padatious-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-padatious-pipeline-plugin)**
:   An efficient and agile neural network intent parser.

    !!! warning "Alpha channel only"
        The prerelease (`pip install -U --pre ovos-padatious`) is implemented in pure numpy with a FANN-compatible model format. The stable release needs the native FANN library through the `fann2` package.

**[ovos-tool-adapters](https://github.com/OpenVoiceOS/ovos-tool-adapters)**
:   Bridges MCP (Model Context Protocol) and UTCP (Universal Tool Calling Protocol) servers into the OVOS agentic loop as standard ToolBox plugins.

**[padatious_cache](https://github.com/OpenVoiceOS/padatious_cache)**
:   Pre-trained Padatious intent classifiers to significantly accelerate the first boot and skill loading of OpenVoiceOS.


## Transformer plugins (8)

Unless noted otherwise, these register under an `opm.transformer.*` group to hook into a stage of the pipeline. ovos-dinkum-listener loads the audio transformers. ovos-core loads the text, metadata and intent transformers. ovos-audio loads the dialog and TTS transformers. See [Transformer plugins](transformer-plugins.md).

**[ovos-audio-transformer-plugin-bandpass](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-bandpass)**
:   An audio transformer that band-pass filters captured speech before STT, attenuating energy outside a configurable range (the telephone band, 300–3400 Hz, by default) to strip non-phonetic rumble and hiss. Registers under `opm.transformer.audio`; loaded by ovos-dinkum-listener before the STT stage.

**[ovos-transcription-validator-plugin](https://github.com/OpenVoiceOS/ovos-transcription-validator-plugin)**
:   An utterance transformer that asks an OpenAI-compatible LLM (OpenAI API, Ollama or a custom server) to check each STT transcription, and filters out garbled, nonsensical or incomplete utterances before skills see them. It registers under the legacy `neon.plugin.text` group, which the plugin manager loads as an utterance transformer.

**[ovos-tts-transformer-audiosr](https://github.com/OpenVoiceOS/ovos-tts-transformer-audiosr)**
:   An engine-agnostic TTS transformer that upscales the waveform from any TTS plugin to 48 kHz just before playback, recovering high-frequency detail lost by low-sample-rate voices without retraining. Registers under `opm.transformer.tts`; loaded by ovos-audio after the TTS stage and before playback.

**[ovos-audio-transformer-plugin-ggwave](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-ggwave)**
:   Audio transformer plugin wrapping ggwave (data-over-sound) so OVOS can receive audio QR codes such as Wi-Fi setup credentials spoken through a speaker.

**[ovos-audio-transformer-plugin-speechbrain-langdetect](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-speechbrain-langdetect)**
:   spoken language detector for ovos.

**[ovos-typed-slots-transformer](https://github.com/OpenVoiceOS/ovos-typed-slots-transformer)**
:   ⚠️ Early-stage. A typed-slots transformer that marks `number`, `date`, `duration`, `color` and `language` spans in the candidate utterances, as OVOS-TRANSFORM-1 §3.7 describes. It reads numbers with [numtag](https://github.com/TigreGotico/numtag) and dates with [chronologia](https://github.com/TigreGotico/chronologia). It registers under `opm.transformer.typed_slots`, and ovos-core loads it.

    !!! warning "Alpha channel only"
        This plugin has no stable release, and no stable `ovos-core` release loads typed-slots transformers.

**[ovos_tts_transformer_FlashSR](https://github.com/OpenVoiceOS/ovos_tts_transformer_FlashSR)**
:   Audio super-resolution for OpenVoiceOS speech synthesis. FlashSR upsamples the audio produced by any TTS plugin from 16 kHz to 48 kHz just before playback, recovering high-frequency detail that low-sample-rate voices discard. The result is brighter, less muffled speech without retraining or replacing your existing voice.

**[ovos_tts_transformer_NovaSR](https://github.com/OpenVoiceOS/ovos_tts_transformer_NovaSR)**
:   Audio super-resolution for OpenVoiceOS speech synthesis. NovaSR upsamples the audio produced by any TTS plugin from 16 kHz to 48 kHz just before playback, recovering high-frequency detail that low-sample-rate voices discard. The result is brighter, less muffled speech without retraining or replacing your existing voice.


## Hardware / OS images (16)

Unless noted otherwise, these are consumed by device images and build tooling (raspOVOS, ovos-buildroot) rather than by the runtime software stack directly.

**[aiy-bonnet-dkms](https://github.com/OpenVoiceOS/aiy-bonnet-dkms)**
:   ⚠️ Linux 6.12 DKMS drivers for the Google AIY Vision Bonnet, with patterns for its LED and buzzer. Install it from the repository: raspOVOS, ovos-buildroot and ovos-installer do not.

**[buildroot](https://github.com/OpenVoiceOS/buildroot)**
:   Buildroot is a simple, efficient and easy-to-use tool to generate embedded Linux systems through cross-compilation.

**[mycroft-mark1-dkms](https://github.com/OpenVoiceOS/mycroft-mark1-dkms)**
:   ⚠️ Linux DKMS drivers for the Mycroft Mark 1: eyes, mouth, button and audio. Install them from the repository: raspOVOS, ovos-buildroot and ovos-installer do not.

**[mycroft-mark1-firmware](https://github.com/OpenVoiceOS/mycroft-mark1-firmware)**
:   This repository holds the code run on the Arduino within a Mycroft unit. It manages the eyes, the mouth, and the button. The code is written entirely in C++ with Arduino's standard library.

**[mycroft-sj201-dkms](https://github.com/OpenVoiceOS/mycroft-sj201-dkms)**
:   ⚠️ Linux DKMS drivers for the SJ201 board of the Mycroft Mark II: LED ring, microphones and amplifier, with systemd boot units and a PHAL plugin for the ring. [ovos-installer](ovos-installer.md) builds the drivers on a Mark II.

**[ovos-buildroot](https://github.com/OpenVoiceOS/ovos-buildroot)**
:   A minimalistic Linux OS bringing the open source voice assistant ovos-core to embedded, low-spec headless and/or small (touch)screen devices.

**[ovos-hardware-helpers](https://github.com/OpenVoiceOS/ovos-hardware-helpers)**
:   A small library to help with specific hardware.

**[ovos-i2c-detection](https://github.com/OpenVoiceOS/ovos-i2c-detection)**
:   A small repo containing auto-detection scripts for i2c devices.

**[ovos-i2csound](https://github.com/OpenVoiceOS/ovos-i2csound)**
:   Script for i2c HAT detection and configuration on a Raspberry Pi.

**[ovos-mark1-utils](https://github.com/OpenVoiceOS/ovos-mark1-utils)**
:   small library to interact with a Mycroft Mark1 faceplate via the messagebus.

**[ovos-start](https://github.com/OpenVoiceOS/ovos-start)**
:   The web setup wizard at start.openvoiceos.org: the user picks language, device and voice options, copies an install command, follows live installation progress and then checks the speaker and microphone.

**[ovos-start-launcher](https://github.com/OpenVoiceOS/ovos-start-launcher)**
:   The device-side launcher of OVOS Start. Its `v2.sh` script checks the wizard choices, starts ovos-installer and sends progress and error-report links back to the wizard.

**[ovos-systemd](https://github.com/OpenVoiceOS/ovos-systemd)**
:   A legacy, unmaintained set of example systemd unit files written for the old `mycroft-core`
    stack (predating OVOS's own systemd packaging). It is not part of any OVOS
    install path. The [`ovos-installer`](ovos-installer.md) and [raspOVOS](install-raspovos.md)
    each ship their own systemd units; see
    [Production Operations](production-operations.md#keep-services-running-systemd-units) for
    examples.

**[raspOVOS](https://github.com/OpenVoiceOS/raspOVOS)**
:   raspOVOS is the flagship OpenVoiceOS experience for the Raspberry Pi: ready-to-flash images that turn a Pi into a voice assistant.

**[raspovos-audio-setup](https://github.com/OpenVoiceOS/raspovos-audio-setup)**
:   Automatic audio configuration for Raspberry Pi devices running OpenVoiceOS.

**[respeaker-2mic-dkms](https://github.com/OpenVoiceOS/respeaker-2mic-dkms)**
:   ⚠️ Linux 6.12 DKMS driver for the Seeed ReSpeaker 2-Mic Pi HAT: LED patterns, button and audio codec. Install it from the repository: raspOVOS, ovos-buildroot and ovos-installer do not.


## Tooling & CI (17)

Unless noted otherwise, these are standalone developer or operator tools, not a runtime dependency of the OVOS stack.

**[gh-automations](https://github.com/OpenVoiceOS/gh-automations)**
:   Reusable GitHub Actions workflows and Python scripts for the OpenVoiceOS ecosystem.

**[ngi0-notebooks](https://github.com/OpenVoiceOS/ngi0-notebooks)**
:   Notebooks that train and measure wake words and text-to-speech voices for OVOS. Each notebook runs in a browser on Kaggle with no local install.

**[ovos-busmon](https://github.com/OpenVoiceOS/ovos-busmon)**
:   Live monitor, capture, and injection tool for the OpenVoiceOS messagebus. Stream every bus message to a browser, filter by type (glob), inspect payloads, export captures as JSONL, and inject messages directly from the UI.

**[ovos-docker](https://github.com/OpenVoiceOS/ovos-docker)**
:   Dockerfiles, Buildx Bake configuration and compose files for the OVOS container images. See its [documentation](https://openvoiceos.github.io/ovos-docker/) and [Running OVOS in Containers](docker-deployment.md).

**[ovos-docker-stt](https://github.com/OpenVoiceOS/ovos-docker-stt)**
:   Docker/Podman compose files that run an OVOS STT plugin as a standalone speech-to-text container service.

**[ovos-docker-tts](https://github.com/OpenVoiceOS/ovos-docker-tts)**
:   Docker/Podman compose files that run an OVOS TTS plugin as a standalone text-to-speech container service.

**[ovos-docker-tx](https://github.com/OpenVoiceOS/ovos-docker-tx)**
:   Docker/Podman compose files that run an OVOS translation plugin as a standalone translation container service.

**[ovos-docs-viewer](https://github.com/OpenVoiceOS/ovos-docs-viewer)**
:   in terminal docs viewer.

**[ovos-installer](https://github.com/OpenVoiceOS/ovos-installer)**
:   Installer for Open Voice OS (OVOS) and HiveMind on Linux and macOS. Supports interactive installs, scenario-based automation, and optional container deployment.

**[ovos-plugin-arena](https://github.com/OpenVoiceOS/ovos-plugin-arena)**
:   A GitHub-native benchmarking and voting arena for OVOS plugins: reproducible benchmark scripts rank plugins on labelled datasets, and blind A/B battles let people refine the rankings. It publishes a static site and needs no server or database.

**[ovos-spec-tools](https://github.com/OpenVoiceOS/ovos-spec-tools)**
:   Reference implementation of the OVOS [formal specifications](architecture-specs.md) — the low-level, dependency-light primitives those specifications describe.

**[ovos-test-harness](https://github.com/OpenVoiceOS/ovos-test-harness)**
:   The executable conformance test framework for the specifications in the architecture repository. It runs cross-repo integration tests that check what MUST happen on the messagebus.

**[ovos-tools](https://github.com/OpenVoiceOS/ovos-tools)**
:   A grab-bag of helper scripts for developing, testing, and administering OVOS devices.

**[ovos-wyoming-docker](https://github.com/OpenVoiceOS/ovos-wyoming-docker)**
:   A collection of Docker images for running OVOS services using the Wyoming Protocol.

**[ovos-yaml-editor](https://github.com/OpenVoiceOS/ovos-yaml-editor)**
:   The OpenVoiceOS Config Editor is a web-based application for managing and editing the configuration files of OpenVoiceOS, supporting YAML and JSON formats. It provides an easy-to-use interface for modifying and saving configuration data, making it simple for users to adjust system settings.

**[wyoming-ovos-stt](https://github.com/OpenVoiceOS/wyoming-ovos-stt)**
:   expose OVOS STT plugins via wyoming for usage with the Home Assistant Voice PE.

**[wyoming-ovos-tts](https://github.com/OpenVoiceOS/wyoming-ovos-tts)**
:   expose OVOS TTS plugins via wyoming for usage with the Home Assistant Voice PE.


## Datasets & Models (3)

These are consumed by training or benchmarking pipelines and plugin test suites; none are loaded at runtime.

**[ovos-datasets](https://github.com/OpenVoiceOS/ovos-datasets)**
:   Text datasets for OVOS: OCP entities, media types and sentences, utterance tags, coreference data and world names. Licensed CC BY-SA 4.0.

**[ovos-ww-community-dataset](https://github.com/OpenVoiceOS/ovos-ww-community-dataset)**
:   Wake-word training data provided by the OpenVoiceOS/Mycroft Community.

**[voices_demo](https://github.com/OpenVoiceOS/voices_demo)**
:   Audio samples demonstrating available TTS voices, for comparing options before configuring one.


## Project infrastructure (web/blog) (4)

Public-facing website or blog infrastructure for the project; not part of the runtime software stack.

**[ovos-blogs](https://github.com/OpenVoiceOS/ovos-blogs)**
:   This is the existing blog-starter plus TypeScript.

**[ovos-landing-page](https://github.com/OpenVoiceOS/ovos-landing-page)**
:   A community-driven, open-source AI voice platform.

**[ovos-org-website](https://github.com/OpenVoiceOS/ovos-org-website)**
:   Test repo for ovos webpage.

**[ovos-technical-manual](https://github.com/OpenVoiceOS/ovos-technical-manual)**
:   the OVOS project documentation is written and maintained by users just like you!


## Meta & infrastructure / other components (47)

Repositories that do not fit a single functional category above: organization-wide
templates, legacy/reference components, standalone libraries the ecosystem depends
on, and assets used across projects.

**[.github](https://github.com/OpenVoiceOS/.github)**
:   The organization-wide `.github` repository: issue/PR templates and the profile README shown on the [OpenVoiceOS](https://github.com/OpenVoiceOS) organization page. Read by GitHub itself, not by any OVOS service.

**[beta-technical-manual](https://github.com/OpenVoiceOS/beta-technical-manual)**
:   The beta technical manual: the working copy of the developer documentation, kept in step with the code and validated against source. Maintainers sync its content into ovos-technical-manual by hand.

**[DrQA](https://github.com/OpenVoiceOS/DrQA)**
:   A PyTorch implementation of the "Reading Wikipedia to Answer Open-Domain Questions" paper, mirrored for reference. No OVOS component consumes it; kept as a historical reference for open-domain question answering research.

**[ovos-coreferee-plugin](https://github.com/OpenVoiceOS/ovos-coreferee-plugin)**
:   Coreference resolution plugin built on spaCy and coreferee. It rewrites text so pronouns point to their referents, for example "call Mom. tell her to buy eggs" becomes "call Mom. tell Mom to buy eggs". It also extracts semantic triples, and helps intent parsers and knowledge solvers.

**[ovos-document-chunkers](https://github.com/OpenVoiceOS/ovos-document-chunkers)**
:   A Python library that splits plain text, Markdown, HTML, PDF, DOC and DOCX documents into sentences or paragraphs to prepare text for NLP tasks. It offers several segmenters, such as SaT, WtP and PySBD.

**[ovos-persona-marketplace](https://github.com/OpenVoiceOS/ovos-persona-marketplace)**
:   A gallery of ready-made persona configurations for ovos-persona. Users preview and copy a persona's JSON, or send it to a nearby device over sound with ovos-skill-ggwave.

**[OVOS-skills-store](https://github.com/OpenVoiceOS/OVOS-skills-store)**
:   A community list where developers submit skills. It publishes a JSON feed, [skills.json](https://openvoiceos.github.io/OVOS-skills-store/skills.json), that third-party interfaces can read. The OVOS skill installer does not read it.

**[OpenVoiceOS](https://github.com/OpenVoiceOS/OpenVoiceOS)**
:   The organization's release tracker — high-level release notes across the ecosystem's many repositories. Reference only; no runtime component consumes it.

**[ovos-voice-embeddings-plugin](https://github.com/OpenVoiceOS/ovos-voice-embeddings-plugin)**
:   Voice embeddings plugin that turns a speech clip into a speaker embedding with speakeronnx. The default model is `wespeaker-resnet34`, a 256-dimension vector. It needs `onnxruntime` and `numpy` only. Registers under `opm.embeddings.voice`.

**[VocalFusionDriver](https://github.com/OpenVoiceOS/VocalFusionDriver)**
:   A Linux kernel driver for the XMOS VocalFusion microphone array, built for kernel 5.10. Used when building custom kernels for XMOS-based microphone hardware; not needed for standard installs.

**[architecture](https://github.com/OpenVoiceOS/architecture)**
:   Formal, implementation-agnostic specifications for the voice-OS application binary interface — intent template grammar, locale resource formats, and the interfaces skills and pipelines must honor. Consumed as the reference spec by [ovos-spec-tools](https://github.com/OpenVoiceOS/ovos-spec-tools) and by pipeline/skill authors checking conformance.

**[kw-template-matcher](https://github.com/OpenVoiceOS/kw-template-matcher)**
:   A standalone template-expansion and fuzzy-matching utility: it expands templates with slots, optional phrases, and alternatives, then matches free text against them with confidence scoring. Used for prototyping NLU/intent grammars. It also registers an [intent transformer](intent-transformers.md) (`opm.transformer.intent`, `ovos-keyword-template-matcher`). It is not a pipeline matcher. Its PyPI name is `keyword-template-matcher`.

**[linha-fina](https://github.com/OpenVoiceOS/linha-fina)**
:   An SVM-based intent engine that adds and removes intents at run time without retraining the whole set. It registers two `opm.pipeline` plugins: flat and domain. None is in the default pipeline.

    !!! warning "Alpha channel only"
        The prerelease (`pip install -U --pre linha-fina`) also registers a hierarchical pipeline plugin.

**[message_spec](https://github.com/OpenVoiceOS/message_spec)**
:   Reference material describing OVOS messagebus message shapes. Superseded in practice by [ovos-pydantic-models](https://github.com/OpenVoiceOS/ovos-pydantic-models), which is the actively maintained, machine-readable version of the same specification.

**[mycroft-classic-listener](https://github.com/OpenVoiceOS/mycroft-classic-listener)**
:   The original Mycroft-core listener, adapted to run on OVOS packages. Kept as a simpler alternative to ovos-dinkum-listener and as a historical reference to the classic Mark 1 implementation; not the default listener.

**[mycroft-gui-qt6](https://github.com/OpenVoiceOS/mycroft-gui-qt6)**
:   A Qt6 port of the Qt5 Mycroft GUI client, aiming for full feature parity. Acts as a GUI client that connects to ovos-gui over the [GUI protocol](gui-protocol.md); used on devices such as the Mycroft Mark II that render a native Qt interface.

**[nebulento](https://github.com/OpenVoiceOS/nebulento)**
:   A lightweight fuzzy-matching intent parser built on rapidfuzz. Available as an alternative intent-matching engine; not wired into the default OVOS pipeline stack.

**[ovos-YesNo-plugin](https://github.com/OpenVoiceOS/ovos-YesNo-plugin)**
:   A heuristic yes/no answer classifier for OpenVoiceOS. Skills use it to interpret a freeform confirmation response. It registers under `opm.agents.yesno`.

    !!! warning "Alpha channel only"
        `ask_yesno` in ovos-workshop loads this plugin through that group by default. The
        `skills.ask_yesno_plugin` key in `mycroft.conf` selects a different plugin. A stable
        `ovos-workshop` release does not use this plugin and does not have this key. It calls the
        classifier of a different package, `ovos-solver-yes-no-plugin`.

**[ovos-bidirectional-translation-plugin](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin)**
:   ⚠️ Early-stage — bundles an utterance-transformer and a dialog-transformer plugin that together let OVOS understand a request in one language and reply in the user's own language. It registers an utterance transformer, which ovos-core loads, and a dialog transformer under `opm.transformer.dialog`, which ovos-audio loads, when enabled. The stable release registers the utterance transformer under the legacy `neon.plugin.text` group, which the plugin manager loads as an utterance transformer. See [Bidirectional Translation](bidirectional-translation.md) for the design.

    !!! warning "Alpha channel only"
        The prerelease (`pip install -U --pre ovos-bidirectional-translation-plugin`) registers the utterance transformer under `opm.transformer.text`.

**[ovos-chromadb-embeddings-plugin](https://github.com/OpenVoiceOS/ovos-chromadb-embeddings-plugin)**
:   A ChromaDB-backed vector-store plugin implementing the `EmbeddingsDB` interface. Loaded by persona/memory components (such as ovos-memory-plugins' RAG backend) that need a persistent embeddings store.

**[ovos-ddg-plugin](https://github.com/OpenVoiceOS/ovos-ddg-plugin)**
:   A DuckDuckGo Instant Answers plugin. Registers a retrieval engine (`opm.agents.retrieval`) and a toolbox (`opm.agents.toolbox`). Used by ovos-persona and by [ovos-skill-ddg](https://github.com/OpenVoiceOS/ovos-skill-ddg).

    !!! warning "Alpha channel only"
        `ovos-ddg-plugin` has no stable release. Install it with `pip install -U --pre ovos-ddg-plugin`.

**[ovos-dialog-normalizer-plugin](https://github.com/OpenVoiceOS/ovos-dialog-normalizer-plugin)**
:   A dialog-transformer plugin that normalizes the text OVOS is about to speak (expanding abbreviations, numbers, etc.) before it reaches TTS. Registers under `opm.transformer.dialog`; loaded by ovos-audio before TTS.

**[ovos-gguf-plugin](https://github.com/OpenVoiceOS/ovos-gguf-plugin)**
:   A unified GGUF/llama-cpp-python wrapper providing chat, summarization, dialog rewriting, translation, language detection, and text embeddings from quantized local models. Registers multiple `opm.*` plugin types (chat and summarizer agent engines, dialog transformer, language translation and detection, text embeddings) backed by the same GGUF runtime, so it can be loaded by ovos-persona, the transformer pipeline, or memory backends depending on which capability is configured.

    !!! warning "Alpha channel only"
        `ovos-gguf-plugin` has no stable release. Install it with `pip install -U --pre ovos-gguf-plugin`.

**[ovos-legacy-mycroft-gui-plugin](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin)**
:   The reference implementation of the `opm.gui_adapter` interface: translates OVOS `SYSTEM_*` page templates into the legacy mycroft-gui Qt WebSocket protocol so existing Qt5/Qt6 clients keep working, rendering pages from its own bundled QML. Despite the name, it is the modern adapter, not a legacy shim.

    !!! warning "Alpha channel only"
        No stable `ovos-gui` release loads `opm.gui_adapter` plugins. The stable release serves the Qt WebSocket protocol itself. See [GUI Adapter Plugins](gui-adapters.md).

**[ovos-localize](https://github.com/OpenVoiceOS/ovos-localize)**
:   A GitHub-native localization platform purpose-built for OVOS skill and plugin locale files, replacing GitLocalize. Used by maintainers and translators to manage translations; see [Contribute Translations with OVOS Localize](ovos-localize-tutorial.md) for the workflow.

**[ovos-messagebus-chat-plugin](https://github.com/OpenVoiceOS/ovos-messagebus-chat-plugin)**
:   A ChatEngine agent plugin (`opm.agents.chat`) that proxies chat turns through a connected OVOS messagebus, sending each utterance through the OVOS pipeline and collecting the synthesized reply. Loaded by chat-style agent front-ends that want to drive OVOS as their backend rather than talking to it directly.

**[ovos-openai-plugin](https://github.com/OpenVoiceOS/ovos-openai-plugin)**
:   Provides OpenAI-Chat-Completions-compatible solver/persona plugins, usable against OpenAI itself or any server implementing the same `/chat/completions` contract (ollama, llama.cpp, vLLM, LocalAI). Loaded by ovos-persona when a persona is configured to use an OpenAI-compatible model.

**[ovos-option-matcher-fuzzy-plugin](https://github.com/OpenVoiceOS/ovos-option-matcher-fuzzy-plugin)**
:   A fuzzy-matching `OptionMatcherEngine` plugin, used to pick the closest matching item from a list of options a skill offers (e.g. disambiguating "the second one" or a near-miss name). It registers under `opm.agents.option_matcher`.

    !!! warning "Alpha channel only"
        `ask_selection` in the `ovos-workshop` prerelease loads this plugin by default. The `skills.ask_selection_plugin` key in `mycroft.conf` selects a different plugin. A stable `ovos-workshop` release does not use it.

**[ovos-qdrant-embeddings-plugin](https://github.com/OpenVoiceOS/ovos-qdrant-embeddings-plugin)**
:   A Qdrant-backed vector-store plugin implementing the `EmbeddingsDB` interface, an alternative to ovos-chromadb-embeddings-plugin. Loaded by persona/memory components that need a persistent embeddings store backed by Qdrant.

**[ovos-utterance-corrections-plugin](https://github.com/OpenVoiceOS/ovos-utterance-corrections-plugin)**
:   An utterance-transformer plugin that applies user-defined find/replace corrections to STT output before intent matching, to fix recurring misrecognitions. Registers under `opm.transformer.text`; loaded by ovos-core's utterance-transformer pipeline stage.

**[ovos-utterance-normalizer](https://github.com/OpenVoiceOS/ovos-utterance-normalizer)**
:   An utterance-transformer plugin that normalizes recognized text (casing, punctuation, contractions) before it reaches intent matchers. Registers under `opm.transformer.text`; loaded by ovos-core's utterance-transformer pipeline stage.

**[ovos-utterance-plugin-cancel](https://github.com/OpenVoiceOS/ovos-utterance-plugin-cancel)**
:   An utterance-transformer plugin that cancels an in-progress utterance when the user appends a cancel/nevermind phrase. Loaded by ovos-core's utterance-transformer pipeline stage.

    !!! warning "Alpha channel only"
        ovos-core does not load the stable release, because that release registers under a group that the plugin manager does not read. The prerelease (`pip install -U --pre ovos-utterance-plugin-cancel`) registers under `opm.transformer.text`.

**[ovos-wikipedia-plugin](https://github.com/OpenVoiceOS/ovos-wikipedia-plugin)**
:   Wikipedia integration exposing both a retrieval engine for RAG pipelines and a tool-use toolbox for agentic personas. Loaded by ovos-persona (as a solver/tool).

**[ovos-wolfram-alpha-plugin](https://github.com/OpenVoiceOS/ovos-wolfram-alpha-plugin)**
:   ⚠️ Marked alpha upstream — Wolfram Alpha integration providing a retrieval engine and an agent toolbox, the same dual-role pattern as ovos-wikipedia-plugin. Loaded by ovos-persona when Wolfram Alpha is configured as a solver or tool.

**[ovos-wordnet-plugin](https://github.com/OpenVoiceOS/ovos-wordnet-plugin)**
:   Exposes WordNet as a retrieval engine and an agent toolbox with lookup tools (definitions, synonyms). Loaded by ovos-persona when WordNet is configured as a solver or tool.

    !!! warning "Alpha channel only"
        No stable `ovos-persona` release loads the `opm.agents.*` groups. Install both with `pip install -U --pre ovos-persona ovos-wordnet-plugin`.

**[ovos-ww-verifier-plugin-speaker](https://github.com/OpenVoiceOS/ovos-ww-verifier-plugin-speaker)**
:   A wake-word verifier plugin that rejects wake-word triggers from voices that are not enrolled household members. Registers under `opm.wake_word.verifier`; loaded by ovos-dinkum-listener as a second-stage check after the wake-word engine fires.

    !!! warning "Alpha channel only"
        No stable `ovos-dinkum-listener` release loads wake-word verifiers. Install both with `pip install -U --pre ovos-dinkum-listener ovos-ww-verifier-plugin-speaker`.

**[ovos_assets](https://github.com/OpenVoiceOS/ovos_assets)**
:   Shared images, icons, and artwork used across OpenVoiceOS repositories and documentation. Referenced (linked or copied) by websites, GUI themes, and READMEs across the organization; not imported by running code.

**[ovoscope](https://github.com/OpenVoiceOS/ovoscope)**
:   An end-to-end testing framework for OVOS skills: it runs a full ovos-core pipeline in-process against a `FakeBus`, with no server, audio stack, or network required. Used by skill authors and CI to load real skill plugins, emit a test utterance, and assert on the resulting bus messages; see the [ovoscope skill](ovoscope-overview.md) docs.

**[padacioso](https://github.com/OpenVoiceOS/padacioso)**
:   A lightweight, dependency-light regex-based intent parser, file-format compatible with Padatious. Registers under `opm.pipeline`; loaded by ovos-core's intent service as a low-footprint alternative to the neural Padatious engine.

**[palavreado](https://github.com/OpenVoiceOS/palavreado)**
:   A keyword-based intent parser, an alternative to Adapt.

    !!! warning "Alpha channel only"
        The prerelease (`pip install -U --pre "palavreado[ovos]"`) registers under `opm.pipeline`. ovos-core's intent service loads it when it is configured as the keyword-matching pipeline stage. The stable release is only the library.

**[pi-gen](https://github.com/OpenVoiceOS/pi-gen)**
:   A fork of the official tool that builds Raspberry Pi OS images (formerly Raspbian). The raspOVOS build does not use it; not a runtime dependency.

**[pyhtmx-gui-client](https://github.com/OpenVoiceOS/pyhtmx-gui-client)**
:   A GUI client for OpenVoiceOS built with HTMX, TailwindCSS, and daisyUI instead of Qt. Connects to ovos-gui over the [GUI protocol](gui-protocol.md); an alternative renderer for devices that prefer a web-based interface.

**[quebra_frases](https://github.com/OpenVoiceOS/quebra_frases)**
:   A small utility library that chunks strings into byte-sized pieces (sentences, words, numbers) for text processing. Several components import it, for example [ovos-document-chunkers](https://github.com/OpenVoiceOS/ovos-document-chunkers), [ovos-solver-BM25-plugin](https://github.com/OpenVoiceOS/ovos-solver-BM25-plugin), [palavreado](https://github.com/OpenVoiceOS/palavreado) and [nebulento](https://github.com/OpenVoiceOS/nebulento).

**[renovate-config](https://github.com/OpenVoiceOS/renovate-config)**
:   Shared Renovate bot configuration for dependency-update pull requests across OpenVoiceOS repositories. Read by the Renovate GitHub App, not by any OVOS service.

**[rpi-linux](https://github.com/OpenVoiceOS/rpi-linux)**
:   A fork of the Raspberry Pi Foundation's Linux kernel source tree. The Raspberry Pi images of ovos-buildroot take their kernel from `raspberrypi/linux`, not from this fork. Report kernel issues upstream.

**[status](https://github.com/OpenVoiceOS/status)**
:   The open-source uptime monitor and public status page for OpenVoiceOS-hosted services, powered by Upptime. Standalone monitoring infrastructure; not part of the runtime stack.

**[wallpaper_changer](https://github.com/OpenVoiceOS/wallpaper_changer)**
:   A Python library that changes the desktop wallpaper programmatically across several Linux desktop environments. Used as a library by [ovos-PHAL-plugin-wallpaper-manager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-wallpaper-manager) to apply the wallpaper.

---
**Read next:** [Bus Events Reference](bus-events.md)
**Related:** [Core Libraries](core-libraries.md) · [Deprecated & Archived Repositories](deprecated-repos.md) · [Command-line Tools](cli-tools.md) · [Plugin Ecosystem](plugins-index.md)

