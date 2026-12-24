# Microphone Plugins in OVOS

<!-- agent-hint
covers: the microphone plugins, and how to install, select and configure one
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/microphone.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-utils:ovos_utils/file_utils.py, OpenVoiceOS/ovos-microphone-plugin-alsa:ovos_microphone_plugin_alsa/__init__.py, OpenVoiceOS/ovos-microphone-plugin-pyaudio:ovos_microphone_plugin_pyaudio/__init__.py, OpenVoiceOS/ovos-microphone-plugin-sounddevice:ovos_microphone_plugin_sounddevice/__init__.py, OpenVoiceOS/ovos-microphone-plugin-files:ovos_microphone_plugin_files/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: mic-plugin-development.md
-->

!!! abstract "In a nutshell"
    A microphone plugin is the part that listens. It grabs the sound coming in from your device's microphone and hands it to the rest of the assistant so it can hear you. Different devices and setups need different ways of capturing that sound, so these plugins let you switch the "ears" without changing anything else. Think of it like choosing which microphone to plug into a recorder. See the [Glossary](glossary.md) for unfamiliar terms.

Microphone plugins in Open Voice OS (OVOS) are responsible for capturing audio input and feeding the raw PCM stream to the listener. They let you swap audio backends and platforms without touching the rest of the voice stack.

