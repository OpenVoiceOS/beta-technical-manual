# Troubleshooting & Debugging

<!-- agent-hint
covers: staged diagnosis from bus, microphone, wake word, STT, intent, handler and TTS to media
source: OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/dispatcher.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/scripts.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/async_client.py, OpenVoiceOS/ovos-utils:ovos_utils/log.py, OpenVoiceOS/ovos-utils:ovos_utils/log_parser.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-busmon:ovos_busmon/service.py, OpenVoiceOS/ovoscope:ovoscope/cli.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: debugging-intent-matching.md
-->

!!! abstract "In a nutshell"
    You said something to OVOS and nothing happened. The stages below form a decision tree to find out
    why. It follows the same journey as [The Life of an Utterance](life-of-an-utterance.md): mic,
    wake word, speech-to-text, intent matching, skill, text-to-speech. At each stop it shows where
    the evidence lives (which log file, which bus message), what a healthy result looks like, and
    the exact command to check it yourself. The first stages need only copy-paste: no programming
    background is required there. Later stages read log files and run command-line tools, so they
    ask more of you stage by stage. New to the words here? See the [Glossary](glossary.md).

Every stage below can be checked two ways: **tail a log file** (works on headless boxes over SSH),
or **watch the bus live** with `ovos-busmon` (works anywhere a browser can reach the device, and
shows every stage in one place instead of several log files). Start with the logs. They
need no extra install. Then reach for `ovos-busmon` when you want everything in one filterable view.

---

## The debugging funnel

```mermaid
flowchart TD
    S1{"Stage 1: bus reachable?\nbus.log"}
    S1 -- no --> F1["start ovos-messagebus,\nthen ovos-core / ovos-dinkum-listener"]
    S1 -- yes --> S2{"Stage 2: mic/wake word fired?\novos.listener.record.started"}
    S2 -- no --> F2["check mic device/gain\nor wake-word plugin"]
    S2 -- yes --> S3{"Stage 3: STT produced text?\novos.utterance.handle"}
    S3 -- no --> F3["check STT plugin / network / API key"]
    S3 -- yes --> S4{"Stage 4: intent matched?\novos.intent.matched"}
    S4 -- no --> F4["vocabulary/training data\nin the target skill"]
    S4 -- yes --> S5{"Stage 5: handler raised?\novos.intent.handler.error"}
    S5 -- error --> F5["read the traceback\nin skills.log"]
    S5 -- clean --> S6{"Stage 6: TTS spoke?\novos.utterance.speak"}
    S6 -- no --> F6["check TTS plugin / audio sink"]
    S6 -- yes --> S7{"Stage 7: media played?\novos.common_play.search.start / .status"}
    S7 -- no --> F7["check media providers or skills / stream extractor / audio sink"]
    S7 -- yes --> Done["utterance handled correctly"]
```

*Diagram:* The flow starts at Stage 1, checking whether the bus is reachable, and ends at "utterance handled correctly," and it branches at each of the seven stages to a fix action whenever that stage's check fails. Stage 7 only applies to media/playback requests ("play some jazz"); a plain spoken answer ends at Stage 6.

Each stage below cites the exact log line and bus message shown in this diagram, plus the
command to check it directly.

!!! warning "Alpha channel only"
    These `ovos.*` message names of the listener, intent and speech stages need prereleases:
    `ovos-dinkum-listener` 0.8.0a1 or later for `ovos.listener.record.started`,
    `ovos.listener.record.ended` and `ovos.utterance.handle`, `ovos-core` 2.3.0a1 or later for
    `ovos.intent.matched`, `ovos.intent.unmatched` and `ovos.intent.handler.*`, and `ovos-workshop`
    8.3.0a1 or later for `ovos.utterance.speak`. A stable install sends the legacy names only:
    `recognizer_loop:record_begin`, `recognizer_loop:record_end`, `recognizer_loop:utterance`,
    `complete_intent_failure`, `mycroft.skill.handler.start`, `.complete` and `.error`, and `speak`.
    The stable `ovos-core` sends no separate match notification: find the match in the
    `match (<lang>)` line of `skills.log`.

!!! note "This is where it turns technical"
    From here on, the page reads log files and runs command-line tools. If that is more than
    you want to deal with, try [everyday-help.md](everyday-help.md) instead — it covers common
    problems with no terminal needed.

## Where the logs live

OVOS runs several independent services (listener, intent/skills, audio, messagebus, GUI), and each
one writes its **own** log file, named after the service. By default they land under the XDG state
directory. On a typical Linux install that is:

