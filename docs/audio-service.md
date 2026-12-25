# Audio Service
<!-- agent-hint
covers: ovos-audio speech and sound playback, audio cues, the legacy media audioservice and their configuration
source: OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-audio:ovos_audio/playback.py, OpenVoiceOS/ovos-audio:ovos_audio/audio.py, OpenVoiceOS/ovos-audio:ovos_audio/utils.py, OpenVoiceOS/ovos-audio:pyproject.toml, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/fallback_service.py, OpenVoiceOS/ovos-utils:ovos_utils/skill_installer.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: tts-plugins.md
-->

!!! info "Maturity: Stable ⬤⬤⬤⬤◯"
    Established and production-ready, actively maintained. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    `ovos-audio` is the part of OVOS that actually makes sound come out of the speakers. When a skill wants to say something, this service turns that text into speech (using a [TTS](tts-plugins.md) plugin) and plays it, while making sure only one thing talks at a time and turning down background music so you can hear the reply. Think of it as the assistant's mouth and its audio mixer rolled into one. See [TTS Plugins](tts-plugins.md) or the [Glossary](glossary.md) for related terms.

??? info "📐 Formal specification"
    The audio **output** service (dialog-transformer chain, TTS synthesis, tts-transformer chain, playback queue, plus remote-client rendering) is specified by **[OVOS-AUDIO-1: Audio Output Service](https://github.com/OpenVoiceOS/architecture/blob/dev/audio-out.md)**. The dialog and tts transformer chains it hosts are specified by **[OVOS-TRANSFORM-1: Transformer Plugins](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md)** (§3.5 dialog, §3.6 tts). See also the [spec index](architecture-specs.md). Spec topic names are canonical below, with the legacy name noted once. The *media* audioservice, subsystem 2 below, is a separate, deprecated concern and is not covered by OVOS-AUDIO-1.

`ovos-audio` is the component responsible for [TTS](tts-plugins.md) synthesis and audio playback. It ensures that only one thing is speaking at a time and manages audio focus between different media sources.

**In plain terms:** when a skill says "tell the user X", that `speak` message lands here.
`ovos-audio` turns the text into sound with a TTS plugin and plays it. It ducks any background
music while it talks.

!!! info "Two independent subsystems: don't conflate them"
    `ovos-audio` hosts **two separate things** that are easy to mix up:

    1. **The TTS / sound playback queue** (described here): a single playback queue
       (`TTS.queue`, drained by one `PlaybackThread`) that plays **spoken responses *and* queued
       sound files**. Status beeps (see [Audio feedback cues](#audio-feedback-cues-earcons))
       play at once and skip the queue. This is the core job of `ovos-audio`. It is
       **always on** and has **nothing to do** with the media audioservice or `ovos-media`.
    2. **The legacy media audioservice**: an *optional* subsystem (`AudioService`, gated by
       `enable_old_audioservice`, on by default) that plays music, news, and streams through
       [audioservice backends](media-plugins.md#ovos-ocp-audio-plugin) such as
       [OCP](ocp-audio-plugin.md). This is the **deprecated** part, being superseded by the
       standalone [`ovos-media`](ovos-media.md) daemon. A second top-level key,
       `disable_ocp` (default `false`), gates whether the OCP
       audioservice backend loads within this subsystem. Both keys are set at the **top
       level** of `mycroft.conf`, not under the `Audio` section. For the compatibility
       bridges and known coupling issues this legacy subsystem carries into `ovos-media`,
       see [ovos-media Legacy Compatibility](ovos-media-compat.md).

    Switching media playback to `ovos-media` (`enable_old_audioservice: false`) turns off
    subsystem 2 only. TTS and sound playback (subsystem 1) keep working exactly as before.
    `enable_old_audioservice` works in both directions: flip it back to `true` to return to
    the legacy audioservice, on the same install, no reinstall needed.

    Restart `ovos-audio` after you change `enable_old_audioservice` or `disable_ocp`. The
    service reads these two keys only at start. It reloads a change of the `tts` engine while
    it runs.

!!! warning "Alpha channel only"
    The reload on every change of `tts.module` needs a prerelease of `ovos-audio`. The stable
    `ovos-audio` 1.2.0 compares only the settings block of the plugin, so a change between two
    plugins without a settings block needs a restart.

!!! warning "Legacy audioservice and ovos-media are alternatives"
    The legacy media audioservice and standalone `ovos-media` are
    **mutually exclusive alternatives**: which one plays media is a deployer's choice.
    Do not run both at once. The legacy media audioservice subsystem (subsystem 2 above,
    including the [OCP audioservice backend](ocp-audio-plugin.md)) is the deprecated
    option. To use [`ovos-media`](ovos-media.md), do **two** steps: set `enable_old_audioservice: false` **and** install and
    run the separate `ovos-media` daemon. The flag only turns the legacy half off. It does
    not start `ovos-media` for you. The TTS / sound playback queue (subsystem 1) is
    unaffected either way.

!!! warning "Alpha channel only"
    `ovos-media` has prereleases only. Install it with `pip install -U --pre ovos-media`.

---

??? abstract "Technical Reference"

    - `PlaybackService.init_messagebus()` in [`ovos_audio/service.py`](https://github.com/OpenVoiceOS/ovos-audio/blob/dev/ovos_audio/service.py) registers the `ovos.utterance.speak` (legacy `speak`) handler and the rest of the bus events. It is called from `__init__`. `PlaybackService.run()` marks the service alive/ready and reports legacy-audio-backend status.


    - `PlaybackThread.run()` in [`ovos_audio/playback.py`](https://github.com/OpenVoiceOS/ovos-audio/blob/dev/ovos_audio/playback.py) holds the logic for playing back the synthesized audio chunks.


    - `AudioService.play()` in [`ovos_audio/audio.py`](https://github.com/OpenVoiceOS/ovos-audio/blob/dev/ovos_audio/audio.py) routes media playback to the correct backend by URI scheme (MPV, VLC, etc.).
    
    ---
    

## Overview

The audio service receives `ovos.utterance.speak` messages (legacy: `speak`) from the
[messagebus](bus-service.md). This is the natural-language response exit point of the utterance
lifecycle (OVOS-PIPELINE-1 §9.6). The service runs the text through the **dialog-transformer
chain**, sends it to a [TTS](tts-plugins.md) engine, and puts the audio in its playback queue.
The playback thread runs each queue entry through the
**[tts-transformer chain](tts-transformers.md)** immediately before it plays the entry.
OVOS-AUDIO-1 §3 defines the same stages, but it puts the tts transformers before the queue.

The [dialog transformers](dialog-transformers.md) run only when the message carries a skill ID
(`data.meta.skill` or `context.skill_id`). The skill ID must not be in
`dialog_transformers.blacklisted_skills`. The default blacklist holds
`skill-ovos-icanhazdadjokes.openvoiceos`.

The same queue also plays queued sound files (`ovos.audio.queue`, legacy:
`mycroft.audio.queue`), in order with speech. `ovos.audio.play_sound` (legacy:
`mycroft.audio.play_sound`) is different: it bypasses the queue and plays the file
immediately, possibly over active TTS. A remote client can instead ask for the
synthesized audio **back over the bus** (base64 in the reply, nothing played locally) via
`ovos.utterance.speak.b64` / `ovos.audio.speech`. This path only synthesizes the text. It does
not run the dialog transformers or the tts transformers. See the
[JSON round trip](bus-recipes.md#from-a-non-python-client-the-json-round-trip). Separately, and only when
`enable_old_audioservice` is on, it also hosts the legacy media audioservice for music, news, and
streams. See the **Two independent subsystems** note at the top.

!!! note "Only the default session plays on this device"
    The `ovos-audio` service acts on `speak`, `ovos.audio.queue`, `ovos.audio.play_sound` and
    the legacy `mycroft.audio.service.*` messages only for the default
    [session](session.md). The message must have `context.session.session_id` set to
    `"default"`, or have no session. The service ignores a message from another session and
    writes only a debug log line.

    A client with its own session ID can get the audio as data with
    `ovos.utterance.speak.b64`. The
    [HiveMind voice relay](https://github.com/JarbasHiveMind/HiveMind-voice-relay) does this.
    The [HiveMind voice satellite](https://github.com/JarbasHiveMind/HiveMind-voice-sat) builds
    its own `PlaybackService` with `validate_source=False`, so it plays the speech itself. See
    the [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/).

### Control and status messages

| Message | Effect |
|---|---|
| `ovos.stop`, `ovos.audio.stop` (legacy `mycroft.audio.speech.stop`) | Stops the current speech and drops the queued and waiting speech and sounds. It does not stop a `play_sound` cue |
| `ovos.audio.is_speaking` (legacy query `mycroft.audio.speak.status`) | The service replies with `data.speaking` |
| `ovos.audio.output.started`, `ovos.audio.output.ended` | The service sends these when playback of the queue starts and ends |
| `data.expect_response: true` on `speak` | The service sends `ovos.mic.listen` after the speech, which opens the microphone |

!!! warning "Alpha channel only"
    The `ovos.stop`, `ovos.audio.*`, `ovos.mic.listen`, `ovos.utterance.speak` and
    `ovos.utterance.speak.b64` names on this page need a prerelease of `ovos-audio`. The stable
    `ovos-audio` 1.2.0 has only the legacy names. It takes `speak`, `mycroft.audio.queue`,
    `mycroft.audio.play_sound` and `speak:b64_audio`, and it answers the last one on
    `speak:b64_audio.response`. It stops on `mycroft.stop` and `mycroft.audio.speech.stop`,
    and only while audio plays, so speech that still waits for synthesis plays after the stop. It
    answers `mycroft.audio.speak.status` on `mycroft.audio.is_speaking`. It sends
    `recognizer_loop:audio_output_start`, `recognizer_loop:audio_output_end` and
    `mycroft.mic.listen`.

### Key Responsibilities

- **[TTS](tts-plugins.md) Synthesis**: Converts text to speech using various plugins.


- **Speech & Sound Playback**: A single queue (`TTS.queue`, one `PlaybackThread`) plays spoken responses and queued sounds in order. Instant sounds (`play_sound`) bypass it.


- **Audio Focus**: Prioritizes speech over music or other background sounds (ducking).


- **Mouth shapes (visemes)**: Sends `enclosure.mouth.viseme_list` for a faceplate such as the [Mark 1](mark1.md). It does this only when the TTS plugin returns phonemes, when you set `g2p.module` (empty by default), or when a queued sound message carries a `data.viseme` list.


- **Legacy media playback** *(optional, `enable_old_audioservice`)*: routes music/stream URIs to an audioservice backend. This is the deprecated path.

!!! warning "Alpha channel only"
    [ovos-media](ovos-media.md) is the planned replacement for the legacy audio service. It is a
    proof of concept and has only prereleases.

## Architecture

### Subsystem 1: TTS / sound playback (always on, OVOS-AUDIO-1 §3)

```mermaid
flowchart TD
    Bus[MessageBus] -->|"ovos.utterance.speak<br/>(legacy: speak)"| DXForm["dialog-transformers<br/>§3.5"]
    DXForm --> TTS[TTS Plugin]
    TTS --> Queue[TTS.queue]
    Bus -->|"ovos.audio.queue"| Queue
    Queue --> Thread[PlaybackThread]
    Thread --> TXForm["tts-transformers<br/>§3.6"]
    TXForm -->|ALSA/Pulse| Speakers[Speakers]
    Bus -->|"ovos.audio.play_sound<br/>(instant, may play over TTS)"| Speakers
```

*Diagram:* The flow starts at the message bus and ends at the speakers. Queued sounds (`ovos.audio.queue`) skip the dialog transformers and join `TTS.queue` in order with speech. The tts transformers process every queue entry, sounds included. `ovos.audio.play_sound` skips the queue and both chains, and can play over active TTS.

### Subsystem 2: legacy media audioservice (only if `enable_old_audioservice`)

```mermaid
flowchart LR
    Bus2[MessageBus] -->|mycroft.audio.service.play| AS[AudioService]
    AS --> Backend["audioservice backend: OCP / mpv / vlc"]
```

*Diagram:* The flow starts at the message bus and ends at the audioservice backend, and it routes the mycroft.audio.service.play event through the AudioService to one of OCP, mpv, or vlc.

## Audio feedback cues (earcons)

Short status sounds are the assistant's non-verbal feedback channel, and for an eyes-free or
screen-reader user they are the *only* status channel, standing in for whatever a sighted
user would read off a display. They are configured under the top-level `sounds` section of
`mycroft.conf` and delivered as instant sounds over `ovos.audio.play_sound` (legacy alias
`mycroft.audio.play_sound`):

| Key | When it plays |
|---|---|
| `sounds.start_listening` | The microphone opened for a command: the wake word was heard, or a message told the listener to listen (`ovos.mic.listen`), for example when a skill asks for a reply. Gated by the separate `confirm_listening` boolean — turning that off silences only this cue. A wake word that has its own `sound` key plays that file instead, and `confirm_listening` does not gate that file |
| `sounds.end_listening` | `recognizer_loop:record_stop` or `mycroft.stop` stops a free recording session. It does not play at the end of a normal voice command. No OpenVoiceOS package ships the default file `snd/end_listening.wav`, so this cue is silent until you set your own file |
| `sounds.acknowledge` | A skill called `self.acknowledge()` to confirm a request that produces no spoken reply |
| `sounds.error` | Nothing could handle the utterance (complete intent failure), or a fallback skill handler raised an error |
| `sounds.cancel` | The utterance was aborted by a cancel word before matching. Unlike the four keys above, this one has **no entry in the shipped `mycroft.conf`** (so it is absent from the [generated key table](config-all-keys.md)). The code default is `snd/cancel.mp3`. No OpenVoiceOS package ships that file, so this cue is silent until you set your own file |

!!! warning "Alpha channel only"
    Two causes in this table need prereleases. In the stable `ovos-dinkum-listener` 0.5.0, only
    `recognizer_loop:record_stop` plays `sounds.end_listening`; `mycroft.stop` does not. In the
    stable `ovos-core` 2.1.1, `sounds.error` plays only when nothing matched the utterance; a
    fallback skill handler that raises an error plays no sound.

Point any key at your own audio file to swap a cue for something more distinguishable.

An error beep after a command means that nothing matched the utterance, or that a fallback skill
failed. Read `skills.log` to tell the two apart. The same default file, `snd/error.mp3`, has two
more uses. [ovos-media](ovos-media.md) plays it when a stream fails. The skill installer plays it
when an install fails. The installer does not read the `sounds` section. It reads
`skills.installer.sounds.pip_error` and `skills.installer.sounds.pip_success`.

See [Accessibility](accessibility.md) for the eyes-free interaction picture,
[Audio Troubleshooting](troubleshooting-audio.md) when you hear nothing,
and [Bus Events Reference](bus-events.md) for the `play_sound` topics.

## Configuration

`ovos-audio` reads these sections of `mycroft.conf`:

- `tts`: the engine, the fallback engine and ducking.
- `Audio`: the legacy audioservice backends.
- `dialog_transformers` and `tts_transformers`: a plugin loads only when its name is in the
  section. See [Dialog Transformers](dialog-transformers.md) and
  [TTS Transformers](tts-transformers.md).
- `g2p`: mouth shapes.

Two **top-level** toggles, `enable_old_audioservice` and `disable_ocp`, control the deprecated
media path. See the **Two independent subsystems** note above. The
[Configuration Reference](config-reference.md) describes the main settings of the other services.

| Key in `tts` | Default | Effect |
|---|---|---|
| `pulse_duck` | `false` | When `true`, OVOS sends no duck or cork message, so that PulseAudio role ducking does the work |
| `ocp_cork` | `false` | Sends `ovos.common_play.cork` and `uncork` around speech. It has priority over `ocp_duck` |
| `ocp_duck` | `false` | Sends `ovos.common_play.duck` and `unduck` around speech |
| `fallback_module` | `""` | TTS plugin to use when the main plugin fails |
| `preload_fallback` | `true` | Loads the fallback plugin at start |

The legacy audioservice and `ovos-media` also lower their own volume on
`ovos.audio.output.started`.

Install [ovos-audio](https://github.com/OpenVoiceOS/ovos-audio) with its `extras` extra, then
start the service. The extra holds the server TTS plugin and the mpv backend that the example
uses. The mpv backend also needs the `mpv` program on the system.

```bash
pip install -U --pre "ovos-audio[extras]"
ovos-audio
```

```json
{
  "enable_old_audioservice": true,
  "disable_ocp": false,
  "tts": {
    "module": "ovos-tts-plugin-server",
    "ovos-tts-plugin-server": {
      "host": "https://tts.openvoiceos.pt"
    }
  },
  "Audio": {
    "default-backend": "mpv",
    "backends": {
      "mpv": {
        "type": "ovos_mpv",
        "active": true
      }
    }
  }
}

```

---

---
**Read next:** [Media Service (ovos-media)](ovos-media.md) · [Screens on OVOS](gui-status.md)
**Related:** [Bus Events Reference](bus-events.md#tts-audio-playback) · [TTS Plugins](tts-plugins.md) · [Speech Service](speech-service.md) · [Bus Service](bus-service.md) · [ovos-media Legacy Compatibility](ovos-media-compat.md)
