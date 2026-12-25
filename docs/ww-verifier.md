# Wake-word Verifier Plugins

<!-- agent-hint
covers: wake-word verifier plugins, the pre-wake VAD gate and two wake-word plugins
source: OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/hotwords.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/hotwords.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-vad-plugin-silero:ovos_vad_plugin_silero/__init__.py, OpenVoiceOS/ovos-ww-verifier-plugin-speaker:ovos_ww_verifier_plugin_speaker/__init__.py, OpenVoiceOS/ovos-ww-verifier-plugin-speaker:ovos_ww_verifier_plugin_speaker/__main__.py, OpenVoiceOS/ovos-ww-plugin-precise-onnx:ovos_ww_plugin_precise_onnx/__init__.py, OpenVoiceOS/ovos-ww-plugin-microwakeword:ovos_ww_plugin_microwakeword/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: answer-only-your-voice.md
-->

!!! abstract "In a nutshell"
    A "wake word" is the phrase that gets the assistant's attention, like "Hey Mycroft". Sometimes the assistant thinks it heard that phrase when it didn't. A wake-word verifier is a second pair of ears: after the wake word seems to have been detected, it double-checks the recorded audio and can cancel a false alarm before the assistant starts listening. This cuts down on the device waking up by accident. See the [Wake-word plugins](wake-word-plugins.md) for the detectors themselves, or the [Glossary](glossary.md) for terms.

To make the assistant answer only enrolled voices, see [Make OVOS Answer Only Your Voice](answer-only-your-voice.md).