```text
~/.local/state/mycroft/
├── audio.log     # ovos-audio — TTS + playback
├── bus.log       # ovos-messagebus
├── gui.log       # ovos-gui
├── phal.log      # ovos-PHAL
├── skills.log    # ovos-core — intent matching + skill execution
├── voice.log     # ovos-dinkum-listener — mic, wake word, STT
└── ovos.log      # a process with no service name (see note)
```

Source repositories: [ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener),
[ovos-core](https://github.com/OpenVoiceOS/ovos-core),
[ovos-audio](https://github.com/OpenVoiceOS/ovos-audio),
[ovos-messagebus](https://github.com/OpenVoiceOS/ovos-messagebus),
[ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client),
[ovos-utils](https://github.com/OpenVoiceOS/ovos-utils) and
[ovoscope](https://github.com/OpenVoiceOS/ovoscope).

!!! note "Where `ovos.log` comes from"
    The shared logger (`ovos-utils`) names its log file after the service name. A process that
    starts file logging with no service name, for example a script that imports `ovos_core`, uses
    the default name `OVOS`, so the file is `ovos.log`. A process that never starts file logging
    writes to `stdout` only.

The `logs.path` config key changes the directory for all services, and `logging.<service>.logs.path`
changes it for one service. `ovos-logs` does not read the per-service key. Give that directory and
the log name with `-p <dir> -l <service>` to `ovos-logs list`, `slice` or `reduce`.
`ovos-logs show` accepts only a log name that
has a file in the default directory, so open a per-service file with `less <dir>/<service>.log`.
See [Turning up log detail](#turning-up-log-detail) below. Each service also logs to
`stdout`, so if it runs under systemd or Docker, `journalctl` / `docker logs` shows the same lines.
A container install from `ovos-installer` sets `logs.path` to `stdout`. It writes no log files, so
read the container logs.

`ovos-logs` (shipped by `ovos-utils`) is the quickest way to read them without hunting for the path:

```bash
ovos-logs show -l skills      # page through skills.log with `less`
ovos-logs list --error        # every ERROR line across all logs
ovos-logs slice --start "1-1-2024 09:00"   # a time-bounded slice
```

See the [Command-line Tools](cli-tools.md#reading-the-logs-ovos-logs) page for the full flag
reference.

---

## Watch the bus while you speak: `ovos-busmon`

All the stages in this guide talk to each other over the [messagebus](bus-service.md): the listener
emits an utterance message, the intent service emits a match, the skill emits a `speak`, and so on.
**[`ovos-busmon`](https://github.com/OpenVoiceOS/ovos-busmon)** is a small web app that connects to
the bus as a client and streams every one of those messages live to a browser tab, in one
filterable, searchable timeline, letting you follow a single utterance across every stage below
instead of tailing several log files.

**What to check:** install `ovos-busmon` from a clone in editable mode, run it, and open
`http://127.0.0.1:8005`:

```bash
git clone https://github.com/OpenVoiceOS/ovos-busmon
cd ovos-busmon
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
ovos-busmon
```

`ovos-busmon` needs `ovos-bus-client` 2.x, which has prereleases only, and `pip` installs one. The
separate virtual environment keeps that prerelease out of your OVOS install.

A plain `pip install ovos-busmon` does not include the web files, and the page returns 404
([ovos-busmon#65](https://github.com/OpenVoiceOS/ovos-busmon/issues/65)).

Filter by `*utterance*` to see the utterance leave the listener as `ovos.utterance.handle`. Text
that `ovos-say-to` sends shows as `recognizer_loop:utterance`. `ovos.intent.matched` shows which
pipeline stage claimed the utterance, `ovos.utterance.handled` shows that the request ended, and
`ovos.utterance.speak` shows that a skill asked for speech. Keep it bound to `127.0.0.1`/your LAN,
never expose it to the internet: it mirrors every message on the bus, including STT transcripts.
Authentication is off by default; a non-loopback bind refuses to start until you set
`BUSMON_TOKEN` or `BUSMON_USERNAME`/`BUSMON_PASSWORD`.

See **[Watching the Bus: `ovos-busmon`](troubleshooting-bus.md)** for the full install/config
reference, the security warning in detail, and a step-by-step walkthrough.

---

## Stage 1: Is the service even running, and is the bus reachable?

**Log:** `bus.log`. **Bus visual:** any message appearing at all in `ovos-busmon`

Before anything else, confirm the [messagebus](bus-service.md) server is up: everything else in
OVOS is a client of it, so if it is down nothing downstream can work.

```bash
ovos-listen
```

`ovos-listen` is the simplest possible probe. It emits `mycroft.mic.listen` and exits.

**What a working bus looks like:** the command returns to the shell within a second or so, and the
device starts listening.

**What an unreachable bus looks like:** with the stable `ovos-bus-client`, the command **does not
return**. It logs `Connection Refused. Is Messagebus Service running?` and tries the connection
again, with a longer delay each time. Press `Ctrl+C` and read `bus.log`, or check the service
directly with `systemctl --user status ovos-messagebus.service`. Do not read a command that keeps
running as success.

!!! warning "Alpha channel only"
    `ovos-bus-client` 2.7.3a1 and later print the address that was tried and exit non-zero:

    ```text
    ERROR: could not reach the messagebus at ws://127.0.0.1:8181 after 10 seconds.
    Is it running? Check with: systemctl --user status ovos-messagebus.service
    ```

Either way, start (or restart) `ovos-messagebus`, then `ovos-core` and `ovos-dinkum-listener`.
Check `bus.log` for `Message bus service started!`. Then check `skills.log` and `voice.log`: they
must not repeat `Connection Refused. Is Messagebus Service running?`. Clients reconnect on their
own with a backing-off retry (5 s → 60 s cap), so a bus restart does **not** require restarting
every client by hand. See [Bus restart / reconnect
behavior](bus-reconnect.md#bus-restart-reconnect-behavior) for exactly what to expect while they
recover.

If the bus is down when you start `ovos-busmon`, its web page does not open. `ovos-busmon` tries
the connection again every 5 seconds and starts the web server after the connection succeeds. If
the bus restarts while `ovos-busmon` runs and the stream stays empty, restart `ovos-busmon`.

!!! tip "Nothing wrong with the mic yet"
    This stage says nothing about audio hardware. It only confirms the messagebus itself accepts
    connections. Hardware problems show up in Stage 2.

---

## Prove the microphone and speaker work

!!! tip "Still copy-paste territory"
    The checks in this section are plain copy-paste commands with the expected result
    described after each one. You do not need to read logs or understand the output.
    The more technical material starts after this section.

Do these checks before you read wake word or STT logs. They test the sound card itself, not
OVOS, and they work on any Linux install (Raspberry Pi image or otherwise). If you're on
raspOVOS, there is also a Pi-specific diagnostics script: see [RaspOVOS
Troubleshooting](raspovos-troubleshooting.md#audio-issues), "Audio Issues".

### Does the OS see your microphone and speaker?

Run this command:

```bash
arecord -l
```

It lists every capture device the kernel found. Look for your microphone's card. If the list is
empty, the OS does not see the microphone. Unplug the microphone, plug it into a different USB
port, and run `arecord -l` again. If the list stays empty, the problem is the microphone, its
cable, or a missing driver, not OVOS. Ask for help in the
[OVOS Matrix chat](https://matrix.to/#/!XFpdtmgyCoPDxOMPpH:matrix.org?via=matrix.org) or the
[Open Conversational AI forum](https://community.openconversational.ai/) with the output of
`arecord -l` and your microphone model.

List playback devices the same way:

```bash
aplay -l
```

If your speaker is missing from this list, OVOS cannot play audio, no matter how you configure
the software.

### Record and play back a test file

Run this command:

```bash
arecord -d 5 test.wav && aplay test.wav
```

It records 5 seconds of audio, then plays the recording back. Speak during the recording. If
you hear your own voice, the mic and speaker both work at the hardware level. If you hear
silence or noise only, the problem is the microphone, its gain, or its wiring, not OVOS.

### Check capture level and mute

Run this command:

```bash
alsamixer
```

Press `F4` to switch to the capture view. Check the capture level is not near zero and not
muted. An `MM` mark means muted; press `m` to toggle it. Press `Esc` to exit.

You can also read and set levels without the interactive UI:

```bash
amixer
```

### PulseAudio or PipeWire?

Most current Linux systems route audio through PipeWire. Some still use PulseAudio. Either one
sits between the raw ALSA device and OVOS, and either can mute or misroute a device that ALSA
itself sees fine.

- **PipeWire:** run `wpctl status` to list sinks (speakers) and sources (microphones). The
  default device is marked with `*`. Inspect one device with `wpctl inspect $ID`.
- **PulseAudio:** run `pactl list short sources` for microphones, and `pactl list short sinks`
  for speakers.

If a device works at the ALSA level (the `arecord`/`aplay` checks above) but OVOS still can't
use it, check here that it is not muted or set to the wrong default.

---

## Stage 2: Did the mic/wake word fire?

**Log:** `voice.log` (service `ovos-dinkum-listener`, see [Speech Service](speech-service.md)).
**Bus filter:** `ovos.listener.record.started` / `ovos.listener.record.ended` (legacy
`recognizer_loop:record_begin` / `record_end`)

Before reading `voice.log`, confirm the hardware itself works: see [Prove the microphone and
speaker work](#prove-the-microphone-and-speaker-work) above.

The `DEBUG` lines below need `log_level` set to `DEBUG` (see
[Turning up log detail](#turning-up-log-detail)). At the `INFO` level, look for
`Wakeword detected`, `speech finished` and `Raw transcription:`. A healthy wake-word trigger and
recording cycle looks like this in `voice.log`:

```text
DEBUG - Wake word detected=hey_mycroft
DEBUG - Emitting hotword event: recognizer_loop:wakeword
DEBUG - Record begin
INFO - Wakeword detected
...
INFO - speech finished
INFO - Raw transcription: [...]
DEBUG - Record end
DEBUG - STT: ['what time is it']
```

Common failure signatures:

| Symptom in `voice.log` | Likely cause |
|---|---|
| No `Wakeword detected` line when you speak | Wake-word plugin isn't hearing you: check the [mic device/gain](#prove-the-microphone-and-speaker-work), or the [wake word](wake-word-plugins.md) model/sensitivity. |
| `Record begin` fires but never followed by `Record end` | The STT call does not return (network or server), or the microphone stopped sending audio. |
| Every recording lasts the full `listener.recording_timeout` (10 seconds by default) | VAD never detects silence: check the [VAD plugin](vad-plugins.md) config. |
| Repeated wake-word triggers with no speech after | False positives: the wake-word threshold may be too low. |

!!! warning "Alpha channel only"
    `ovos-dinkum-listener` 0.6.0a1 and later can run wake word verifier plugins.
    `DEBUG - wake word verifier plugins discarded detection` means that a verifier plugin rejected
    the trigger.

To hear the recorded audio yourself, turn on the listener's own recording keys in
[configuration](config.md) (user config, under `"listener"`):

```json
{
  "listener": {
    "save_utterances": true,
    "record_wake_words": true,
    "save_path": "/tmp/ovos-audio-debug"
  }
}
```

`save_utterances` writes every STT-bound recording as a `.wav` file under
`<save_path>/utterances/`. `record_wake_words` does the same for wake-word triggers under
`<save_path>/wake_words/`. Set them with:

```bash
ovos-config set -k save_utterances -v true
ovos-config set -k record_wake_words -v true
```

These files are raw recordings of everything the microphone picked up, and they stay on disk
until you delete them. Nothing prunes the directory. Turn both keys back off and clear
`<save_path>` once you have finished debugging. See
[Privacy & Security](privacy-security.md#what-is-written-to-disk) for what the listener writes
to disk by default.

`ovos-listen` can also force a listening cycle without saying the wake word at all. This is
useful for isolating STT problems (Stage 3) from wake word problems.

---

## Stage 3: Did STT produce text?

**Log:** `voice.log`. **Bus filter:** `ovos.utterance.handle` (legacy `recognizer_loop:utterance`)

Once recording stops, the audio is handed to the [STT plugin](stt-plugins.md). A healthy
transcription shows up as:

```text
DEBUG - STT: ['what time is it']
```

Common failure signatures:

| Symptom | Likely cause |
|---|---|
| `ERROR - Empty transcription, either recorded silence or STT failed!` | The STT engine returned nothing, or the listener removed the text as a known false transcription (`DEBUG - Filtered hallucinations: [...]`, top-level config keys `filter_hallucinations` and `hallucination_list`). Otherwise check that the STT plugin is installed and configured and, for online engines, that the network and API key work. |
| `WARNING - STT transcription below minimum confidence level!!!` | No candidate reached `listener.min_stt_confidence` (default `0.6`). The listener still keeps the best one, so expect wrong words, not silence. |
| Transcription text is garbled/wrong words | STT engine or language mismatch, not a bug in the pipeline: try a different STT plugin or model size. |

To skip the microphone and STT entirely and test everything **downstream** of this point, inject the
text directly onto the bus as if STT had already produced it:

```bash
ovos-say-to "what time is it"
```

This emits `Message("recognizer_loop:utterance", {"utterances": ["what time is it"], "lang": lang})`,
where `lang` is your configured language. `recognizer_loop:utterance` is the legacy name of the
`ovos.utterance.handle` message that the listener emits. It is the
single most useful command for isolating "is my problem in audio, or in matching/skills?" without
having to speak into a microphone at all.

In `ovos-busmon`, filter by `*utterance*`: an `ovos.utterance.handle` message with the right text
confirms that STT worked, regardless of what happens next.

---

## Stage 4: Which pipeline stage matched (or didn't)?

**Log:** `skills.log` (or `intents.log` if the intent service runs standalone). **Bus filter:**
`ovos.intent.matched`, `ovos.utterance.handled`

`ovos-core`'s `IntentService` logs every step of matching. A healthy match looks like:

```text
INFO - Parsing utterance: ['what time is it']
INFO - ovos-adapt-pipeline-plugin-high match (en-US): IntentHandlerMatch(...)
```

`ovos-adapt-pipeline-plugin-high` here is one entry of the configurable `intents.pipeline` list. The bundled default
pipeline (see [Pipelines Overview](pipelines-overview.md)) uses the canonical plugin IDs, in this
order:

--8<-- "snippets/default-pipeline.md"

!!! warning "Alpha channel only"
    `ovos-padatious-pipeline-plugin-medium` is in the default list of `ovos-config` 2.3.9a1 and
    later. The default list of the stable `ovos-config` 2.1.1 does not have it.

If nothing matches, every matcher in that list logs a
miss (as `no match from <bound method ...>`, naming the matcher's Python function) before the
utterance falls through to the next stage, and eventually to nothing:

```text
DEBUG - no match from <bound method ...StopService.match_high ...>
DEBUG - no match from <bound method ...ConverseService.match ...>
DEBUG - no match from <bound method ...OCPPipelineMatcher.match_high ...>
DEBUG - no match from <bound method ...PadatiousPipeline.match_high ...>
DEBUG - no match from <bound method ...AdaptPipeline.match_high ...>
...
```

Use `ovos-say-to` (Stage 3) to reproduce this deterministically without speaking, then grep
`skills.log` for the exact utterance text:

```bash
ovos-say-to "some phrase that does nothing" && ovos-logs show -l skills
```

A request ends with an `ovos.utterance.handled` event. For a matched intent, it comes after the
handler ends. On a stable install, some requests get no event of their own. Examples are a "stop"
request that goes to one active skill, an utterance that answers a skill's `get_response` question,
and a "stop" request or a general question that the Model2Vec matcher claims. The absence of the
event can also mean that the handler still runs, or that the intent service crashed or hung.
Jump back to [Stage 1](#stage-1-is-the-service-even-running-and-is-the-bus-reachable)'s
`systemctl --user status` check to confirm that `ovos-core` is alive. `ovos.utterance.cancelled`
means that the utterance was cancelled before matching.

!!! warning "Alpha channel only"
    `ovos-core` 2.3.0a1 and later sends `ovos.intent.unmatched` when every pipeline plugin rejected
    the utterance. The stable `ovos-core` 2.1.1 sends `complete_intent_failure`. `ovos-core`
    2.3.0a1 and later limits the wait for a handler to `intents.handler_timeout` seconds (300 by
    default).

**"Unknown pipeline matcher" in the logs.** A bare `pip install ovos-core` ships the converse,
fallback and stop matchers. Its `ovos-workshop` dependency adds the Padacioso matcher, which the
default pipeline does not list. It does not ship Adapt, Padatious, OCP or M2V — by design, so a
minimal deployment isn't forced to pull in every intent engine. If `intents.pipeline` in
`mycroft.conf` names a matcher (e.g. `adapt_high`, `ocp_high`) whose plugin package
(`ovos-adapt-parser`, `ovos-ocp-pipeline-plugin`, …) isn't installed, the intent service logs
"Unknown pipeline matcher" for it and skips it. Install the matcher plugin explicitly, or use the
installer, which bundles a working default set. For a dev/test environment on the stable
`ovos-core`, `pip install "ovos-core[plugins]"` installs Adapt, Padacioso and the M2V, OCP and
common-query matchers. Padatious is in the `lgpl` extra.

!!! warning "Alpha channel only"
    `pip install --pre "ovos-core[plugins]"` installs Adapt, Padatious, Padacioso and the
    Model2Vec, OCP and Common Query matchers.

Before blaming the skill's vocabulary, rule out the two upstream causes of
"installed but never matches":

1. **Did the skill load at all?** A skill that failed to load registers no intents, so it
   can never match — check `skills.log` for `Load of skill <skill_id> failed!` (a traceback
   follows) or `Skill <skill_id> failed to load` (the traceback is above it). The second line comes
   with a `mycroft.skills.loading_failure` bus event. An installed skill whose module cannot be
   imported logs one `Failed to load plugin entry point ...` line without a traceback and emits no
   bus event. Every healthy load announces `mycroft.skills.loaded` (plural) — plugin-skill loads
   via the Skill Manager also emit a singular `mycroft.skill.loaded`. See
   [Skill Manager](skill-manager.md).
2. **Has the matcher retrained since the install?** The Skill Manager sends
   `mycroft.skills.train` after it loads new skills, so a skill installed seconds ago may simply
   not be trained yet. The Padatious pipeline answers with `mycroft.skills.trained` when its
   training round finishes — that is the deterministic signal to watch in `ovos-busmon`
   (other pipeline plugins, like Adapt, don't need training and emit nothing).

!!! warning "Alpha channel only"
    `ovos-workshop` 7.0.7a1 and later catches an error from the skill constructor. `skills.log`
    then shows `Skill loading failed with` (a traceback follows) and
    `Skill <skill_id> failed to load`, and the bus carries `mycroft.skills.loading_failure`.
    The stable `ovos-core` 2.1.1 accepts only `ovos-workshop` versions below 8.0.0, so a stable
    install has `ovos-workshop` 7.0.6. There, an error in the skill's own `__init__` usually logs
    `Load of skill <skill_id> failed!` and emits no bus event. An error in `initialize()` logs
    `Skill __init__ failed with` (a traceback follows) and `Skill <skill_id> failed to load`, and
    emits `mycroft.skills.loading_failure`.

    `ovos-core` 2.1.4a1 and later loads every installed skill with no connectivity check, unless
    `skills.use_deferred_loading` is `true`. The stable `ovos-core` 2.1.1 does not load a skill
    whose `RuntimeRequirements` ask for network or internet until that connection is up.

Only after both check out is a persistent no-match usually a vocabulary/training-data problem
in the target skill, not a bug. See [Intent Layers](layers.md) and the
[Pipelines Overview](pipelines-overview.md) for how to add or reorder matchers. For a
symptom-by-symptom guide to this stage, see [Debugging Intent Matching](debugging-intent-matching.md).
And if the user reports a *beep* rather than silence, that is the `sounds.error` earcon confirming a
complete intent failure — see [Audio feedback cues](audio-service.md#audio-feedback-cues-earcons).

In `ovos-busmon`, filter by `ovos.intent.matched` (see which skill/intent name claimed it) or by
`ovos.utterance.handled` (confirm the lifecycle closed at all). This reproduces the same
information as the log grep above but across the whole pipeline at a glance, and lets you inspect
the full JSON payload of the match.

---

## Stage 5: Did the skill handler raise?

**Log:** `skills.log`. **Bus filter:** `ovos.intent.handler.error` (legacy
`mycroft.skill.handler.error`). Part of the handler-lifecycle trio `...handler.start` →
`...complete` / `...error` described in [The Life of an Utterance](life-of-an-utterance.md#5-skill-execution)

Once a skill's intent handler is invoked, any unhandled exception inside it is caught by the skill
base class, logged, and (unless disabled) spoken back as a generic error dialog:

```text
ERROR - <full traceback of the exception>
```

and the corresponding `...error` bus message is emitted so the orchestrator knows the handler
failed rather than silently returning nothing. Common failure signatures to grep for in
`skills.log`:

| Symptom | Likely cause |
|---|---|
| `Error handling event '<name>'` followed by a traceback | The skill's own handler code raised: read the traceback, it names the exact file/line. |
| `Failed to update settings.json` | Non-fatal. A settings write failed after a successful handler run. It doesn't explain a silent utterance. |
| No traceback, no `speak`, handler simply never runs | The bus dispatch itself failed to reach the skill process: check the skill actually loaded (see [Skill Manager](skill-manager.md)) and its `skill_id` matches the matched intent. |

!!! warning "Alpha channel only"
    `ovos-core` 2.3.0a1 and later logs `handler timeout for <skill_id>:<intent_name> after 300s`
    when the handler does not finish in `intents.handler_timeout` seconds (default 300). The
    `exception` key of the `ovos.intent.handler.error` payload says that the handler timed out.

In `ovos-busmon`, filter by `*handler.error` to catch any handler-lifecycle error message across
every skill in one view, or filter by the specific skill's ID to isolate its traffic.

---

## Stage 6: Did TTS speak?

**Log:** `audio.log` (service `ovos-audio`). **Bus filter:** `ovos.utterance.speak` (legacy
`speak`), `ovos.utterance.handled`

Once a skill calls `self.speak()`, `ovos-audio` picks up the message. A healthy synthesis + playback
cycle logs:

```text
INFO - Speak: what time is it, it's three o'clock
```

Common failure signatures:

| Symptom in `audio.log` | Likely cause |
|---|---|
| `ERROR - TTS synth failed! ...` followed by a traceback | The [TTS plugin](tts-plugins.md) itself errored (model missing, API failure for an online engine, bad voice config). |
| `ERROR - No fallback TTS available and main TTS failed!` | The primary engine failed and `tts.fallback_module` is not set. |
| `ERROR - TTS FAILURE! utterance : ...` | The primary and the fallback engine both failed. |
| No `Speak:` line at all, despite the skill having matched | The `ovos.utterance.speak` message never reached `ovos-audio`: check `ovos-audio` is actually running (Stage 1) and not crashed. |
| `Speak:` line present but no sound | Not a bug in the pipeline: check the audio sink: ALSA/PulseAudio device selection, system volume, or that the WAV file was actually written and playable. |

To test synthesis in isolation, without going through STT or intent matching at all:

```bash
ovos-speak "testing one two three"
```

This emits a bare `speak` message directly, exercising the TTS plugin → tts-transformer → playback
path described in [The Life of an Utterance](life-of-an-utterance.md#6-text-to-speech-tts). It skips
the dialog transformers, which run only for speech from a skill. If this command produces sound but
a real skill interaction doesn't, the problem is upstream: Stages 1-5 or a
[dialog transformer](dialog-transformers.md).

In `ovos-busmon`, filter by `ovos.utterance.speak`. Present with no sound points at the audio sink.
Absent, with everything upstream present, points at a silent or failed skill handler (Stage 5).

---

## Stage 7: Media and playback

**Log:** `audio.log` (service `ovos-audio`).
**Bus filter:** `ovos.common_play.search.start` / `.end`, `ovos.common_play.query` /
`ovos.common_play.query.response`, `ovos.common_play.status`

This stage only applies to media requests ("play some jazz", "next song"), not plain spoken
answers. It starts once [Stage 4](#stage-4-which-pipeline-stage-matched-or-didnt) has already
matched the utterance to the [OCP pipeline](ocp-pipeline.md) (`ovos-ocp-pipeline-plugin-high` /
`-medium` / `-low`). If OCP never claims the utterance at all, that is a Stage 4 problem, not a
Stage 7 one: check the pipeline miss log described there first.

**What to check:** three failure shapes, in order. (a) Search found nothing: is a media source
installed for that kind of media? A source is a
[MediaProvider plugin](ocp-pipeline.md#mediaprovider-plugins) or an installed
[OCP skill](ocp-skills.md). (b) A result was found but the stream never starts: is the right
[stream extractor](ocp-plugins.md) plugin (e.g. `ovos-ocp-youtube-plugin`) installed for that
source? (c) Audio plays on the wrong output or not at all: run the hardware/mixer checks from
[Prove the microphone and speaker work](#prove-the-microphone-and-speaker-work) above, and check the
OCP backend's `preferred_audio_services` order.

!!! warning "Alpha channel only"
    MediaProvider plugins need a prerelease of `ovos-ocp-pipeline-plugin`. They run inside the OCP
    pipeline, so a provider search emits no `ovos.common_play.query`. An OCP skill answers that
    query. A stable install searches OCP skills only.

    `ovos-media` has prerelease versions only. When it handles playback, read `media.log`.

See **[Troubleshooting Media and Playback](troubleshooting-audio.md)** for the full breakdown of
all three cases, the exact log lines and `ovos-busmon` filters for each, and links to the
relevant OCP config pages.

---

## Turning up log detail

A service logs at `INFO` when the configuration sets no `log_level`. To see the `DEBUG` lines
quoted in the stages above (pipeline misses, wake-word events, the STT result), raise the log level
in the [user configuration](config.md).

!!! note "`ovos-config set` only edits keys that already exist somewhere"
    `ovos-config set -k log_level -v DEBUG` looks for `log_level` in the *merged*
    configuration first. The `ovos-config` defaults do not set this key, so on a plain `pip`
    install the command fails with `Error: No key that fits the query`. `ovos-installer` writes
    `"log_level": "INFO"` to your user configuration, and raspOVOS sets `DEBUG` in the system
    configuration. On those installs the command works. If no configuration file has the key,
    add it to your user config file (`~/.config/mycroft/mycroft.conf`, creating it if it doesn't
    exist yet):

    ```json
    {
      "log_level": "DEBUG"
    }
    ```

    Once the key exists anywhere in the merged configuration (including after you've added it
    this way once), `ovos-config set -k log_level -v DEBUG` will find it and write it to
    `mycroft.conf` (the User layer). See [Configuration](config.md#config-layer-stack) for the
    layer order.

This applies to every service (they all watch the same configuration and pick up the change
without a restart). To raise the level for only one service, add the nested `"logging"` section
instead. The same first-time caveat applies, so add it directly to the user config file:

```json
{
  "logging": {
    "voice": { "log_level": "DEBUG" }
  }
}
```

When a `logging` section exists, the services do not read the top-level `log_level`. A service with
no entry of its own in that section reads `logging.log_level`, and uses `INFO` without it. To keep a
global level, set it in the section too:

```json
{
  "logging": {
    "log_level": "DEBUG",
    "voice": { "log_level": "DEBUG" }
  }
}
```

Two environment variables set the *starting* level and logger name before any configuration loads,
mostly useful when running a service by hand: `OVOS_DEFAULT_LOG_LEVEL` and `OVOS_DEFAULT_LOG_NAME`.
`OVOS_CONFIG_BASE_FOLDER` sets the XDG base folder name (default `mycroft`) that logging and
`PIDLock` use to find the config and PID directories.

---

## Reproducing an issue offline with `ovoscope`

If a bug reproduces reliably, don't keep re-triggering it on real hardware. Capture it once and
replay it. **[`ovoscope`](ovoscope-overview.md)** runs an in-process, mocked assistant (`MiniCroft`)
that loads real skills and the real intent-matching engines without any audio hardware, and its CLI
can turn a live bus session into a fixture file:

```bash
# capture a fixture; --live records from a running OVOS instance
ovoscope record --utterance "what time is it" --skill-id ovos-skill-date-time.openvoiceos --output fixture.json --live

# replay a fixture and exit non-zero on failure
ovoscope run fixture.json

# compare two fixture files
ovoscope diff expected.json actual.json
```

`record` also takes `--lang` (default `en-US`). Give `--skill-id` for the skill that answers: the
replay loads only the skills that the fixture names. With `--live`, `--skill-id` takes one skill and
`--bus-url` sets a non-default bus address. Without `--live`, `--skill-id` chooses which skills load
and `--pipeline` restricts the stages.

This turns "it happens sometimes on the device but I can't tell why" into a fixed, replayable test
case. See the [ovoscope guide](ovoscope-overview.md) for the full workflow, including
`End2EndTest` for writing an assertion once the fixture is captured.

---

## Where to ask for help

If the logs and bus traffic don't explain the problem, the OpenVoiceOS community is active on:

- **[OVOS Chat on Matrix](https://matrix.to/#/!XFpdtmgyCoPDxOMPpH:matrix.org?via=matrix.org)**,
  real-time chat with maintainers and other users. The
  [skills channel](https://matrix.to/#/#openvoiceos-skills:matrix.org) is specific to skill
  development questions.
- **[Open Conversational AI forum](https://community.openconversational.ai/)**. Longer-form
  questions, bug reports, and searchable past discussions.

When asking for help, include the relevant log excerpt (or an `ovos-busmon` JSON export) for the
stage where you stop seeing the expected messages. It is almost always faster to diagnose with the actual message
sequence than with a description of the symptom alone.

---

---

**Read next:** [The Life of an Utterance](life-of-an-utterance.md)
**Related:** [Debugging Intent Matching](debugging-intent-matching.md) · [Command-line Tools](cli-tools.md) · [Configuration](config.md) · [ovoscope Overview](ovoscope-overview.md) · [Bus Service](bus-service.md) · [RaspOVOS Troubleshooting](raspovos-troubleshooting.md) · [Watching the Bus: ovos-busmon](troubleshooting-bus.md) · [Troubleshooting Media and Playback](troubleshooting-audio.md)
