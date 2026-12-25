# Make OVOS Answer Only Your Voice

<!-- agent-hint
covers: speaker verification of the wake word
source: OpenVoiceOS/ovos-ww-verifier-plugin-speaker:ovos_ww_verifier_plugin_speaker/__init__.py, OpenVoiceOS/ovos-ww-verifier-plugin-speaker:ovos_ww_verifier_plugin_speaker/__main__.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/hotwords.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/answer-only-your-voice.md
see: ww-verifier.md
-->

!!! abstract "In a nutshell"
    Anyone in the room can say the wake word. A speaker verifier checks *who* said it. You record a few clips of each person in your household once. After that, when someone else says the wake word, the assistant stays silent. The verifier stores each voice on your device as a list of numbers, not as audio. Your own recordings stay where you saved them.

The speaker verifier is the plugin [`ovos-ww-verifier-plugin-speaker`](https://github.com/OpenVoiceOS/ovos-ww-verifier-plugin-speaker). It runs after the wake-word engine fires and before the assistant starts to listen. It compares the voice in the wake-word audio with the voices you enrolled. If no enrolled voice matches, the [listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener) drops the activation. See [Wake-word Verifiers](ww-verifier.md) for how verifiers fit into the listener.

The listener can run more than one verifier. For example, the Silero verifier `ovos-ww-verifier-silero` rejects wake words with no speech in them. It comes from [`ovos-vad-plugin-silero`](https://github.com/OpenVoiceOS/ovos-vad-plugin-silero) (see [VAD Plugins](vad-plugins.md)). The blog post [Only you can order the cheeseburgers: Speaker verification comes to OVOS](https://blog.openvoiceos.org/posts/2026-09-26-speaker-verifier) shows the verifier in use.

!!! warning "Alpha channel only"
    Only the [prerelease channel](release-channels.md) of `ovos-dinkum-listener` loads verifiers. Upgrade the listener with `pip install -U --pre ovos-dinkum-listener`. Without `-U`, pip keeps the listener that is already installed.

    The `mycroft.conf` of `ovos-config` 2.1.4a2 and later disables `ovos-ww-verifier-silero`.

## Before you start

- A working wake word. See [Change your wake word](wake-word-plugins.md#change-your-wake-word).
- Three or more recordings of each person, 16 kHz mono WAV. Ordinary sentences work. The wake word itself is not necessary. Five to thirty seconds of speech per person in total gives a better profile.

## Set it up

1. Install the plugin into the environment that OVOS runs in:

    ```bash
    pip install -U --pre ovos-ww-verifier-plugin-speaker
    ```

2. Enroll each person. Give a name, then the clips:

    ```bash
    ovos-speaker-enroll Alice alice1.wav alice2.wav alice3.wav
    ovos-speaker-enroll Bob bob1.wav bob2.wav bob3.wav
    ```

    The command prints the stored profiles:

    ```text
    Enrolled 'Alice' from 3 clip(s).
    Profile dim=256  norm=1.000000
    Profiles saved to: /home/<user>/.local/share/ovos_speaker_verifier/profiles.json
    Enrolled speakers: ['Alice']
    ```

    The first run downloads the speaker model. With the default model, the profiles file holds one vector of 256 numbers per person and no audio.

    Run the command as the user that runs the listener, because the default profiles file is in the home directory of that user. If you set `profiles_path`, give the same file with `--profiles-path`. Use a full path in `profiles_path`, because the plugin does not expand `~`.

    A second enrollment of the same name replaces the profile. Give all the clips of that person in one command. No command removes a person. To remove one, delete the entry for that name from `profiles.json`.

3. Add the verifier to `~/.config/mycroft/mycroft.conf`:

    ```json
    {
      "listener": {
        "ww_verifiers": {
          "ovos-ww-verifier-speaker": {
            "threshold": 0.45,
            "fail_open": false
          }
        }
      }
    }
    ```

4. Restart OVOS:

    --8<-- "snippets/restart-ovos.md"

    The listener reads the verifier settings when it starts. It reads the profiles at the first wake word and keeps them. After you enroll or remove a person, or change a verifier key, restart OVOS.

5. Say the wake word. When a profile is enrolled, the listener log has one `INFO` line for each decision, with a name, the score and the threshold. An accepted line names the first profile that reaches its threshold. A rejected line names the best match. The plugin writes no line when no profile is enrolled or when it cannot process the audio.

    ```text
    speaker verifier accepted Alice (score 0.738, threshold 0.45)
    speaker verifier rejected unknown speaker (best match Alice score 0.116, threshold 0.45)
    ```

    These two lines come from a test with three synthetic voices and Alice enrolled. Alice's "Hey Jarvis, what time is it?" scored 0.738. The two other voices scored 0.116 and 0.170.

## What happens to a rejected wake word

A rejected speaker removes the wake word event itself. The bus gets no `recognizer_loop:wakeword` and no `recognizer_loop:record_begin`, so no skill sees the activation.

| Speaker | Profiles enrolled | `fail_open` | Result |
|---|---|---|---|
| An enrolled person | yes | any | The assistant listens |
| Anyone else | yes | any | The assistant stays silent |
| Anyone | none | `true` | The assistant listens |
| Anyone | none | `false` | The assistant stays silent |

!!! note "Installing the plugin turns it on"
    The listener runs every installed verifier unless its config sets `"enabled": false`. With `fail_open` at its default of `true`, the verifier accepts everyone until you enroll the first person. Enroll first, then set `fail_open` to `false`.

## Tune the threshold

The `threshold` is the lowest cosine similarity that counts as a match. Scores are between -1 and 1. A higher value rejects more guests and also more of your own wake words. A lower value does the opposite. Lower it for a distant or noisy microphone.

The default of 0.45 is for the default model, `wespeaker-resnet34`. **Each model has its own score scale.** If you change `model`, find the threshold for that model: compare the scores in the log for your own voice and for a guest, and choose a value between them. Set a different value for one person with `per_profile_thresholds`, for example `{"Bob": 0.5}`.

A profile is valid only for the model that made it. The enrollment command uses `wespeaker-resnet34` unless you give `--model`. After you change `model`, enroll every person again with the same model, then restart OVOS:

```bash
ovos-speaker-enroll --model wespeaker-resnet293 Alice alice1.wav alice2.wav alice3.wav
```

## Configuration keys

| Key | Default | What it does |
|---|---|---|
| `model` | `wespeaker-resnet34` | Speaker model: a `speakeronnx` alias or a path to an `.onnx` file |
| `threshold` | `0.45` | Lowest similarity that counts as a match |
| `fail_open` | `true` | Result when no profile is enrolled, the model does not load, or the audio cannot be processed: `true` accepts the wake word, `false` rejects it |
| `profiles_path` | `~/.local/share/ovos_speaker_verifier/profiles.json` | Where the profiles are stored |
| `per_profile_thresholds` | `{}` | A threshold for each name |
| `enabled` | `true` | Set `false` to keep the plugin installed but inactive |

With `fail_open` set to `false`, a model that does not load makes the assistant ignore every wake word. The log then has no `speaker verifier` line. Check that the speaker model is downloaded. The `DEBUG` log level shows each discarded detection.

The [`speakeronnx` model list](https://github.com/TigreGotico/speakeronnx/blob/dev/docs/models.md) has the other speaker models. The [plugin README](https://github.com/OpenVoiceOS/ovos-ww-verifier-plugin-speaker#readme) lists the audio format keys.

## Limits

- The verifier checks a voice, not a password. A recording of an enrolled person can pass.
- Enroll clips recorded on the microphone that OVOS uses, so the profile matches what the verifier hears.
- The verifier sees only the wake-word audio. A short wake word gives less speech to compare.
- The verifier does not check the command that follows the wake word. Another person can speak the command after an enrolled person says the wake word.
- A turn that starts without a wake word is not checked. An example is an `ovos.mic.listen` message (legacy: `mycroft.mic.listen`), from a button or from a skill that asks a question.
- With `listener.continuous_listen`, no turn needs a wake word. With `listener.hybrid_listen`, the turns after the first command need none. See [Listening State Machine](speech-service.md#listening-state-machine).
- A hot word that does not start listening is not checked, also when it sends an utterance or a bus event.
- The verifier only accepts or rejects. Skills do not learn who spoke: see [Permissions](permissions.md).

**Related:** [Wake-word Verifiers](ww-verifier.md) · [Wake-word Plugins](wake-word-plugins.md) · [Change the Wake Word Without Training](change-wake-word-without-training.md) · [Make It Yours](personalize.md) · [Privacy and Security](privacy-security.md)
