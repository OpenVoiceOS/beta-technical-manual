# Speech Service

<!-- agent-hint
covers: listener services, listening modes and states, sleep, listener bus messages, base64 STT, listener configuration, sample upload
source: OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/hotwords.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/plugins.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/opendata.py, OpenVoiceOS/ovos-simple-listener:ovos_simple_listener/__main__.py, OpenVoiceOS/mycroft-classic-listener:mycroft_classic_listener/service.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/stt.py, OpenVoiceOS/ovos-opendata-server:app/routers/data_intake.py, OpenVoiceOS/architecture:audio-in.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: wake-word-plugins.md
-->

!!! info "Maturity: Stable ⬤⬤⬤⬤◯"
    Established and production-ready, actively maintained. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    The speech service is the "ears" of OpenVoiceOS. It listens through the microphone, waits for a wake word (like "Hey Mycroft"), and then turns whatever you say next into text so the rest of the system can act on it. Think of it as the part that hears you and writes down your request. From here that text is handed off to the [Intent Service](intent-service.md), which works out what to do. New to the terms? See the [Glossary](glossary.md).

??? info "📐 Formal specification"
    The capture → audio-transformer chain → STT → utterance flow and the listening-lifecycle signals are specified by **[OVOS-AUDIO-IN-1: Audio Input Service](https://github.com/OpenVoiceOS/architecture/blob/dev/audio-in.md)**. The audio-transformer chain that runs on the raw audio before STT is specified by **[OVOS-TRANSFORM-1: Transformer Plugins](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md)** (§3.1). See also the [spec index](architecture-specs.md). `ovos-dinkum-listener` is the reference implementation. The spec topic names below are canonical, with the legacy name noted once.

`ovos-dinkum-listener` is the service responsible for audio capture, [wake word](wake-word-plugins.md) detection, and [Speech-to-Text](stt-plugins.md) ([STT](stt-plugins.md)). It is the default, full-featured listener.

[`ovos-simple-listener`](https://github.com/OpenVoiceOS/ovos-simple-listener) is a lighter alternative without the full state machine. It emits `recognizer_loop:wakeword` (with no payload), the record started and ended events, `ovos.utterance.handle` and `recognizer_loop:speech.recognition.unknown`. It does not listen for any bus message, so the commands on this page do not work with it.

A third option is [`mycroft-classic-listener`](https://github.com/OpenVoiceOS/mycroft-classic-listener), the original mycroft-core listener ported to the OVOS plugin ecosystem. It emits the same wake word, record and utterance events. When STT fails, it emits `mycroft.speech.recognition.unknown`, not `recognizer_loop:speech.recognition.unknown`. It does **not** handle `recognizer_loop:state.get`, `recognizer_loop:state.set`, `recognizer_loop:record_stop`, `mycroft.mic.mute.toggle` or the base64 audio commands. It does **not** support `instant_listen`, multiple wake words, VAD, listening modes or fallback STT. Fallback wake words through the OVOS Plugin Manager (OPM) are supported.

!!! warning "Alpha channel only"
    This page describes the prerelease channel of the three listeners. Install a prerelease with `pip install -U --pre <name>`. The spec `ovos.*` topics need `ovos-dinkum-listener` 0.8.0a1 or later. The stable `ovos-dinkum-listener` 0.5.0, `ovos-simple-listener` 0.1.0 and `mycroft-classic-listener` 0.1.0 emit `recognizer_loop:utterance`, `recognizer_loop:record_begin` and `recognizer_loop:record_end`, not the `ovos.*` names, and the stable `ovos-bus-client` 1.5.0 has no namespace bridge. `ovos-dinkum-listener` 0.5.0 listens for `mycroft.mic.listen` and `recognizer_loop:sleep`, and it emits `mycroft.awoken`. In that release, `mycroft.stop` does not end a recording, `bus_event` has no effect, a stop hotword emits `recognizer_loop:hotword`, the wake word context has `lang` but no `stt_lang`, the base64 audio commands ignore `sample_rate` and `sample_width`, and there is no `open_data` sample upload.

---

??? abstract "Technical Reference"

    - `OVOSDinkumVoiceService`: [`ovos_dinkum_listener/service.py`](https://github.com/OpenVoiceOS/ovos-dinkum-listener/blob/dev/ovos_dinkum_listener/service.py). This is the service `Thread`. The constructor connects to the bus and loads the plugins. `run()` starts the microphone, loads the hotword engines, registers the bus handlers and drives the voice loop.


    - `DinkumVoiceLoop.run()`: [`ovos_dinkum_listener/voice_loop/voice_loop.py`](https://github.com/OpenVoiceOS/ovos-dinkum-listener/blob/dev/ovos_dinkum_listener/voice_loop/voice_loop.py). This is the per-chunk state machine that drives [VAD](vad-plugins.md), [Wake word](wake-word-plugins.md) and [STT](stt-plugins.md) via per-state handlers.


    - `OVOSDinkumVoiceService._stt_text()`: [`ovos_dinkum_listener/service.py`](https://github.com/OpenVoiceOS/ovos-dinkum-listener/blob/dev/ovos_dinkum_listener/service.py). It emits the utterance message after [STT](stt-plugins.md) returns text. The listener emits the spec topic `ovos.utterance.handle` (`SpecMessage.UTTERANCE`) directly, and the `NamespaceTranslator` of [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client) (see [Bus namespace migration](bus-namespace-migration.md#namespace-migration)) also emits the legacy `recognizer_loop:utterance` alias for old consumers.
    
    ---
    

## Overview

The speech service is the "ears" of OpenVoiceOS. It continuously listens to the environment, waiting for a specific [Wake word](wake-word-plugins.md). When the word is detected, it records the user's command and sends it to an [STT](stt-plugins.md) engine for transcription.

Install the listener and run it:

```bash
pip install -U --pre "ovos-dinkum-listener[linux,extras]"
ovos-dinkum-listener
```

The `linux` extra adds the ALSA microphone plugin. The `extras` extra adds STT, VAD, wake word and microphone plugins. The service waits for a connection to the [messagebus](bus-service.md).

### Key Components

- **[Microphone Plugin](mic-plugins.md)**: Captures raw audio from the hardware.


- **[Voice Activity Detection](vad-plugins.md) ([VAD](vad-plugins.md))**: Identifies when a user starts and stops speaking.


- **[Wake word](wake-word-plugins.md) Plugin**: Monitors the audio stream for the trigger phrase.


- **[STT](stt-plugins.md) Plugin**: Transcribes the recorded command into text.

## Architecture

```mermaid
flowchart TD
    Mic[Microphone] -->|audio| VADWW[VAD / Wake word]
    VADWW -->|trigger| Rec[Recording]
    Rec -->|audio| XForm["Audio-transformer<br/>chain (TRANSFORM-1<br/>§3.1)"]
    XForm --> STT[STT Plugin]
    STT -->|"text, emits<br/>ovos.utterance.handle"| Bus[MessageBus]
```

*Diagram:* The flow starts at the microphone and ends at the message bus, and it routes audio through the audio-transformer chain before the STT plugin converts it to text.

## Listening State Machine

`DinkumVoiceLoop` is a per-chunk state machine, not a single "listen" call. It has a
global **mode** and an internal **state** that advances chunk by chunk. The startup mode
comes from two booleans: `listener.continuous_listen` (wins) or `listener.hybrid_listen`,
both default `false`, which leaves the `wakeword` mode. At runtime any mode can be set
over the bus with `recognizer_loop:state.set` and a `mode` field:

- **Modes** (`ListeningMode`): `wakeword` (default, wait for the wake word),
  `continuous` (always transcribe), `hybrid` (wake word for the first command, then
  continuous), `sleeping`.


- **States** (`ListeningState`): a command after a wake word goes `wakeword` →
  `confirmation` (only when the wake word has a listen sound) → `before_cmd` → `in_cmd` →
  `after_cmd`. In `wakeword` mode, the loop then waits for the next wake word.
  When `listener.vad_pre_wake_enabled` is `true`, it waits in
  `pre_wake_vad`, and goes to `wakeword` when VAD finds speech. `recording` is the
  dictation state, not a step of a command. `sleeping` and `wake_up` belong to sleep.
  `WAITING_CMD = "continuous"` is the state in which continuous or hybrid listening waits
  for speech without a wake word.

!!! warning "Alpha channel only"
    The default configuration of `ovos-config` 2.1.4a2 and later sets `vad_pre_wake_enabled` to `true`.

Source: `ovos_dinkum_listener/voice_loop/voice_loop.py:36` (`ListeningState`) and `:53`
(`ListeningMode`).

### How usable is each mode?

- **Wake word** is the tested, supported path — everything else in this manual assumes it.
- **Sleep** is stable: a wake word does not start a command while the device sleeps. Enter it
  by voice ("go to sleep", from the
  [Naptime skill](skill-examples-alerts-time.md#naptime-snooze-the-assistant)) or with
  `ovos.listener.sleep`. To wake the device by voice, say the wake word (for example "Hey
  Mycroft"), then say the wake-up word ("wake up") within 10 seconds.
- **Continuous** is how you run without a wake word, and it is experimental in practice:
  STT runs on every VAD-segmented stretch of speech, so any conversation, TV, or radio in
  the room becomes an utterance, gated only by your VAD tuning and intent confidence
  thresholds. Expect false activations and a constant CPU cost. Empty transcriptions are
  silently dropped in this mode instead of producing an error sound.
- **Hybrid** needs the wake word for the first command. After that command, it transcribes
  every stretch of speech without a wake word. This needs a non-streaming STT plugin. With a
  streaming STT plugin, the listener stops with an error at the next stretch of speech. The
  listener does not read `listener.listen_timeout`, so it does not go back to wake word
  detection by itself. To go back, send `recognizer_loop:state.set` with
  `{"state": "wakeword"}`. The mode stays `hybrid`.
- **Recording mode** is a niche listening *state*, not a mode: raw dictation capture to a
  file, started over the bus with an optional `recording_name`. A stop hotword (a hotword with
  `"stopword": true`) stops it. `recognizer_loop:record_stop`,
  `mycroft.stop` and `listener.recording_mode_max_silence_seconds` of silence (default `30`)
  also stop it. The file is `<save_path>/recordings/<recording_name>.wav`.
  `listener.save_path` defaults to the `listener` directory in the OVOS data directory. No bus
  message gives the path. Alpha quality; used by recording skills rather than end users.

!!! warning "Alpha channel only"
    The default configuration of `ovos-config` 3.8.0a1 and later has a stop hotword for recording
    mode, `stop_recording`. The stable `ovos-config` 2.1.1 has no stop hotword.

## Bus Events

The listener emits its activity on the OVOS [messagebus](bus-service.md). The most
useful events for downstream services:

Canonical (spec) names are shown first, with the legacy name in parentheses. The `ovos.listener.*` and `ovos.utterance.handle` names come from [OVOS-AUDIO-IN-1 §5-§6](https://github.com/OpenVoiceOS/architecture/blob/dev/audio-in.md). `ovos-dinkum-listener` emits the spec `ovos.*` topics directly for the record/awoken/utterance events (via `SpecMessage`).

For those, `ovos-bus-client`'s `NamespaceTranslator` runs on every client with both directions on by default (see [Bus namespace migration](bus-namespace-migration.md#namespace-migration)). Emitting a spec topic also emits its legacy alias. When a client receives a legacy topic, it also delivers the message to its local handlers of the spec topic, so subscribers that use `ovos-bus-client` can use either name.

The wake-word event (`recognizer_loop:wakeword`) is the exception: it has no spec counterpart in the rename map, so it travels under the legacy name only. See the [legacy ↔ spec migration table](bus-events.md#legacy-spec-migration) for the full mapping.

| Message | Payload | Meaning |
|---|---|---|
| `ovos.listener.record.started` (legacy: `recognizer_loop:record_begin`) | none | Command recording started (§6.1) |
| `ovos.listener.record.ended` (legacy: `recognizer_loop:record_end`) | none | Command recording ended (§6.2) |
| `recognizer_loop:wakeword` | `{"utterance": str, "key_phrase": str, …}` | Wake word detected. Capture is opening. Legacy name only. OVOS-AUDIO-IN-1 §6.5 names this event `ovos.listener.wakeword`, but the listener does not emit it and `ovos-bus-client` does not map it. `utterance` is the spoken key phrase (underscores/hyphens spaced out), `key_phrase` its raw form. `filename` is added when `listener.record_wake_words` is on. `stt_lang` is the value of the hotword entry (default: the global `lang`). It is in the payload, and in the message context as `lang` and `stt_lang`. It [does not change the STT language](https://github.com/OpenVoiceOS/ovos-dinkum-listener/issues/292) of the command that follows |
| `ovos.utterance.handle` (legacy: `recognizer_loop:utterance`) | `{"utterances": [str], "lang"}` | Transcribed command: the main result (§5, OVOS-PIPELINE-1 §9.1) |
| `recognizer_loop:speech.recognition.unknown` | none | STT returned nothing (silence / failure) |
| `ovos.listener.awoken` (legacy: `mycroft.awoken`) | none | Listener woke from sleep (§6.4) |
| `recognizer_loop:hotword`, `recognizer_loop:stopword`, `recognizer_loop:wakeupword` | hotword data | A hotword without `listen: true` fired. A hotword with `bus_event` emits that topic instead. A hotword with `utterance` emits `ovos.utterance.handle` with that text instead |

The listener also does not emit `ovos.stt.failed` (§5). It emits `recognizer_loop:speech.recognition.unknown`. It does not listen for `ovos.listener.wake` (§6.4), so send `recognizer_loop:wake_up`. See [ovos-dinkum-listener#288](https://github.com/OpenVoiceOS/ovos-dinkum-listener/issues/288).

!!! note "Whisper-style hallucinations are filtered before emission"
    Transcripts that exactly match a known hallucination list are dropped before
    `ovos.utterance.handle` fires, because Whisper-family STT commonly invents phrases like
    *"thanks for watching!"* on silent audio. The top-level `mycroft.conf` keys
    `filter_hallucinations` (default `true`) and `hallucination_list` control the filter. The
    listener does not read them from the `listener` section. It removes spaces and quote
    characters from the ends of each transcript and compares it in lower case, so write the list
    entries in lower case. Your list replaces the built-in list. When every transcript
    is filtered out, the listener treats it as an empty transcription: it emits
    `recognizer_loop:speech.recognition.unknown`, except in continuous listening mode,
    where empty results are silently ignored. The `recognizer_loop:b64_audio` command does not
    use this filter.

It also reacts to inbound commands:

- `ovos.mic.listen` (legacy: `mycroft.mic.listen`) starts a command capture without a wake word. The listener ignores the message when its context has a `destination` that is not in `Audio.native_sources` (default `["debug_cli", "audio", "mycroft-gui"]`).
- `mycroft.mic.mute`, `mycroft.mic.unmute` and `mycroft.mic.mute.toggle` mute and unmute the microphone.
- `mycroft.mic.get_status` gets the reply `mycroft.mic.get_status.response` with `{"muted": bool}`.
- `ovos.listener.sleep` (legacy: `recognizer_loop:sleep`) suspends capture.
- `recognizer_loop:wake_up` resumes capture.
- `recognizer_loop:record_stop` and `mycroft.stop` end a recording in recording mode. They do not end a normal command capture.
- `recognizer_loop:state.get` reads the current mode/state.
- `recognizer_loop:state.set` changes the listening mode/state at runtime by sending `state` and/or `mode` in `message.data`. The handler replies with `recognizer_loop:state`, just like `state.get`.

`state` accepts these values:

- `wakeword` or `continuous` returns to the idle state of the current mode.
- `sleeping` puts the device to sleep.
- `recording` starts recording mode, with an optional `recording_name`.

`mode` accepts `wakeword`, `continuous`, `hybrid` and `sleeping`. To put the device to sleep, set `state`, not `mode`. With `mode` set to `sleeping`, no wake word starts a command until another `state.set` message changes the mode. To leave continuous or hybrid mode, send `{"mode": "wakeword"}` and then `{"state": "wakeword"}` as two messages. One message applies `state` before `mode`, so in continuous mode the `continuous` state stays.

The [handler table of ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener/blob/dev/docs/service.md#bus-events-handled) lists the messages that the listener handles.

### Base64 audio STT over the bus

Remote clients that have a microphone but no local STT engine (for example
[HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellites) can push
audio to the listener for transcription via two inbound commands. Both take
`{"audio": <base64 str>}` in `message.data`, with optional `lang`, `sample_rate`, and
`sample_width` (defaulting to the STT/loop values). The audio is mono PCM frames with no WAV
header. Each item of `transcriptions` is a `[text, confidence]` pair. The `b64_transcribe`
reply has the topic `recognizer_loop:b64_transcribe.response`.

These commands need a non-streaming STT plugin. The base class of streaming STT plugins
ignores the audio in the message.

| Command | Behaviour |
| --- | --- |
| `recognizer_loop:b64_transcribe` | Transcribes the audio and returns the result on the message response as `{"transcriptions": [...], "lang"}`, a pure STT call that emits no utterance event |
| `recognizer_loop:b64_audio` | Transcribes and, if the result clears `min_stt_confidence`, emits the normal `ovos.utterance.handle` (`recognizer_loop:utterance`) event as if the audio had come from the mic. Otherwise it emits `recognizer_loop:speech.recognition.unknown` |

!!! note "Sleep is device-scoped, not session-scoped"

    `ovos.listener.sleep` rides a session like every other message, but sleep mode is a
    **physical device state** (AUDIO-IN-1 §6.3). Entering or leaving sleep therefore
    affects the whole device, not only the session that carried the request. Sleep entry
    is unacknowledged by design. The specification has one sleep-related emission,
    `ovos.listener.awoken`, on the sleep→awake transition. `ovos-dinkum-listener` also emits
    `recognizer_loop:wakeupword` when it hears the wake-up word, and it emits
    `ovos.listener.awoken` for each `recognizer_loop:wake_up` message, also when it is awake.

    A sleeping listener feeds audio to the [wake word](wake-word-plugins.md) engines that
    open a command (`listen: true`, or the `listener.wake_word` entry). After one of them
    fires, the listener feeds audio for 10 seconds to the wake-up words, which are the
    hotwords with `"wakeup": true`. A wake-up word alone does not wake the device.
    `listener.stand_up_word` (default `"wake_up"`) only activates the hotword entry of that
    name when the entry has no `active` key. The entry also needs `"wakeup": true`.

    While the device sleeps, a wake word still emits `recognizer_loop:wakeword` and
    `ovos.listener.record.started`. `ovos.listener.record.ended` follows only when the listener
    hears the wake-up word. A wake word or speech sends no audio to STT or the intent
    pipeline while the device sleeps. A wake-up word only exits sleep mode, it is never
    transcribed or matched as an intent. The `ovos.mic.listen` message and the base64 audio
    commands do not check for sleep. An `ovos.mic.listen` capture takes the listener out of
    the sleep state, and the listener does not emit `ovos.listener.awoken`.

!!! note "Gotcha — utterance namespace"

    The listener publishes the transcribed command on the spec topic
    `ovos.utterance.handle`. `ovos-bus-client`'s namespace translator (on by default)
    also emits the legacy `recognizer_loop:utterance` alias, so subscribers can use
    either topic name. See [Bus namespace migration](bus-namespace-migration.md#namespace-migration)
    for how to turn that aliasing off once every consumer speaks the spec namespace.

## Configuration

The speech service is configured in the `listener`, `hotwords`, and `stt` sections of `mycroft.conf`, and by some top-level keys. The [audio-transformer](audio-transformers.md) chain reads its plugins from the `audio_transformers` section. The default configuration does not contain this section.

!!! warning "Alpha channel only"
    The listener reads only the top-level `audio_transformers` section in `ovos-dinkum-listener` 0.10.1a1 or later. The stable `ovos-dinkum-listener` 0.5.0 loads only the plugins that have a block in `listener.audio_transformers`. Those plugins read their settings from the top-level section. With the stable release, put the plugin block in both sections.

```json
{
  "listener": {
    "microphone": {
      "module": "ovos-microphone-plugin-alsa"
    },
    "VAD": {
      "module": "ovos-vad-plugin-silero"
    }
  },
  "stt": {
    "module": "ovos-stt-plugin-server"
  }
}

```

The main keys, with the values of the default configuration. `listener.min_stt_confidence` is not in the default configuration; `0.6` is the default of the listener:

| Key | Default | Effect |
| :--- | :--- | :--- |
| `listener.wake_word` | `"hey_mycroft"` | Main wake word. |
| `listener.vad_pre_wake_enabled` | `false` | With `true`, the wake word engines get audio only after VAD finds speech. The stable `ovos-config` 2.1.1 does not set the key, so the gate is off. |
| `listener.instant_listen` | `true` | Capture starts without a wait for the listen sound to end. |
| `listener.speech_begin` | `0.3` | Seconds of speech that start a command. |
| `listener.silence_end` | `0.7` | Seconds of silence that end a command. |
| `listener.recording_timeout` | `10.0` | Maximum length of a command capture in seconds. |
| `listener.recording_timeout_with_silence` | `3.0` | Seconds to wait for speech to start. |
| `listener.min_stt_confidence` | `0.6` | The listener ignores transcripts with a lower score. A microphone command keeps the best one when all are lower. |
| `listener.remove_silence` | `true` | Trims silence before a non-streaming STT plugin gets the audio. |
| `listener.mute_during_output` | `false` | Mutes the microphone while the device plays audio output. |
| `listener.fake_barge_in` | `true` | Lowers the volume to `listener.barge_in_volume` (`30`) during capture. |
| `listener.save_utterances` | `false` | Saves each command under `<save_path>/utterances`. |
| `stt.fallback_module` | `""` | STT plugin to use when the `transcribe()` method of the main plugin raises an error or returns an empty list. An empty text does not start it. |
| `confirm_listening` | `true` | Plays `sounds.start_listening` when capture starts, unless the wake word has its own `sound`. |

!!! warning "Alpha channel only"
    The default configuration of `ovos-config` 2.1.4a2 and later sets `vad_pre_wake_enabled` to `true`.

!!! tip "Saving wake-word audio locally"
    Set `listener.record_wake_words: true` and the listener writes each detected
    wake word clip to disk (under its `wake_words` save directory) and adds the
    `filename` to the wake word message. This is handy for gathering training data or
    debugging false triggers. The listener does not upload these clips unless
    `open_data.ww_urls` is set.

!!! note "Uploading samples to an open data server"
    The listener uploads audio samples only when the `open_data` section sets target
    URLs. With no URL set, it uploads nothing. The default configuration sets no URL.

    | Key | Type | Effect |
    | :--- | :--- | :--- |
    | `open_data.ww_urls` | string or list | Each detected wake word clip goes to each URL, with the wake word name, language and plugin. |
    | `open_data.stt_urls` | string or list | Each audio clip of a microphone command that has a transcript goes to each URL, with the transcript, language and plugin. |
    | `open_data.api_key` | string | Sent in the `X-API-Key` header. |
    | `open_data.user_agent` | string | The `User-Agent` header. Default `"ovos-metrics"`. |

    Give the full endpoint in each URL. For ovos-opendata-server, a `ww_urls` entry ends in
    `/wake_word` and a `stt_urls` entry ends in `/stt`. That server answers `404` to a
    `User-Agent` other than `ovos-metrics`, so do not change `user_agent` for it.

    The listener sends each sample as a multipart POST in a background thread, with a
    5 s timeout. The receiving server is
    [ovos-opendata-server](https://github.com/OpenVoiceOS/ovos-opendata-server).

---
**Read next:** [Audio Service](audio-service.md) · [Concepts Overview](concepts-overview.md)
**Related:** [Wake-word Plugins](wake-word-plugins.md) · [STT Plugins](stt-plugins.md) · [Intent Service](intent-service.md) · [VAD Plugins](vad-plugins.md) · [Wake-word Verifiers](ww-verifier.md)
