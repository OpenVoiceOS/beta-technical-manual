# The Life of an Utterance

<!-- agent-hint
covers: the path of one utterance through listener, transformers, intent pipeline, dispatch, handler lifecycle, speech output and session
source: OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/dispatcher.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/stop_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/working_session.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-audio:ovos_audio/playback.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/pipeline.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: pipelines-overview.md
-->

!!! abstract "In a nutshell"
    Follow a single spoken utterance on its whole journey through OpenVoiceOS, from
    the instant sound reaches the microphone to the moment you hear a reply. Along the way the
    system notices the wake word, records what you say, turns it into text, works out what you
    meant, does the task, and speaks back. It's a guided tour of the assembly line that handles
    everything you say to it. New to the terms here? Start with the [Glossary](glossary.md), or
    see the [Architecture Overview](architecture-overview.md) for the bigger picture.

??? info "📐 Formal specification"
    This whole journey is specified end-to-end. Audio capture, STT, and utterance dispatch come
    from **[OVOS-AUDIO-IN-1 — Audio Input Service](https://github.com/OpenVoiceOS/architecture/blob/dev/audio-in.md)**.
    The utterance lifecycle, matching, and dispatch come from
    **[OVOS-PIPELINE-1 — Utterance Lifecycle & Pipeline](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**.
    The enrichment and rewrite points along the way come from
    **[OVOS-TRANSFORM-1 — Transformer Plugins](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md)**.
    Dialog, TTS, and playback come from
    **[OVOS-AUDIO-1 — Audio Output Service](https://github.com/OpenVoiceOS/architecture/blob/dev/audio-out.md)**.
    See also the [spec index](architecture-specs.md). Spec topic names are canonical below. The
    legacy name is noted once where the code emits it.

!!! warning "Alpha channel only"
    This page describes the prerelease `ovos-core`, `ovos-dinkum-listener` and `ovos-audio`. Where this page gives a legacy name, the stable releases use only that name. The stable `ovos-dinkum-listener` 0.5.0 emits `recognizer_loop:utterance`, `recognizer_loop:record_begin` and `recognizer_loop:record_end`. The stable `ovos-audio` 1.2.0 listens on `speak` and emits `mycroft.mic.listen`. The stable `ovos-core` 2.1.1 listens on `recognizer_loop:utterance` and emits `complete_intent_failure`. Its stop pipeline waits for `skill.stop.pong` replies. It does not emit `ovos.intent.matched`, `ovos.intent.unmatched` or the `ovos.intent.handler.*` messages. It has no match limit and no handler timeout: it waits until each match call returns. It has no reserved-name rule: it activates the skill of each match that has a `skill_id`, unless the skill deactivated itself in the same round.

This guide gives a technical, step-by-step walkthrough of how an utterance is processed by
OpenVoiceOS, from the moment sound hits the microphone to the final spoken response.

The sequence diagram below traces the same eight stages across the services and bus events involved:

```mermaid
sequenceDiagram
    participant Mic as Mic
    participant Listener as Listener
    participant Bus as Bus
    participant Core as Core (IntentSvc)
    participant Skill as Skill
    participant Audio as ovos-audio
    participant Speakers as Speakers

    Mic->>Listener: raw audio stream
    Listener->>Listener: wake word + VAD<br/>detect
    Listener->>Bus: ovos.listener.<br/>record.started
    Listener->>Listener: STT transcription
    Listener->>Bus: ovos.listener.<br/>record.ended
    Listener->>Bus: ovos.utterance.handle
    Bus->>Core: ovos.utterance.handle
    Core->>Core: utterance + metadata<br/>transformers
    Core->>Core: pipeline match<br/>(stop → converse → OCP →<br/>padatious → adapt → fallback)
    Core->>Bus: ovos.intent.matched
    Core->>Bus: ovos.intent.<br/>handler.start
    Bus->>Skill: skill_id:intent_name
    Skill->>Skill: intent handler logic
    Skill->>Bus: ovos.utterance.speak
    Core->>Bus: ovos.intent.<br/>handler.complete
    Bus->>Audio: ovos.utterance.speak
    Audio->>Audio: dialog transformer +<br/>TTS + tts-transformer
    Audio->>Speakers: play WAV
    Core->>Bus: ovos.utterance.handled
```

*Diagram: a sequence from the microphone capturing raw audio through wake-word detection, STT, and the pipeline match (stop, converse, OCP, padatious, adapt, fallback) in ovos-core, to a skill's intent handler, TTS playback in ovos-audio, and the final ovos.utterance.handled event.*

---

## 1. Capture and [Wake-word](wake-word-plugins.md) Detection
**Service:** [`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener) (or similar)
**Input:** Raw audio from the microphone plugin.

The listener service is always active, monitoring a stream of audio.

-   **[VAD](vad-plugins.md) Plugin**: Continuously checks if someone is speaking.


-   **Wake-word Plugin**: Monitors the audio stream for the configured wake word (e.g., "Hey Mycroft").


-   **Trigger**: Once the wake word is detected, the listener begins recording the subsequent audio as a potential utterance.

---

## 2. [Speech-to-Text](stt-plugins.md) ([STT](stt-plugins.md))
**Service:** `ovos-dinkum-listener`
**Output:** `ovos.utterance.handle` (legacy: `recognizer_loop:utterance`) ([messagebus](bus-service.md))

Once the user stops speaking (detected by the VAD plugin), the recorded audio buffer is sent to the **STT Plugin**. Capture is bracketed by the listening-lifecycle signals `ovos.listener.record.started` / `ovos.listener.record.ended` (OVOS-AUDIO-IN-1 §6; legacy: `recognizer_loop:record_begin` / `record_end`).

-   The STT engine (e.g., Whisper, Google, Vosk) transcribes the audio into text. Before STT, the raw audio first passes through the **[audio-transformer chain](audio-transformers.md)** (OVOS-TRANSFORM-1 §3.1).


-   The listener emits an `ovos.utterance.handle` message. This is the lifecycle entry point of [OVOS-PIPELINE-1 §9.1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md), and it contains the transcription candidates in `data.utterances`.

---

## 3. Utterance and Metadata Transformation
**Service:** [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) ([Intent Service](intent-service.md)) — the **orchestrator**
**Bus Event:** `ovos.utterance.handle` (legacy: `recognizer_loop:utterance`)

The `IntentService` within `ovos-core` picks up the transcription. Before matching it to an intent, it passes it through two of the six [Transformer](transformer-plugins.md) chains ([OVOS-TRANSFORM-1](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md)):

-   **[Utterance Transformers](utterance-transformers.md)** (§3.2): These can change the text before matching. The default normalizer expands contractions. For the languages that it supports, it also writes numbers said in words as digits ("forty-two" becomes "42"). It keeps the original text as another candidate. Other plugins can correct frequent STT errors.


-   **Metadata Transformers** (§3.3): These can enrich the message context with information like the user's emotion or the current environmental noise level.

!!! warning "Alpha channel only"
    After these two chains, `ovos-core` runs the **typed-slots stage** (OVOS-TRANSFORM-1 §3.7). This stage is not a chain. One plugin computes number, date, duration, color and language values for intents that declare them. The config section is `typed_slots_transformers`. See [Transformer Plugins](transformer-plugins.md#7-typed-slots-transformers). A stable install does not have this stage.

The entry message may carry no authoritative `lang`. This happens when the producer did not know the content language for certain, a common case for STT output. In that case, the orchestrator resolves the utterance's language **once**, from session evidence (user preference, lang-detect signals), and passes that resolved tag to every pipeline plugin's `match` call for this utterance. Pipeline plugins may refine the tag they receive (a multilingual matcher may detect a different content language), but they must not re-derive it independently from session evidence. A single resolution point keeps the whole match round matching in the same language, instead of letting the result depend, unpredictably, on which pipeline plugin happens to run first.

If you set `intents.multilingual_matching`, the orchestrator tries each pipeline stage with the resolved language first. It then tries the same stage with the other enabled languages, before it goes to the next stage. See [Intent Service](intent-service.md#multilingual-matching).

---

## 4. Intent Pipeline Matching
**Service:** `ovos-core` (Intent Service)
**Process:** Ordered evaluation of matchers.

The (potentially modified) utterance is evaluated against the **Intent Pipeline**. The orchestrator calls each pipeline plugin's `match(utterances, lang, message)` in order and takes the **first** that returns a `Match`. OVOS-PIPELINE-1 §4 names the session as the third argument, but `ovos-core` passes the bus `Message`. The plugin reads the session from `message.context["session"]` (see [Pipeline Plugin Authoring](pipeline-plugin-authoring.md)). This is **first-match-wins**, with no cross-plugin confidence scoring (OVOS-PIPELINE-1 §6.2). The sequence diagram above shows this as one step (`stop → converse → OCP → padatious → adapt → fallback`).

The pipeline is **configurable**. The default `intents.pipeline` list has this order:

--8<-- "snippets/default-pipeline.md"

!!! warning "Alpha channel only"
    This is the default list of the prerelease `ovos-config`. The default list of the stable `ovos-config` 2.1.1 has no `ovos-padatious-pipeline-plugin-medium` entry. The other entries and their order are the same.

One matcher can appear several times with decreasing confidence tiers (high, medium, low). See [Pipelines Overview](pipelines-overview.md) for how to customize the list. The main matcher families, in the order of their first appearance, are:

1.  **[Stop](stop-pipeline.md)**: "stop" is checked first, so that you can always interrupt the assistant.


2.  **[Converse](converse-pipeline.md)**: Active skills are given a chance to intercept the utterance (e.g., for multi-turn questions).


3.  **[Common Play](ocp-pipeline.md) ([OCP](ocp-pipeline.md))**: If the utterance sounds like a media request (e.g., "Play some jazz"), it's routed to OCP.


4.  **[Padatious](padatious-pipeline.md)**: Example-based matching for natural-language phrasings.


5.  **[Adapt](adapt-pipeline.md)**: Keyword/rule matching for direct commands.


6.  **[Fallback](fallback-pipeline.md)**: Fallback skills (like LLM-based solvers) attempt to handle an utterance that the earlier matchers did not claim. The lowest fallback tier is the last entry of the default list.

([Model2Vec](m2v-pipeline.md) is in the default list at its high tier. [Common Query](cq-pipeline.md), for general-knowledge questions, is an extra plugin that you add to the list.)

Each `match` call runs on a worker thread, and the orchestrator waits for it for a limited time (PIPELINE-1 §4.4). If a matcher **raises**, the orchestrator logs the error and continues to the next matcher as a no-match. If a matcher does not return within its bound, the orchestrator also counts the call as a no-match and the next stage runs. The orchestrator cannot stop a call that is running: the call keeps its worker until it returns.

The bound is `intents.<pipe_id>.match_timeout`, and `intents.match_timeout` (default 10 s, the value that PIPELINE-1 §4.4 recommends) applies to each plugin that has no own setting. The `pipe_id` is the plugin id without its `-high`, `-medium` or `-low` suffix, so all tiers of one plugin share one setting. Each plugin has its own pool of worker threads, so a plugin that hangs fills only its own pool. When all workers of a plugin are held by calls past their bound, that plugin declines new calls at once. When a call from an earlier utterance is still running for the same session and the same pipeline entry, the orchestrator skips that entry for this utterance and does not cancel the earlier call. See [Core](core.md) for the configuration table.

!!! warning "Operational limits"
    | Limit | Detail |
    |---|---|
    | Default pipeline order | See [Pipelines Overview](pipelines-overview.md) for the full default and how to customize it |
    | Per-match timeout | `intents.<pipe_id>.match_timeout`, else `intents.match_timeout` (default 10 s). A call past the bound counts as a no-match |
    | Match workers | `intents.<pipe_id>.match_workers`, else `intents.match_workers` (default 4) per plugin. When all are held, the plugin declines new calls |
    | Handler timeout | 5 minutes by default (`intents.handler_timeout`). Bounds the *skill handler* invoked after a match, not the match calls themselves |
    | `websocket.shared_connection: true` (default) | The skills that `ovos-core` loads share its bus connection. The bus client runs message handlers on a pool of worker threads. A slow matcher delays the utterance that it matches, and the client still delivers other messages. Set `false` to give each skill its own connection |
    | Bus replies inside `match()` | A matcher can do a bus round-trip inside `match()`. The stop pipeline waits up to 0.5 s for `ovos.stop.pong` replies. The replies arrive on other worker threads. Keep the match timeout of a plugin longer than the waits inside it |

Two paths end the round before a skill runs:

-   **Cancellation**: an utterance transformer can set `canceled` in the message context. `ovos-core` then skips the pipeline, plays the cancel sound, and emits `ovos.utterance.cancelled` and `ovos.utterance.handled`. The [`ovos-utterance-plugin-cancel`](https://github.com/OpenVoiceOS/ovos-utterance-plugin-cancel) plugin (plugin id `ovos-utterance-cancel-plugin`) does this for an utterance that ends with a phrase such as "forget it".
-   **No match**: if no pipeline plugin returns a `Match` that the orchestrator accepts, `ovos-core` plays the error sound. It then emits `ovos.intent.unmatched` (legacy: `complete_intent_failure`) and `ovos.utterance.handled`.

---

## 5. [Skill](skill-design-guidelines.md) Execution
**Service:** A specific Skill (running in `ovos-core`)
**Bus Event:** `ovos.intent.matched`, `{skill_id}.activate`, and the specific intent dispatch message.

Once a match is found, the orchestrator post-processes it through the **[intent-transformer chain](intent-transformers.md)** (OVOS-TRANSFORM-1 §3.4), emits `ovos.intent.matched` (§9.2), then dispatches to the winning skill on `<skill_id>:<intent_name>`. The orchestrator wraps that invocation in the **handler-lifecycle trio** `ovos.intent.handler.start` → `…complete` / `…error` (§8). `start` goes out immediately before the dispatch. The trio does not close when a function returns a value: the dispatch is a bus emit, so the orchestrator closes the trio when the framework's done-signal (`mycroft.skill.handler.complete` / `.error`) comes back, or after a timeout if no signal arrives — five minutes by default, `intents.handler_timeout`. A handler that never signals done therefore ends as a timeout `error`, five minutes later. See [Intent Service](intent-service.md) for the exact mechanism, and
[dig_for_message](dig-for-message.md) for how the skill's own code gets hold of
the dispatch message it is answering.

When the done-signal arrives, the orchestrator syncs the round's working session with whatever the handler mutated — `intent_context` entry by entry (a `null` value removes an entry), `response_mode`, and any `active_handlers` removals; fields the handler does not own are never pulled in. That synced session, not the dispatch-time one, is what `…complete` / `…error` and the closing `ovos.utterance.handled` carry, and it is authoritative for that round's context decay (OVOS-SESSION-2 §2.6). This sync happens whether or not the handler emitted anything itself. A `converse()` handler has no such sync. For a named session, a direct change to the session object inside `converse()` does not reach the end-marker. `set_context()` and `remove_context()` do reach it, because `ovos-core` also receives them as `add_context` and `remove_context` messages. These messages do not carry the `turns_remaining` value.

A handful of intent names are **reserved**. For `converse`, `response` and `stop`, the skill is already active, and the `Match` continues or ends its participation. For a common-query match, the pipeline selects one answer during `match`. `ovos-core` does not push the skill onto `session.active_handlers` and does not emit `<skill_id>.activate` in these cases (OVOS-PIPELINE-1 §7.3):

-   The `intent_name` of the dispatch is `converse`, `response`, `stop` or `common_query`.
-   The match comes from the converse or common-query pipeline plugin. This case is a compatibility rule of `ovos-core` and is not in §7.3: the match types of these plugins do not carry a reserved name.

A targeted stop is the dispatch `<skill_id>:stop`, so the name rule applies to it. Fallback matches and global-stop matches do push the activation.

-   The skill's **intent handler** is triggered.


-   The skill performs its logic (e.g., querying an API, controlling a device).


-   If the skill needs to respond, it calls `self.speak()` or `self.speak_dialog()`.

---

## 6. [Text-to-Speech](tts-plugins.md) ([TTS](tts-plugins.md))
**Service:** [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio)
**Bus Event:** `ovos.utterance.speak` (legacy: `speak`)

The skill emits an `ovos.utterance.speak` message containing the response text. This is the natural-language response exit point of the lifecycle (OVOS-PIPELINE-1 §9.6).

-   By default, `ovos-audio` speaks only the messages of the `default` session. It ignores the speech of another session, for example the session of a [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellite. The HiveMind side delivers that speech to the satellite.


-   The `ovos-audio` service receives the message and runs the text through the **[dialog-transformer chain](dialog-transformers.md)** (OVOS-TRANSFORM-1 §3.5) before synthesis.


-   It sends the (transformed) text to the **TTS Plugin** (e.g., Piper, Mimic, Coqui) to generate a WAV file, then runs the audio through the **[tts-transformer chain](tts-transformers.md)** (OVOS-TRANSFORM-1 §3.6). This dialog → TTS → tts-transformer → playback path is specified by [OVOS-AUDIO-1](https://github.com/OpenVoiceOS/architecture/blob/dev/audio-out.md).


-   For a device with an animated mouth (for example the Mark 1), `ovos-audio` sends **visemes** during playback. If the TTS plugin supplies none, a [G2P plugin](g2p-plugins.md) can compute them. Set `g2p.module` to enable this. It is empty by default.

---

## 7. Audio Playback and GUI Updates
**Service:** `ovos-audio` and [`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui)
**Output:** Sound from speakers and visuals on screen.

-   **Playback**: `ovos-audio` plays the generated WAV file through the configured audio output (e.g., ALSA, PulseAudio).


-   **GUI**: If the skill provided a UI (via `self.gui.show_page()`), the `ovos-gui` service keeps the GUI state. A client application, such as the [Qt5 client](qt5-gui.md), draws the page on the screen. `ovos-gui` has no display server by design. The spoken response does not depend on a screen. See [Screens on OVOS](gui-status.md).

---

## 8. [Session](session.md) Wrap-up
**Service:** `ovos-core` (Session Manager)

The lifecycle closes with exactly one `ovos.utterance.handled` event (OVOS-PIPELINE-1 §9.5). This is the universal end-marker that fires whether an intent matched, a fallback answered, or nothing claimed the utterance. Any `intent_context` entry may carry an optional per-entry `turns_remaining` field, a declared turn-budget stored alongside the time-based expiry (see [Session](session.md#intent-context)); entries written through `set_context` carry an `expires_at` stamp and decay normally (see [Conversational Context](context.md)).

The end-marker carries the round's **working session**, not the snapshot the dispatch message arrived with. For the default session, `ovos-core` and an in-process skill use the same stored session object. For a named session, the skill works on its own copy, and `ovos-core` takes the writes of the handler from the done-signal (see [Skill Execution](#5-skill-execution)). In both cases, the `intent_context` writes of an intent handler that signals done are on the end-marker. The context decay of a named session is also on the end-marker.

If the skill asks a follow-up question (`speak()` or `speak_dialog()` with `expect_response=True`, or `get_response()`), the listener starts to record **with no wake word**. After `ovos-audio` plays a reply that has `expect_response=True`, it emits `ovos.mic.listen` (legacy: `mycroft.mic.listen`). The cycle continues at **Step 2** (recording, then STT), with the same **Session** context.

---

## Further reading

- [Pipelines Overview](pipelines-overview.md): the full default pipeline order and how to customize it.
- [Formal Specifications](architecture-specs.md): the OVOS-PIPELINE-1, OVOS-TRANSFORM-1, and companion specs cited above.
- [Bus Events](bus-events.md): the messages that the services send to each other.
- [Voice-first](https://blog.openvoiceos.org/posts/2026-01-25-voice-first) — why the assistant's design centers this same utterance journey.

---
**Read next:** [MessageBus Service](bus-service.md) · [Security & Trust Model](security-model.md)
**Related:** [Speech Service](speech-service.md) · [Intent Service](intent-service.md) · [Audio Service](audio-service.md) · [Pipelines Overview](pipelines-overview.md)