The [listener](speech-service.md) ([ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener)) loads the microphone plugin through [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager). To test the hardware, see [Prove the microphone and speaker work](troubleshooting.md#prove-the-microphone-and-speaker-work).

> The audio-capture mechanism is **deployer-defined** and sits outside the formal audio-input service contract. The listener consumes whatever a microphone plugin produces. See the [OVOS-AUDIO-IN-1](https://github.com/OpenVoiceOS/architecture/blob/dev/audio-in.md) specification for how captured audio enters the utterance lifecycle.

## Usage Guide

To use a microphone plugin in OVOS:

- On Debian and Ubuntu, install the system packages for the plugin first. The ALSA and PyAudio dependencies build from source, so they need a C compiler and the Python headers.

| Plugin | System packages |
|--------|-----------------|
| `ovos-microphone-plugin-alsa` | `build-essential python3-dev libasound2-dev` |
| `ovos-microphone-plugin-pyaudio` | `build-essential python3-dev portaudio19-dev` |
| `ovos-microphone-plugin-sounddevice` | `libportaudio2` |

- Install the desired plugin with `pip`:

```bash
pip install ovos-microphone-plugin-<name>

```

- Edit your user configuration file, `~/.config/mycroft/mycroft.conf`, to select the plugin:

```jsonc
{
 "listener": {
   "microphone": {
     "module": "ovos-microphone-plugin-alsa"  // or another plugin
   }
 }
}

```

- Restart OVOS to apply the new microphone plugin configuration.

The default plugin is `ovos-microphone-plugin-alsa`. If OVOS cannot import or create it, OVOS tries `ovos-microphone-plugin-sounddevice`, when that plugin is installed. The `fallback_module` key in the settings block of a plugin names the next plugin. A fallback occurs, for example, when the block has an unknown key. The listener log then contains `Attempting to load fallback plugin instead`. A device that does not open does not cause a fallback.

The default configuration also names `ovos-microphone-plugin-pyaudio` as the fallback of `ovos-microphone-plugin-sounddevice`. The stable release of `ovos-plugin-manager` uses this fallback only when `listener.microphone` has an `ovos-microphone-plugin-pyaudio` block. An empty block, `{}`, is sufficient.

!!! warning "Alpha channel only"
    A prerelease `ovos-plugin-manager` uses the `ovos-microphone-plugin-pyaudio` fallback without that block.

## Supported Microphone Plugins

| Plugin | Description | OS Compatibility | Maturity |
|--------|-------------|------------------|----------|
| [ovos-microphone-plugin-alsa](https://github.com/OpenVoiceOS/ovos-microphone-plugin-alsa) | Based on [pyalsaaudio](http://larsimmisch.github.io/pyalsaaudio). Offers low-latency and high performance on ALSA-compatible devices. | Linux | Stable |
| [ovos-microphone-plugin-pyaudio](https://github.com/OpenVoiceOS/ovos-microphone-plugin-pyaudio) | Uses the [PyAudio](https://people.csail.mit.edu/hubert/pyaudio/) PortAudio bindings directly (no `speech_recognition` dependency). Good cross-platform general-purpose plugin. | Linux, macOS, Windows | Beta |
| [ovos-microphone-plugin-sounddevice](https://github.com/OpenVoiceOS/ovos-microphone-plugin-sounddevice) | Built on [python-sounddevice](https://github.com/spatialaudio/python-sounddevice). Offers cross-platform support. | Linux, macOS, Windows | Stable |
| [ovos-microphone-plugin-files](https://github.com/OpenVoiceOS/ovos-microphone-plugin-files) | Uses audio files as input instead of a live microphone. Ideal for testing and debugging. | Linux | Stable |

--8<-- "snippets/maturity-disclaimer.md"

!!! warning "Alpha channel only"
    `ovos-microphone-plugin-pyaudio` has no stable release. Install it with `pip install -U --pre ovos-microphone-plugin-pyaudio`.

!!! tip "Writing your own microphone plugin"
    Building a plugin for a new audio backend instead of using one from the table? The
    `Microphone` interface, a full walkthrough, and standalone usage patterns live on the
    [Microphone Plugin Development](mic-plugin-development.md) page.

## Configuration Notes

Most plugins in the table above need no extra configuration beyond `module`. When you do
need to override something — for example pinning a specific input device on
`ovos-microphone-plugin-sounddevice` — the plugin's settings go in a nested block keyed by
the plugin name (omit the block entirely when you have nothing to override):

### ovos-microphone-plugin-alsa

| Key | Default | Meaning |
|-----|---------|---------|
| `device` | `"default"` | ALSA PCM name. `arecord -L` lists the names. |
| `multiplier` | `1.0` | Gain that the plugin applies to the audio. |
| `period_size` | `1024` | Frames in each ALSA period. |
| `timeout` | `5.0` | Seconds to wait for an audio chunk. |
| `audio_retries` | `0` | Number of retries when the device does not open or a read fails. |
| `audio_retry_delay` | `0.0` | Seconds to wait after a failure. |

```json
{
  "listener": {
    "microphone": {
      "module": "ovos-microphone-plugin-alsa",
      "ovos-microphone-plugin-alsa": {"device": "plughw:1,0"}
    }
  }
}
```

### ovos-microphone-plugin-sounddevice

`device` is a regular expression that the plugin compares with the device names. The stable release matches the expression from the start of the name, so start it with `.*` to match text inside the name. The stable release does not accept a plain name that contains special characters such as `(` and `)`. Use a part of the name without them, as in the example. When no name matches, the plugin uses the default device.

```json
{
  "listener": {
    "microphone": {
      "module": "ovos-microphone-plugin-sounddevice",
      "ovos-microphone-plugin-sounddevice": {"device": ".*hw:1,0"}
    }
  }
}

```

### ovos-microphone-plugin-files

The plugin watches a folder and sends the audio of each file in it to the listener. The default folder is `~/file_microphone`. The plugin works on Linux only. It reads a file after a file-closed event, which only Linux reports.

- Create the folder before the listener starts. The plugin does not create it.
- Copy or write a WAV file into the folder. Do not move a file into it. The plugin reads a file only after a program writes to it and closes it.
- The plugin **deletes** each file after it reads it. Set `autodelete` to `false` to keep the files.
- Use 16 kHz, 16-bit, mono WAV files. The plugin does not resample.
- To use a different folder, set `files_folder` to an absolute path. The plugin does not expand `~` in this value.

```json
{
  "listener": {
    "microphone": {
      "module": "ovos-microphone-plugin-files",
      "ovos-microphone-plugin-files": {
        "files_folder": "/home/ovos/file_microphone",
        "autodelete": false
      }
    }
  }
}
```

---
**Read next:** [VAD Plugins](vad-plugins.md)
**Related:** [Microphone Plugin Development](mic-plugin-development.md) · [Choosing Plugins](choosing-plugins.md) · [Wake-word Plugins](wake-word-plugins.md) · [STT Plugins](stt-plugins.md)