# Glossary of Terms

<!-- agent-hint
covers: Short definitions of OVOS and HiveMind terms and acronyms, and the deprecated names for them.
source: OpenVoiceOS/architecture:pipeline-1.md, OpenVoiceOS/architecture:stop-1.md, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/stop_service.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/pipeline.py, OpenVoiceOS/ovos-config:ovos_config/config.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, JarbasHiveMind/HiveMind-core:hivemind_core/config.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: concepts-overview.md
-->

This glossary defines common terms, acronyms, and concepts used throughout the OpenVoiceOS (OVOS) ecosystem. New to OVOS? Skim this first. Most pages assume these words.

??? info "Entries that cite a spec"
    An entry that links to an `OVOS-*` spec names part of the **formal vocabulary** of the
    OVOS architecture: a concept with a normative, implementation-agnostic definition, and the
    link goes to the spec that defines it. For the full set and how they fit together, see the
    **[spec index](architecture-specs.md)**. You can safely skip those links on a first read.
    They matter once you are checking a component for spec conformance, not for everyday use.

!!! tip "Day-one terms"
    Brand new and just following [Your First Skill](first-skill.md)? The entries you actually
    need first are: *terminal / shell*, *pip*, *virtual environment (venv)*, *skill*,
    *intent*, *utterance*, *wake word*, *STT*, *TTS*, *messagebus*, and *skill_id*. Everything
    else here is reference material you can meet when a page links to it.

## A

**[Adapt](adapt-pipeline.md)**
:   A keyword-based intent parser used for simple, high-confidence commands. Its `.voc` keywords use the shared template grammar ([OVOS-INTENT-1](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-1.md)).

**[Agent Engine](agent-plugins.md)**
:   (Formerly [Solver](agent-plugins.md)) A plugin that provides answers to questions or interacts with LLMs (e.g., ChatEngine, RetrievalEngine).

    !!! warning "Alpha channel only"
        Only a prerelease of `ovos-plugin-manager` has the agent engine classes. The stable release has no agent engine class. It has the solver classes.

**ASR (Automatic Speech Recognition)**
:   Another name for [STT](stt-plugins.md): it turns spoken audio into text.

