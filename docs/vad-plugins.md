# Voice Activity Detection (VAD) Plugins

<!-- agent-hint
covers: VAD engines, listener timing keys, listener.VAD config, fallback chain, the VADEngine interface and how to write a VAD plugin
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/vad.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/vad.py, OpenVoiceOS/ovos-vad-plugin-silero:ovos_vad_plugin_silero/__init__.py, OpenVoiceOS/ovos-vad-plugin-webrtcvad:ovos_vad_plugin_webrtcvad/__init__.py, OpenVoiceOS/ovos-vad-plugin-noise:ovos_vad_plugin_noise/__init__.py, OpenVoiceOS/ovos-vad-plugin-noise:ovos_vad_plugin_noise/silence.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ww-verifier.md
-->

!!! abstract "In a nutshell"
    *Voice Activity Detection* (VAD) is how the assistant tells the difference between someone actually speaking and plain silence or background noise. It lets the system know when you have started talking. It also tells the system when you have finished, so it knows when to stop listening and respond. Without it, the assistant would not know where your command begins and ends. See the [Glossary](glossary.md) for related terms.

Voice Activity Detection (VAD) is a critical component of [ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener), the OVOS [speech service](speech-service.md). It identifies segments of audio that contain human speech, so the system can ignore silence and background noise.