The wake-word verifier framework lets one or more secondary plugins inspect the audio captured during a wake-word detection event and veto false triggers. This is separate from the detection plugin itself and runs as a post-detection gate. The listener service, [`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener), runs the verifiers.

!!! warning "Alpha channel only"
    Only a prerelease of `ovos-dinkum-listener`, 0.6.0a1 or later, loads verifier plugins. The stable release 0.5.0 ignores `listener.ww_verifiers`. Upgrade the listener with `pip install -U --pre ovos-dinkum-listener`.

---

## Pre-Wake VAD

Before the wake-word detector even fires, an optional VAD gate can filter frames that are clearly silent, reducing the detection surface for false activations.

```json
{
  "listener": {
    "vad_pre_wake_enabled": true
  }
}
```

When enabled, audio frames pass through the configured VAD plugin before reaching the wake-word model. A 5-second fallback returns the listener to the pre-wake VAD state if no wake word is detected.

The stable `ovos-config` 2.1.1 does not set the key, so the gate is off. Set the key to `false` to send all audio to the wake-word engine.

!!! warning "Alpha channel only"
    The default configuration of `ovos-config` 2.1.4a2 and later sets `vad_pre_wake_enabled` to `true`.

---

## Verifier Configuration

```json
{
  "listener": {
    "ww_verifiers": {
      "ovos-ww-verifier-silero": {"enabled": true, "threshold": 0.1}
    },
    "vad_pre_wake_enabled": false
  }
}
```

!!! warning "Alpha channel only"
    The `mycroft.conf` of `ovos-config` 2.1.4a2 and later disables `ovos-ww-verifier-silero`. Set `"enabled": true` to turn it on.

You can list more than one verifier. A detection is accepted only if all verifiers pass. `ovos-ww-verifier-silero` and `vad_pre_wake_enabled` both use a VAD to reject audio with no speech. If your VAD plugin is also Silero, use only one of the two. Other verifiers, such as the speaker verifier, do a different check. You can keep the pre-wake VAD on with them.

!!! warning "Installing a verifier plugin activates it"
    The listener loads every *installed* `opm.wake_word.verifier` plugin, not only the ones
    listed under `ww_verifiers` — an installed plugin absent from `ww_verifiers` still runs,
    with its own defaults. Set `"enabled": false` under that plugin's entry in `ww_verifiers`
    to opt back out. A verifier that you install runs after the next restart of the listener,
    with no configuration, unless `ww_verifiers` turns it off. The listener reads
    `ww_verifiers` only when it starts, so restart it after each change. The stable
    `ovos-config` 2.1.1 has no `ww_verifiers` entry, so with it the Silero verifier also runs
    when installed.

---

## OPM Verifier Interface

```python
from ovos_plugin_manager.templates.hotwords import HotWordVerifier

class MyVerifier(HotWordVerifier):
    def verify(self, chunk: bytes) -> bool:
        """Return True to accept the detection, False to veto it."""
        ...
```

Plugin entry point group: `opm.wake_word.verifier`.

```toml
# pyproject.toml
[project.entry-points."opm.wake_word.verifier"]
my-verifier = "my_package:MyVerifier"
```

The listener makes each verifier with `MyVerifier(config=...)`. `config` is the entry of the plugin under `listener.ww_verifiers`, or an empty dictionary.

`chunk` is the raw PCM audio that the listener kept up to the detection. With the default microphone settings, it is 16-bit mono at 16 kHz. It holds at most `listener.wakeword_chunks_to_save` microphone chunks (default `15`). If the pre-wake VAD gate opened for this detection, `chunk` starts after the audio chunk that opened the gate.

- A false return value rejects the detection. `None` is a false value.
- If `verify()` raises an exception, the listener logs it. That verifier then does not reject the detection.
- If the constructor raises an exception, the listener does not load that verifier.

The listener verifies only the wake words that start listening. It does not verify other hot words, stop words or the wake-up word of sleep mode.

---

## Silero Verifier

The reference verifier wraps the Silero VAD model to confirm that captured audio contains actual speech, not silence or transient noise:

```json
{
  "listener": {
    "ww_verifiers": {
      "ovos-ww-verifier-silero": {"enabled": true, "threshold": 0.1}
    },
    "vad_pre_wake_enabled": false
  }
}
```

The verifier scores the audio in 32 ms frames. It accepts the detection when one window of frames holds enough speech.

| Key | Default | Purpose |
| --- | --- | --- |
| `enabled` | `true` (shipped configuration: `false`) | Turn the verifier on or off |
| `threshold` | `0.5` (shipped configuration: `0.1`) | Lowest speech probability for a frame to count as speech |
| `min_speech_ratio` | `0.15` | Lowest share of speech frames in the best window |
| `window_seconds` | `1.0` | Length of that window in seconds |
| `model` | bundled `silero_vad.onnx` | Path to a custom Silero ONNX model |

A higher `threshold` needs stronger speech confidence. A lower value counts more frames as speech.

!!! warning "Alpha channel only"
    The stable release 0.1.0 of `ovos-vad-plugin-silero` does not have `min_speech_ratio` or `window_seconds`, and this section does not describe it. Upgrade the plugin with `pip install -U --pre ovos-vad-plugin-silero`.

!!! note
    `ovos-ww-verifier-silero` is the verifier that the listener's own examples use. It is not a separate PyPI package. It is an `opm.wake_word.verifier` entry point registered by [`ovos-vad-plugin-silero`](https://github.com/OpenVoiceOS/ovos-vad-plugin-silero) (see [VAD Plugins](vad-plugins.md)). Run `pip install -U --pre ovos-vad-plugin-silero` to make it available.

---

## Speaker Verification

The [`ovos-ww-verifier-plugin-speaker`](https://github.com/OpenVoiceOS/ovos-ww-verifier-plugin-speaker) plugin gates wake-word detections against enrolled household profiles. Only recognized household members can activate the assistant. The plugin silently ignores guests. With no profiles enrolled, the verifier fails open by default and allows everyone. The full procedure is in [Make OVOS Answer Only Your Voice](answer-only-your-voice.md).

The plugin has prereleases only. Install it in the environment that OVOS runs in:

```bash
pip install -U --pre ovos-ww-verifier-plugin-speaker
```

Enrollment is a one-time CLI step per person:

```bash
ovos-speaker-enroll Alice clip1.wav clip2.wav clip3.wav
```

Profiles are stored as embedding vectors in `~/.local/share/ovos_speaker_verifier/profiles.json`. No audio is retained. The plugin registers under `opm.wake_word.verifier` as `ovos-ww-verifier-speaker`. Wire it like any other verifier:

```json
{
  "listener": {
    "ww_verifiers": {
      "ovos-ww-verifier-speaker": {
        "model": "wespeaker-resnet34",
        "threshold": 0.45,
        "fail_open": false
      }
    }
  }
}
```

!!! warning "Fail-open is the default"
    `fail_open` defaults to **`true`**: an installed-but-unenrolled plugin accepts *every* activation. Set `"fail_open": false` to reject all detections until at least one profile is enrolled.

    `fail_open` also applies when profiles exist and the verifier cannot make an embedding of the audio, for example when the model download fails. With `true`, the verifier accepts that wake word. With `false`, it rejects it.

### Config keys

| Key | Type | Default | Purpose |
| --- | --- | --- | --- |
| `model` | str | `wespeaker-resnet34` | speakeronnx model alias or `.onnx` path |
| `threshold` | float | `0.45` | Global cosine-similarity acceptance threshold |
| `fail_open` | bool | `true` | Result when no profile is enrolled or no embedding can be made: `true` accepts, `false` rejects |
| `per_profile_thresholds` | dict | `{}` | Per-name threshold overrides, e.g. `{"Alice": 0.5}` |
| `profiles_path` | str | XDG data dir | Override the profile-storage location. Use a full path: the plugin does not expand `~` |
| `sample_rate` / `sample_width` / `channels` | int | `16000` / `2` / `1` | PCM format of the incoming audio chunk |

The `model` key accepts any alias from [`speakeronnx`](https://github.com/TigreGotico/speakeronnx)'s model registry: `wespeaker-resnet34` (default), `wespeaker-ecapa512`, `campplus`, `titanet-small`/`titanet-large`, `eres2net`, `redimnet-b2`, and others. It also accepts a direct `.onnx` path.

!!! note "Threshold is model-specific"
    The `threshold` does **not** transfer between models. Cosine-similarity scales differ greatly by architecture. The same enrolled-vs-guest pair scored ~0.95 on `titanet-small` but ~0.17 on `campplus`. The default `0.45` is calibrated only for `wespeaker-resnet34`. If you change `model`, you must re-tune `threshold`.

!!! warning "Enroll again after you change the model"
    The enrollment command does not read `mycroft.conf`. A profile is valid only for the model that made it. If you change `model`, enroll each person again with `ovos-speaker-enroll --model <alias> <name> <clips>`. If you set `profiles_path`, give `--profiles-path` too. When the vector sizes of the profile and the model differ, the verifier raises an error. The listener then does not reject the detection, even with `fail_open` set to `false`.

    The verifier reads the profiles at the first wake word and keeps them. Restart OVOS after you enroll a person.

Use case: household authorization, a shared-wake-word deployment where each registered user's voice profile allows or denies activation.

!!! info "The verifier gates, it does not identify"
    `verify()` returns only a boolean. The name of the matched profile goes to an `INFO` line
    of the listener log. It does not go on the bus, into the session or to skills. So the
    accept/reject gate is the whole feature: per-speaker personalization and per-speaker
    [permissions](permissions.md) cannot be built on top of it.

---

## Precise-ONNX Plugin

[`ovos-ww-plugin-precise-onnx`](https://github.com/OpenVoiceOS/ovos-ww-plugin-precise-onnx) provides high-accuracy wake-word detection from `.onnx` model files, without TensorFlow Lite dependency.

```json
{
  "hotwords": {
    "hey_mycroft": {
      "module": "ovos-ww-plugin-precise-onnx",
      "model": "https://github.com/OpenVoiceOS/precise-lite-models/raw/master/wakewords/en/hey_mycroft.onnx",
      "trigger_level": 3,
      "sensitivity": 0.5
    }
  }
}
```

---

## microWakeWord Plugin

> **Status:** [OpenVoiceOS/ovos-ww-plugin-microwakeword](https://github.com/OpenVoiceOS/ovos-ww-plugin-microwakeword) is on PyPI as an alpha: `pip install -U --pre ovos-ww-plugin-microwakeword`.

OVOS wake-word plugin wrapping [microWakeWord](https://github.com/kahrendt/microWakeWord) TFLite streaming models from the ESPHome ecosystem. Enables zero-cost sub-1 MB wake-word models originally designed for microcontrollers.

This example runs the version 2 `hey_mycroft` model:

```json
{
  "hotwords": {
    "hey_mycroft": {
      "module": "ovos-ww-plugin-microwakeword",
      "model": "https://github.com/esphome/micro-wake-word-models/raw/main/models/v2/hey_mycroft.tflite",
      "probability_cutoff": 0.95,
      "sliding_window_size": 5
    }
  }
}
```

Set `model` in this entry. The shipped `hotwords.hey_mycroft` entry has a `model` key, and your entry merges with it. `model` has priority over `model_name`.

For a wake word with no shipped entry, you can set `model_name` and `model_version` instead. The default `model_version` is `1`, and `hey_mycroft` exists only as version 2. The default `probability_cutoff` and `sliding_window_size` make a version 2 model wake on other speech. Copy both values from the ESPHome manifest of the model.

---

## Related Pages

- [Make OVOS Answer Only Your Voice](answer-only-your-voice.md): set up the speaker verifier
- [Change the Wake Word Without Training](change-wake-word-without-training.md): other ways to cut false activations
- [Wake-word Plugins](wake-word-plugins.md): detection plugin reference
- [VAD Plugins](vad-plugins.md)
- [Listener / Speech Service](speech-service.md)

## Further reading

- [A Noise Filter for Better Listening (Pre-Wake VAD)](https://blog.openvoiceos.org/posts/2025-11-06-prewake-vad): OVOS blog

---
**Read next:** [Wake-word Plugins](wake-word-plugins.md)
**Related:** [VAD Plugins](vad-plugins.md) · [Speech Service](speech-service.md) · [Choosing Plugins](choosing-plugins.md)