**Audio Service**
:   The OVOS component ([`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio)) responsible for [TTS](tts-plugins.md) synthesis and audio playback. See [Audio Service](audio-service.md).

## B

**[Bus bridge](bus-bridge.md)**
:   A participant on the internal messagebus that terminates an external channel and relays messages between the bus and remote participants. Specified by [OVOS-BRIDGE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/bridge-1.md).

**Bus / [messagebus](bus-service.md)**
:   The WebSocket-based communication backbone of OVOS. Every service talks by sending JSON [messages](bus-service.md) over it.

## C

**[Common Playback](ocp-pipeline.md) ([OCP](ocp-pipeline.md))**
:   OpenVoiceOS Common Playback: a framework and intent handler specialized in finding and playing media (music, video, podcasts). The per-session *virtual media player* it arbitrates is specified by [OVOS-OCP-1](https://github.com/OpenVoiceOS/architecture/blob/dev/ocp-1.md).

**[Common Query](common-query.md)**
:   A pipeline plugin that sends a general-knowledge question to all skills that can answer it, then selects the best answer. Specified by [OVOS-COMMON-QUERY-1](https://github.com/OpenVoiceOS/architecture/blob/dev/common-query.md).

**Constraints file**
:   A version "filter" (a pip [constraints file](release-channels.md)) that pins which package versions a [release channel](release-channels.md) allows.

**[Context](context.md)**
:   Short-term conversational memory that a skill sets, so that a follow-up utterance can match an intent that requires it. Specified by [OVOS-CONTEXT-1](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-context.md).

**[Converse](converse-pipeline.md)**
:   A mechanism that allows skills to intercept utterances during an active session (continuous conversation). Specified by [OVOS-CONVERSE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/converse.md).

## D

**[Dialog](statements.md)**
:   A `.dialog` file holding sentences **OVOS speaks** (often with `{variables}`). The output counterpart of an intent. Its format is specified by [OVOS-INTENT-2](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-2.md), its grammar by [OVOS-INTENT-1](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-1.md).

**Dinkum Listener**
:   [`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener), the default [voice loop](speech-service.md): wake word → record → [VAD](vad-plugins.md) → [STT](stt-plugins.md).

**Dispatch-shaped topic**
:   A bus topic containing `:`, assembled from identifiers to address one specific registered handler: canonically `<skill_id>:<intent_name>`. The `:` is the marker. Only a formal specification may define a colon-bearing topic shape. [OVOS-MSG-1 §2.1.1](https://github.com/OpenVoiceOS/architecture/blob/dev/msg-1.md).

**Dotted addressed topic**
:   An ordinary `:`-free dotted topic (`<x>.<y>.<verb>`) that names a specific recipient in one of its segments, for example the legacy `{skill_id}.converse.request`. It is an addressed message, not a dispatch. Such a topic is not spec-conformant, with two exceptions. Per [OVOS-MSG-1 §2.1.1](https://github.com/OpenVoiceOS/architecture/blob/dev/msg-1.md), a dotted topic is a static string, or one of two patterns that a spec fixes: a per-component introspection topic (`<namespace>.<component_id>.<verb>`) and a per-component scheduled event (`<component_id>.<name>`). In every other case the target of the message travels in the payload (as in `ovos.common_query.request` naming its target in `data.skill_id`).

## E

**Embeddings**
:   Numeric vectors that capture the *meaning* of text (or audio/images), so similar things sit close together. Used for semantic search and [RAG memory](persona-memory.md).

**Enclosure**
:   The physical hardware housing the assistant (e.g., Mycroft [Mark 1](mark1.md)).

**Entity**
:   A specific piece of data extracted from an utterance (e.g., "London" in "What is the weather in London?").

**Entry point**
:   A line in a package's `pyproject.toml` / `setup.py` that advertises a plugin or skill class to OVOS, so [OPM](plugin-manager.md) can discover it (e.g. under `opm.stt` or `opm.skill`).

**Extras**
:   Optional install bundles in brackets, e.g. `ovos-core[mycroft]`, that pull in predefined groups of components. See [Installation](release-channels.md).

## F

**[Fallback](fallback-pipeline.md)**
:   A stage in the intent pipeline where skills can attempt to handle utterances that weren't matched by high-priority parsers. Specified by [OVOS-FALLBACK-1](https://github.com/OpenVoiceOS/architecture/blob/dev/fallback.md).

**First-match-wins**
:   The pipeline's arbitration model: the orchestrator walks the **pipeline plugins** in `session.pipeline` order and dispatches the **first** one that returns a `Match`. Ordering is *policy*: an earlier plugin gets to answer before any later plugin is asked. This (not a confidence ranking) is what lets a stage such as [Converse](converse-pipeline.md) intercept an utterance ahead of normal intent matching. [OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md).

## G

**G2P (Grapheme-to-Phoneme)**
:   The process of converting written text into phonetic representations for pronunciation. See [G2P plugins](g2p-plugins.md).

**GUI Service**
:   The component ([`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui)) that manages visual displays and [QML](qt5-gui.md)/HTML interfaces. Warning: the current ("legacy") GUI is [deprecated](gui-service.md). There is no usable OVOS GUI. [OVOS-GUI-1](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md) specifies the target display subsystem. See [Screens on OVOS](gui-status.md).

    !!! warning "Alpha channel only"
        Only a prerelease of `ovos-plugin-manager` has the `opm.gui_adapter` entry point group. [ovos-legacy-mycroft-gui-plugin](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin) is the adapter in that group for the legacy Qt clients, and it has no release on PyPI.

## H

**Headless**
:   A device with no monitor or keyboard (e.g. a Raspberry Pi you control over SSH). OVOS runs happily headless.

**home.mycroft.ai**
:   The old Mycroft AI cloud account/backend portal used for device pairing, remote skill settings, and STT. OVOS has no equivalent: it is **backendless** by design, with no account or pairing step required. See [Deprecated & Archived Repositories](deprecated-repos.md) and [Migrating from Mycroft](migrating-from-mycroft.md).

**[HiveMind](hivemind-agents.md)**
:   A protocol and ecosystem that connects satellites and clients to a server, [`hivemind-core`](https://github.com/JarbasHiveMind/HiveMind-core). The server passes their messages to an agent, such as OVOS or a persona. See [Remote Agents with HiveMind](hivemind-agents.md) and the [HiveMind community docs](https://jarbashivemind.github.io/HiveMind-community-docs/).

**`hivemind-core`**
:   In [HiveMind](hivemind-agents.md), the server that satellites and clients connect to. It passes their messages to an agent, which does the skill or LLM work. A plain `hivemind-core` does no audio processing. A mic satellite needs the [`hivemind-audio-binary-protocol`](https://github.com/JarbasHiveMind/hivemind-audio-binary-protocol) plugin for [STT](stt-plugins.md) and [TTS](tts-plugins.md) on the server. By default, a voice relay sends its audio as base64 bus messages. It needs the same plugin, or an OVOS agent that runs `ovos-dinkum-listener` and `ovos-audio`.

## I

**Intent**
:   The identified goal or request of a user's utterance (e.g., "WeatherIntent").

**Intent engine**
:   A classifier and slot extractor. It reads intent definitions and identifies the intent that an utterance triggers. A **pipeline plugin** can contain an intent engine. Intent definitions are specified by [OVOS-INTENT-3](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-3.md), and their registration on the bus by [OVOS-INTENT-4](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-4.md).

**Intent file (`.intent`)**
:   A list of example sentences **a user might say** to trigger a [skill](skill-design-guidelines.md): a *template (example-based)* intent matched by [Padatious](padatious-pipeline.md).

**[Intent Pipeline](pipelines-overview.md)**
:   The ordered sequence of parsers and matchers used to resolve an utterance into an intent. Specified by [OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md).

**IPA (International Phonetic Alphabet)**
:   A standard notation for the individual sounds of speech, used by [G2P](g2p-plugins.md) / phonemizers.

## K

**[Kirigami](qt5-gui.md)**
:   A UI framework from KDE used for building responsive OVOS GUI interfaces.

## L

**Listener**
:   The service that captures microphone audio, detects the [wake word](wake-word-plugins.md), and records speech for transcription. See [Speech Service](speech-service.md).

## M

**[Mark 1](mark1.md) / [Mark 2](mark2.md)**
:   Mycroft's reference hardware devices. The Mark 1 is a faceplate-only speaker, fully supported; the Mark 2 is a Raspberry Pi 4 device with a touchscreen, discontinued and best-effort. See [Mark 1](mark1.md) / [Mark 2](mark2.md) for current status.

**Match Contract**
:   The operation that the spec gives every **pipeline plugin**: `match(utterances, lang, session) → Match | None`. It is the "system-call ABI" of the voice OS. Returning a `Match` claims the utterance. Returning `None` declines it. In the plugin base classes, the third argument is the bus `Message`, which carries the session. A plugin with confidence tiers also has `match_high`, `match_medium` and `match_low`. For such a plugin, the suffix of the `session.pipeline` entry (`-high`, `-medium`, `-low`) selects the method that `ovos-core` calls. See [Writing a pipeline plugin](pipeline-plugin-authoring.md). [OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md).

**[Media provider](ovos-media.md#mediaprovider-plugins-replace-ocp-skills)**
:   A plugin (entry point group `opm.media.provider`) that searches a media catalog and returns candidates for a play request. The [OCP pipeline](ocp-pipeline.md#mediaprovider-plugins) loads the installed providers and searches them in its own process. Media providers replace OCP search skills.

    !!! warning "Alpha channel only"
        Only a prerelease of `ovos-ocp-pipeline-plugin` loads media providers. The stable plugin does not load them.

**Message**
:   A JSON object sent over the messagebus, containing a `type`, `data`, and `context`.

**MiniCroft**
:   A lightweight, in-process version of `ovos-core` used for end-to-end testing with [`ovoscope`](ovoscope-overview.md). Source: [ovoscope](https://github.com/OpenVoiceOS/ovoscope).

**`mycroft.conf`**
:   OVOS's main [configuration](config.md) file (JSON). OVOS merges the copies of this file in this order, and a later copy wins: the default inside the `ovos-config` package, `/usr/share/mycroft/mycroft.conf` (distribution), `/etc/mycroft/mycroft.conf` (system), then your `~/.config/mycroft/mycroft.conf`. If `/etc/xdg/mycroft/mycroft.conf` exists, OVOS also merges it, next to your file. A `system` section in the distribution or system file can restrict what your file changes. See [Configuration](config.md) for every layer.

## O

**OCP Stream Extractor**
:   A plugin that resolves abstract URIs (like YouTube links) into playable media streams. See [OCP plugins](ocp-plugins.md).

**ONNX**
:   An open, portable model format OVOS uses to run STT / TTS / wake-word neural models efficiently across platforms (CPU-friendly).

**OPM ([ovos-plugin-manager](plugin-manager.md))**
:   The library responsible for discovering and loading OVOS plugins. Source: [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager).

**Orchestrator**
:   The logical role that drives the [intent pipeline](pipelines-overview.md): it iterates the **pipeline plugins**, dispatches the winning **Match** to the owning handler on `<skill_id>:<intent_name>`, and emits the handler-lifecycle events (`ovos.intent.handler.start` / `.complete` / `.error`). In OVOS this role is filled by [ovos-core](core.md), but the spec is implementation-agnostic: any conformant orchestrator works. [OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md).

**OVOS (OpenVoiceOS)**
:   The whole open-source, privacy-respecting voice assistant platform this manual documents.

**ovos-core**
:   The "brain" service that runs skills and decides which one should answer an utterance. See [ovos-core](core.md). Source: [ovos-core](https://github.com/OpenVoiceOS/ovos-core).

**[ovos-installer](ovos-installer.md)**
:   The guided installer (a TUI wizard) that sets OVOS up for you: the recommended way to install. Source: [ovos-installer](https://github.com/OpenVoiceOS/ovos-installer).

## P

**[Padatious](padatious-pipeline.md)**
:   An example-based intent parser that uses a small neural network to match utterances against sample sentences.

**[Persona](personas.md)**
:   A configurable AI personality (backed by an [agent engine](agent-plugins.md) / LLM) that answers open-ended questions. Its pipeline plugin is specified by [OVOS-PERSONA-1](https://github.com/OpenVoiceOS/architecture/blob/dev/persona.md).

**[PHAL](phal.md)**
:   Platform & Hardware Abstraction Layer. A service that handles low-level hardware interactions (volume, buttons, etc.).

**pip**
:   Python's package installer: the command you run (`pip install ...`) to add a library or skill to a Python environment. See **virtual environment (venv)** below for *which* environment it installs into.

**Pipeline Plugin**
:   A matcher that exposes the **match contract** (see **Match Contract** in the M section). It receives the candidate utterances, the language and the session. In `ovos-core`, the session arrives inside the bus `Message`, which is the third argument. The **orchestrator** iterates the installed pipeline plugins in `session.pipeline` order, **first-match-wins**. A plugin returns a `Match` to claim the utterance, or `None` to pass. [Adapt](adapt-pipeline.md), [Padatious](padatious-pipeline.md), [Converse](converse-pipeline.md), [Fallback](fallback-pipeline.md), [OCP](ocp-pipeline.md) and [Persona](personas.md) are all pipeline plugins. [OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md).

**Plugin**
:   A swappable building block (a [STT](stt-plugins.md), [TTS](tts-plugins.md), [wake word](wake-word-plugins.md), [VAD](vad-plugins.md)… engine). Plugins change *how* OVOS works. [Skills](skill-design-guidelines.md) add *what* it can do.

## Q

**QML**
:   A declarative language used for designing the user interface of OVOS skills.

## R

**RAG (Retrieval-Augmented Generation)**
:   Fetching relevant remembered/retrieved context and giving it to an LLM *before* it answers. See [Persona Memory](persona-memory.md).

**Recency-targeted stop**
:   How the stop plugin picks a target. It asks the candidate skills if they can stop. A skill that holds `session.response_mode` (it waits for a reply) is the first candidate. The skills in `session.active_handlers` follow, newest `activated_at` first. Blacklisted skills are not candidates. The target is the first candidate in this order that answers yes. When no candidate answers yes, the target is the first candidate: the plugin does not escalate to a global stop. A global stop needs explicit global-stop words, or a session with no active skill. [OVOS-STOP-1 §4.1](https://github.com/OpenVoiceOS/architecture/blob/dev/stop-1.md).

    !!! warning "Alpha channel only"
        A stable `ovos-core` does not follow this order. It asks the skills in `session.active_skills` and stops the first one that answers yes. When none answers yes, it stops the first skill in that list.

**Release Channel**
:   A stability track, either *stable*, *testing*, or *alpha*, that controls how new the installed packages are. See [Release Channels](release-channels.md).

**Reserved `intent_name`**
:   A small set of intent names (`stop`, `converse`, `response`, `fallback`, `common_query`) that skills **must not** register, because the orchestrator dispatches them on `<skill_id>:<intent_name>` on behalf of a pipeline plugin (e.g. [Converse](converse-pipeline.md) emits `response`, **Stop** emits `stop`). Each is leased to its owning spec. [OVOS-PIPELINE-1 §7.3](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md).

## S

**[Scheduled event](scheduler-service.md)**
:   An event that a skill asks the scheduler to emit at a later time, once or on a repeat. Specified by [OVOS-SCHEDULER-1](https://github.com/OpenVoiceOS/architecture/blob/dev/scheduler-1.md).

**Satellite**
:   In [HiveMind](hivemind-agents.md), a device or app that connects to `hivemind-core`. It ranges from a text-only client to a full local voice stack. A voice satellite runs its own STT and TTS plugins and sends only text to `hivemind-core`. The default STT and TTS plugins call public servers, so speech stays on the device only with local plugins. A mic satellite sends audio for the server to process. See [Satellites](satellites.md) and [Choosing a satellite](https://jarbashivemind.github.io/HiveMind-community-docs/satellites/).

**[Session](session.md)**
:   A data structure representing a specific user interaction or conversation state across multiple turns. See **Session (carrier)** below. Its wire shape is [OVOS-SESSION-1](https://github.com/OpenVoiceOS/architecture/blob/dev/session-1.md), its lifecycle [OVOS-SESSION-2](https://github.com/OpenVoiceOS/architecture/blob/dev/session-2.md).

**Session (carrier)**
:   The per-conversation JSON state that rides inside `Message.context.session` on **every** bus message: the voice OS's "shared memory". [OVOS-SESSION-1](https://github.com/OpenVoiceOS/architecture/blob/dev/session-1.md) fixes its *wire shape* and the field registry other specs extend (e.g. `session.pipeline`, `session.response_mode`, `session.persona_id`). [OVOS-SESSION-2](https://github.com/OpenVoiceOS/architecture/blob/dev/session-2.md) fixes its *lifecycle*: who owns it, when it may be mutated, and the reserved `"default"` device session.

**[Skill](skill-design-guidelines.md)**
:   A modular add-on that gives OVOS a new ability (e.g., "Weather Skill").

**Skill Settings**
:   Per-skill configuration, optionally editable by the user. See [Skill Settings](skill-settings.md).

**`skill_id`**
:   A skill's unique identifier (e.g. `ovos-skill-weather.openvoiceos`), taken from its [entry point](plugin-manager.md). Used to namespace its settings, events, and resources.

**Solver**
:   The former name for an [Agent Engine](agent-plugins.md). You'll still see it in older configs and code.

    !!! warning "Alpha channel only"
        The Agent Engine name applies to a prerelease of `ovos-plugin-manager`. On the stable release, Solver is the current name.

**SSML (Speech Synthesis Markup Language)**
:   Tags that control *how* [TTS](tts-plugins.md) speaks a sentence: pauses, emphasis, pitch, rate. Experimental and engine-dependent: most TTS plugins ignore it. See [SSML](ssml.md).

**[STT](stt-plugins.md) ([Speech-to-Text](stt-plugins.md))**
:   The process of transcribing spoken audio into text.

**systemd**
:   The Linux service manager most OVOS installs run under. It starts each OVOS component (`ovos-core`, `ovos-audio`, …) as a background service and restarts it if it crashes. Its **unit files** describe how each service is launched (which command, which environment).

## T

**terminal / shell**
:   The text-only command window where you type commands instead of clicking things. On Linux this is usually `bash` or `zsh`. Most OVOS install and troubleshooting steps happen here.

**[Transformer](transformer-plugins.md)**
:   A plugin that modifies audio, text, or metadata as it moves through the pipeline. Specified by [OVOS-TRANSFORM-1](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md). See **Transformer Chain** below.

**Transformer Chain**
:   One of **six** ordered chains (*audio*, *utterance*, *metadata*, *intent*, *dialog*, *tts*) that reshape an artifact at a fixed point in the utterance lifecycle. Unlike a **pipeline plugin** (which decides whether to claim an utterance), every transformer in a chain **always runs** at its injection point. [OVOS-TRANSFORM-1](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md).

**TTS ([Text-to-Speech](tts-plugins.md))**
:   The process of synthesizing spoken audio from text.

## U

**[Utterance](life-of-an-utterance.md)**
:   The text transcription of a user's spoken command.

## V

**[VAD](vad-plugins.md) ([Voice Activity Detection](vad-plugins.md))**
:   The process of detecting when a user starts and stops speaking.

**virtual environment (venv)**
:   An isolated Python install with its own set of packages, kept separate from the system Python. You **activate** a venv (e.g. `source path/to/venv/bin/activate`) so that **pip** installs into that isolated copy instead of somewhere else. This matters for OVOS because a skill installed into the wrong environment won't be found by `ovos-core`.

**Visemes**
:   Visual representations of phonemes used for lip-sync animations on a GUI.

**Voice Operating System**
:   The framing the formal specs are built around: OVOS is a **platform, not a product**. Like a general-purpose OS, it defines the boundary between user input and computation, arbitrates which application handles each utterance, and exposes a stable ABI (the **match contract**) that third-party [skills](skill-design-guidelines.md) and [plugins](plugin-manager.md) run against without knowing about each other. See the [spec index](architecture-specs.md) for the OS-concept ↔ voice-OS mapping. [OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md).

**Vocabulary (`.voc`)**
:   A file of keywords / sentence fragments (not full sentences) used by *keyword (rule-based)* intents: what [Adapt](adapt-pipeline.md) and skills match against.

## W

**[Wake word](wake-word-plugins.md)**
:   The specific phrase (e.g., "Hey Mycroft") that triggers the listener to start recording.

**[Wyoming](wyoming-bridges.md)**
:   A simple voice protocol (from the Home Assistant world) that OVOS can bridge to and from.

## X

**XDG**
:   The freedesktop standard for *where* config / data / cache files live (`~/.config`, `~/.local/share`, …). OVOS follows it, so your settings aren't scattered.

## Deprecated & alias terms

Older docs, code comments, and community posts sometimes use terms that have since been replaced.
These still mean the same thing. You don't need to update anything working, but prefer the
current name in new writing:

| Old term | Current term |
|---|---|
| Solver | [Agent Engine](agent-plugins.md) |
| Intent parser | [Pipeline plugin](pipelines-overview.md) or **Intent engine** (see the I section), as the context shows |
| Hotword / wake word (as a standalone term) | [Wake word](wake-word-plugins.md). Note: this stays as written inside real identifiers, such as the `hotwords` config key and the `recognizer_loop:wakeword` bus message. |

!!! warning "Alpha channel only"
    The Solver row of this table applies to a prerelease of `ovos-plugin-manager`. On the stable release, Solver is the current term.

---

**Read next:** [Start Here](start-here.md)
**Related:** [Concepts Overview](concepts-overview.md) · [Formal Specifications](architecture-specs.md) · [Project Timeline & History](timeline.md)