!!! note "Audio format contract"
    Like STT and wake-word plugins, VAD plugins receive raw PCM from the [microphone plugin](mic-plugin-development.md#the-microphone-interface): **16 kHz sample rate, 16-bit samples, mono, little-endian**, delivered in **4096-byte chunks** by default.

## How it works

The listener sends microphone audio to the VAD engine only at some stages. With the pre-wake gate off, VAD does not run while the listener waits for the wake word. The primary roles of VAD are:

1.  **Speech Start Detection**: Recording starts when the wake word is detected. VAD then decides when the command starts. If no speech starts within `listener.recording_timeout_with_silence` seconds, the recording ends.
2.  **Speech End Detection**: Identifying when the user has finished speaking, so the audio can be sent for processing (STT).
3.  **Pre-wake gate**: With `listener.vad_pre_wake_enabled` set to `true`, the wake word engine runs only after VAD detects speech. If no wake word follows within 5 seconds, the listener goes back to the gate. If the assistant does not hear the wake word, set this key to `false` to find out if VAD is the cause.
4.  **Silence removal**: With `listener.remove_silence` (`true` in the shipped config) and a non-streaming STT plugin, VAD trims silence from the recording before transcription.

!!! warning "Alpha channel only"
    Only a prerelease of `ovos-config`, 2.1.4a2 or later, sets `listener.vad_pre_wake_enabled` to `true`. The stable release 2.1.1 does not set the key, so the pre-wake gate is off. Install the prerelease with `pip install -U --pre ovos-config`.

### Timing keys

The VAD plugin says if one chunk of audio is speech. These `listener` keys say how long speech or silence must last:

| Key | Shipped value | Effect |
|---|---|---|
| `listener.speech_begin` | `0.3` | Seconds of speech before a command counts as started |
| `listener.silence_end` | `0.7` | Seconds of silence before a command counts as ended |
| `listener.recording_timeout_with_silence` | `3.0` | Seconds the listener waits for speech to start |
| `listener.recording_timeout` | `10.0` | Maximum length of the recording of one command, in seconds |

`ovos-dinkum-listener` does not read the `silence_method`, `speech_seconds` and `silence_seconds` keys inside `listener.VAD`. See [Speech Activity (VAD)](config-reference.md#4-speech-activity-vad).

!!! tip "Recommended: silero"
    `ovos-vad-plugin-silero` uses a small neural model and gives the most accurate
    speech/silence boundary detection. It is the recommended default when you can afford
    the modest extra CPU cost of running it. `ovos-vad-plugin-webrtcvad` is a good lighter
    fallback: CPU-only and widely used, at somewhat lower accuracy. `ovos-vad-plugin-noise`
    is the least accurate and uses no machine learning model. None of the three downloads
    a model at run time.

    **Relative footprint:** silero runs a small neural model, so it is heavier than the
    energy/noise or WebRTC VADs. It is still light next to a wake word or STT model, since
    VAD only has to classify one chunk as speech/silence, not decode it.

## Configuration

You can configure the VAD plugin in your `mycroft.conf`. The example below uses
`ovos-vad-plugin-webrtcvad` purely to show the shape of the config. See
[ovos-vad-plugin-silero](#ovos-vad-plugin-silero) below for the recommended plugin's config:

```json
{
 "listener": {
   "VAD": {
     "module": "ovos-vad-plugin-webrtcvad",
     "ovos-vad-plugin-webrtcvad": {
       "vad_mode": 3
     }
   }
 }
}

```

## Supported VAD Plugins

| Plugin | Description | Maturity |
|--------|-------------|----------|
| [ovos-vad-plugin-webrtcvad](https://github.com/OpenVoiceOS/ovos-vad-plugin-webrtcvad) | Based on Google's WebRTC VAD (`webrtcvad-wheels`). Lightweight, CPU-only, widely used. `vad_mode` (0 to 3) sets how aggressively it filters out non-speech. `0` is the least aggressive: most permissive, more likely to classify borderline audio as speech. `3` is the most aggressive at filtering out non-speech and is the plugin's default. | Stable |
| [ovos-vad-plugin-silero](https://github.com/OpenVoiceOS/ovos-vad-plugin-silero) | Uses the Silero deep-learning model for high-accuracy VAD, particularly in noisy environments. | Stable |
| [ovos-vad-plugin-precise](https://github.com/OpenVoiceOS/ovos-vad-plugin-precise) | Trained with `precise-lite-trainer`. Archived on GitHub; kept in the shipped `mycroft.conf` fallback chain for compatibility. | Deprecated |
| [ovos-vad-plugin-noise](https://github.com/OpenVoiceOS/ovos-vad-plugin-noise) | Simple energy/noise-threshold VAD with no model download. | Stable |

--8<-- "snippets/maturity-disclaimer.md"

Install the plugin that you want:

```bash
pip install -U --pre ovos-vad-plugin-silero
pip install -U --pre ovos-vad-plugin-webrtcvad
pip install -U --pre ovos-vad-plugin-noise
```

These commands install prereleases. The stable release of `ovos-vad-plugin-noise` requires [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) below 2.0.0, so it does not fit an install that has version 2 or later. Version 0.1.3a8 of `ovos-vad-plugin-noise` and version 0.0.3a5 of `ovos-vad-plugin-webrtcvad` require `ovos-plugin-manager` 2.1.0 or later and below 3.0.0, so they do not fit an install that has version 3. Version 0.1.6a1 of `ovos-vad-plugin-silero` accepts version 3.

> Specification: audio capture and VAD are deployer-defined components feeding the listener. See [OVOS-AUDIO-IN-1](https://github.com/OpenVoiceOS/architecture/blob/dev/audio-in.md) for the audio-input service that consumes their output.

---

## Choosing a VAD engine

- **Silero VAD** ([snakers4/silero-vad](https://github.com/snakers4/silero-vad)): a ~0.8MB (the bundled `silero_vad.onnx`)
  neural model, under 1ms per 30ms chunk on one CPU thread, the accuracy pick in noisy
  rooms and the recommended default.
- **WebRTC VAD** ([py-webrtcvad](https://github.com/wiseman/py-webrtcvad)): the classical
  signal-processing VAD from Google's WebRTC stack. No model download, lighter, somewhat
  less accurate.
- **Noise/energy threshold** (`ovos-vad-plugin-noise`): a plain threshold heuristic, no ML
  at all. Zero footprint, least accurate; for hardware where nothing else fits.

## Technical Explanation

All VAD plugins inherit from the `VADEngine` base class in [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) (see [Plugin Manager](plugin-manager.md)).

### The VADEngine Interface

This is the base class in `ovos_plugin_manager.templates.vad`, shortened, with comments added:

```python
class VADEngine:
    def __init__(self, config: Optional[dict] = None,
                sample_rate: Optional[int] = None):
        # config keys: padding_duration_ms (default 300), frame_duration_ms
        # (default 30), thresh (default 0.8); sample_rate falls back to
        # listener.sample_rate in core config, then 16000
        self.config_core = Configuration()
        self.config = config or {}
        self.sample_rate = sample_rate or \
            self.config_core.get("listener", {}).get("sample_rate", 16000)
        ...

    @abc.abstractmethod
    def is_silence(self, chunk) -> bool:
        # return True if the chunk is silence, False if it is speech
        return False

    def reset(self):
        # reset any internal state between utterances (optional)
        pass

```

Subclasses only need to implement `is_silence`. The base class provides
`extract_speech(audio)`, which uses `is_silence` over a sliding window to trim
leading/trailing silence from a buffer. `extract_speech` returns `None` if it finds no
speech, or if the buffer ends before enough trailing silence follows the speech.
The base class also has a `runtime_requirements` classproperty that returns a
[`RuntimeRequirements`](skill-runtime-requirements.md) declaration. Neither
`ovos-plugin-manager` nor `ovos-dinkum-listener` reads it.

## Creating Your Own VAD Plugin

To create a new VAD plugin, subclass `VADEngine` and implement its one abstract method,
`is_silence(self, chunk) -> bool`. The base class handles everything else: `extract_speech`,
the padding/threshold bookkeeping in `__init__`, and `runtime_requirements`.

`is_silence` gets chunks of different sizes. The listener passes microphone chunks (4096 bytes,
128 ms, by default). `extract_speech` passes frames of `frame_duration_ms` (default 30 ms,
960 bytes at 16 kHz). If your model needs a fixed window, buffer the audio inside the plugin.
Clear that buffer in `reset()`, which the listener calls after each command.

### 1. A minimal working plugin

Project layout:

```
ovos-vad-plugin-mymodel/
├── pyproject.toml
└── ovos_vad_plugin_mymodel/
    └── __init__.py
```

`ovos_vad_plugin_mymodel/__init__.py`:

```python
from ovos_plugin_manager.templates.vad import VADEngine


class MyCustomVAD(VADEngine):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.my_model = load_my_model()  # replace with your real model

    def is_silence(self, chunk) -> bool:
        # Implement your VAD logic here
        # Return True for silence, False for speech
        is_speech = self.my_model.predict(chunk)
        return not is_speech

```

### 2. Registration

`pyproject.toml`. The entry point is what makes it a plugin. The group must be `opm.VAD`
(note the uppercase `VAD`), and the entry-point name (left of `=`) is the string users put
in their `mycroft.conf`:

```toml
[project]
name = "ovos-vad-plugin-mymodel"
version = "0.1.0"
dependencies = ["ovos-plugin-manager"]

[project.entry-points."opm.VAD"]
ovos-vad-plugin-mymodel = "ovos_vad_plugin_mymodel:MyCustomVAD"

```

There is a parallel `opm.VAD.config` group for a dict of config metadata used by
installers and GUIs. It is optional. Add it once the plugin has settings worth
advertising.

Register a plugin under `opm.VAD`.

!!! warning "Alpha channel only"
    Only a prerelease of `ovos-plugin-manager`, 2.6.1a2 or later, accepts the legacy alias `ovos.plugin.VAD`. The stable release 2.2.0 does not find a plugin that is registered under that alias. Install the prerelease with `pip install -U --pre ovos-plugin-manager`.

### 3. Test it without OVOS

`VADEngine` is a plain class with no messagebus connection, so a unit test needs no
running OVOS stack:

```python
from ovos_plugin_manager.templates.vad import VADEngine


class StubVAD(VADEngine):
    """Deterministic stand-in for MyCustomVAD, no real model needed for this test."""
    def is_silence(self, chunk) -> bool:
        return chunk == b"\x00" * len(chunk)


vad = StubVAD()
silence_chunk = b"\x00" * 640
assert vad.is_silence(silence_chunk) is True
```

### 4. Verify discovery

After `pip install -e .`:

```python
from ovos_plugin_manager.vad import find_vad_plugins

print(find_vad_plugins())
# {'ovos-vad-plugin-mymodel': <class '...MyCustomVAD'>}
```

`load_vad_plugin(name)` returns the same uninstantiated class for one plugin name. You
construct it yourself with your config dict.

### 5. Checklist before you publish

1. The class subclasses `VADEngine` and implements `is_silence(chunk) -> bool`.
2. `__init__` accepts `config=None` and `sample_rate=None` and works with an empty config
   (or call `super().__init__(config, sample_rate)` and add nothing new).
3. The entry-point group in `pyproject.toml` is `opm.VAD`.
4. Unit tests exercise `is_silence` directly, with no OVOS services running.
5. `find_vad_plugins()` discovers the installed plugin under the expected name.

## Standalone Usage

You can use the VAD engine in your own scripts:

```python
import wave

from ovos_plugin_manager.vad import find_vad_plugins

# Load the plugin
plugins = find_vad_plugins()
vad_class = plugins["ovos-vad-plugin-webrtcvad"]
vad = vad_class()

# Read a 16 kHz, 16-bit, mono WAV file, one microphone chunk at a time
with wave.open("command.wav", "rb") as wav:
    while chunk := wav.readframes(2048):  # 4096 bytes
        if not vad.is_silence(chunk):
            print("Speech detected!")

```

The WebRTC plugin smooths its result over a window of frames. With the default settings, it
reports speech only after at least 270 ms of voiced audio. Give it the chunks in order.

# VAD Plugins Reference

Detailed per-plugin configuration for the same roster listed in
[Supported VAD Plugins](#supported-vad-plugins) above.

## ovos-vad-plugin-webrtcvad

- **GitHub**: [OpenVoiceOS/ovos-vad-plugin-webrtcvad](https://github.com/OpenVoiceOS/ovos-vad-plugin-webrtcvad)


- **Description**: Voice activity detection using webrtcvad.

!!! warning "Alpha channel only"
    The stable `ovos-plugin-manager` does not find the stable release of this plugin. Install the prerelease with `pip install -U --pre ovos-vad-plugin-webrtcvad`.

| Config key | Default | Effect |
|---|---|---|
| `vad_mode` | `3` | How strongly WebRTC filters out non-speech, `0` to `3` |
| `padding_duration_ms` | `300` | Length of the smoothing window |
| `frame_duration_ms` | `30` | Frame length given to WebRTC: `10`, `20` or `30` |
| `thresh` | `0.8` | More than this share of the window must be speech to start speech, or non-speech to end it |

---

## ovos-vad-plugin-noise

- **GitHub**: [OpenVoiceOS/ovos-vad-plugin-noise](https://github.com/OpenVoiceOS/ovos-vad-plugin-noise)


- **Description**: simple VAD plugin extracted from the archived [ovos-listener](https://github.com/OpenVoiceOS/ovos-listener/blob/dev/ovos_listener/silence.py)

!!! warning "Alpha channel only"
    The stable `ovos-plugin-manager` does not find the stable release of this plugin. Install the prerelease with `pip install -U --pre ovos-vad-plugin-noise`.

| Config key | Default | Effect |
|---|---|---|
| `method` | `"all"` | `"ratio"`, `"threshold"` or `"all"`. `"all"` applies the ratio test only |
| `max_current_ratio_threshold` | `2.0` | Ratio test: a chunk is silence if the maximum energy divided by the chunk energy is above this value. A chunk with zero energy (for example, all samples `0`) counts as speech |
| `max_energy` | not set | Fixed maximum energy for the ratio test. If not set, the plugin uses the loudest chunk since the last reset |
| `energy_threshold` | not set (`1000.0` in the shipped config) | For `"threshold"`: a chunk below this energy is silence. Set it for this method, or the plugin starts with no threshold and reports every chunk as silence |

---

## ovos-vad-plugin-silero

- **GitHub**: [OpenVoiceOS/ovos-vad-plugin-silero](https://github.com/OpenVoiceOS/ovos-vad-plugin-silero)


- **Description**: Silero Voice Activity Detection (VAD) plugin. The Silero ONNX
  model **ships inside the package**, so it runs fully offline with no first-run
  download. It needs 16 kHz, 16-bit, mono PCM audio. The plugin does not check or
  resample the input. It reads every chunk as 16 kHz audio, so audio at another rate
  gives wrong results with no error. Keep the
  [microphone plugin](mic-plugin-development.md#the-microphone-interface) at 16 kHz.

### Default Configuration

```jsonc
{
    "listener": {
        "VAD": {
            "module": "ovos-vad-plugin-silero",
            "ovos-vad-plugin-silero": {
                // speech-probability cutoff; below this a chunk is treated as silence
                "threshold": 0.2,
                // the shipped default loads ovos-vad-plugin-precise if this plugin
                // fails to load, forming a chain (precise -> webrtcvad -> noise)
                "fallback_module": "ovos-vad-plugin-precise"
            }
        }
    }
}

```

| Config key | Default | Effect |
|---|---|---|
| `threshold` | `0.2` | Speech-probability cutoff. Chunks scoring below it are classified as silence |
| `fallback_module` | `ovos-vad-plugin-precise` | VAD plugin to load if this one fails to load (not installed, or an error at start). An error while it runs does not switch plugins. The shipped `mycroft.conf` chains it: `precise` → `webrtcvad` → `noise`. If no plugin in the chain loads, the listener does not start |
| `model` | bundled `silero_vad.onnx` | Optional: path to a custom ONNX model, overriding the one shipped in the package. Not set by default |

!!! tip "Same package also provides a pre-wake VAD verifier"
    `ovos-vad-plugin-silero` registers a second entry point, `ovos-ww-verifier-silero`
    (`opm.wake_word.verifier`), which re-checks that a wake word activation actually
    contains speech before waking. It works as a "noise filter" that cuts false wakes.
    It has its own `threshold`. See the Pre-Wake VAD blog post below.

!!! warning "Alpha channel only"
    Only a prerelease of `ovos-dinkum-listener`, 0.6.0a1 or later, loads verifier plugins. The stable release 0.5.0 ignores `listener.ww_verifiers`. The `0.5` default of the verifier's `threshold` and the keys `min_speech_ratio` and `window_seconds` are in `ovos-vad-plugin-silero` 0.1.5a1 and later. The stable release 0.1.0 does not have them. Install the prereleases with `pip install -U --pre ovos-dinkum-listener` and `pip install -U --pre ovos-vad-plugin-silero`.

    The `mycroft.conf` of `ovos-config` 2.1.4a2 and later sets the verifier's `threshold` to `0.1` and disables the verifier, because it turns on the listener's pre-wake VAD gate (`vad_pre_wake_enabled`), which does the same job. With `ovos-config` 2.1.1, which has no `ww_verifiers` entry, a listener that loads verifiers runs this verifier when the plugin is installed.

    To use the verifier, set `enabled` to `true`. Turn off the pre-wake gate too, because the two do the same job:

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

    The verifier also reads these keys:

    - `min_speech_ratio` (default `0.15`): the share of speech frames that one window must hold.
    - `window_seconds` (default `1.0`): the length of that window.
    - `model`: the path of a custom ONNX model.

See [Wake-word Verifiers](ww-verifier.md).

---

---
**Read next:** [Wake-word Plugins](wake-word-plugins.md)
**Related:** [Microphone Plugins](mic-plugins.md) · [STT Plugins](stt-plugins.md) · [Choosing Plugins](choosing-plugins.md) · [OVOS Just Got a Noise Filter (Pre-Wake VAD)](https://blog.openvoiceos.org/posts/2025-11-06-prewake-vad)
