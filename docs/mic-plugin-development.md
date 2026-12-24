# Microphone Plugin Development

<!-- agent-hint
covers: writing a microphone plugin
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/microphone.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/microphone.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/config.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/mic-plugin-development.md
see: mic-plugins.md
-->

!!! abstract "In a nutshell"
    A tutorial for building your own microphone plugin: the `Microphone` base class, the entry point that makes a plugin installable, and how to test and use it standalone. Looking for a plugin to use instead of writing one? Go to [Microphone Plugins](mic-plugins.md).

## Technical Explanation

OVOS uses a plugin architecture to decouple the audio input system from the rest of the voice stack. Microphone plugins implement a common interface, making it easy to swap between different audio sources or backends without changing application code.

### The Microphone Interface

All microphone plugins inherit from the `Microphone` dataclass found in `ovos_plugin_manager.templates.microphone`, part of [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager).

```python
@dataclass
class Microphone:
    sample_rate: int = 16000
    sample_width: int = 2
    sample_channels: int = 1
    chunk_size: int = 4096

    @property
    def frames_per_chunk(self) -> int:
        return self.chunk_size // (self.sample_width * self.sample_channels)

    @property
    def seconds_per_chunk(self) -> float:
        return self.frames_per_chunk / self.sample_rate

    @abc.abstractmethod
    def start(self):
        """Initialize the microphone and start recording."""
        raise NotImplementedError()

    @abc.abstractmethod
    def read_chunk(self) -> Optional[bytes]:
        """Read a single chunk of audio data from the microphone."""
        raise NotImplementedError()

    @abc.abstractmethod
    def stop(self):
        """Stop recording and release any resources."""
        raise NotImplementedError()

```

`read_chunk` returns raw little-endian PCM bytes of `chunk_size` length. The default
format (16 kHz, 16-bit, mono) is what the [listener](speech-service.md)
([ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener)) expects downstream.

## Creating Your Own Plugin

To create a new microphone plugin, subclass the `Microphone` dataclass and implement its
three abstract methods: `start()`, `read_chunk() -> Optional[bytes]`, and `stop()`.

Python does not enforce these abstract methods, because `Microphone` is not an `abc.ABC` class.
You can instantiate a subclass that lacks one of them. A call to the missing method raises
`NotImplementedError`.

### 1. A minimal working plugin

Project layout:

```
ovos-microphone-plugin-mydevice/
├── pyproject.toml
└── ovos_microphone_plugin_mydevice/
    └── __init__.py
```

`ovos_microphone_plugin_mydevice/__init__.py`:

```python
from dataclasses import dataclass, field
from typing import Any, Optional

from ovos_plugin_manager.templates.microphone import Microphone


@dataclass
class MyCustomMic(Microphone):
    device: str = "default"  # a setting of this plugin
    stream: Any = field(default=None, init=False, repr=False)  # the open device

    def start(self):
        # Open your audio device here
        self.stream = open_my_device(self.device)

    def read_chunk(self) -> Optional[bytes]:
        # Block until chunk_size bytes of raw PCM are available
        return self.stream.read(self.chunk_size)

    def stop(self):
        # Close the device
        if self.stream:
            self.stream.close()

```

`open_my_device` stands for the call of your audio library.

### 2. Registration

`pyproject.toml`. The entry point is what makes it a plugin. The group must be
`opm.microphone`, and the entry-point name (left of `=`) is the string users put in their
[`mycroft.conf`](config.md):

```toml
[project]
name = "ovos-microphone-plugin-mydevice"
version = "0.1.0"
dependencies = ["ovos-plugin-manager"]

[project.entry-points."opm.microphone"]
ovos-microphone-plugin-mydevice = "ovos_microphone_plugin_mydevice:MyCustomMic"

```

There is a parallel `opm.microphone.config` group for a dict of config metadata used by
installers and GUIs. It is optional. Add it once the plugin has settings worth
advertising. The entry-point name must be the plugin name followed by `.config`. The value
is a dict in your module:

```toml
[project.entry-points."opm.microphone.config"]
"ovos-microphone-plugin-mydevice.config" = "ovos_microphone_plugin_mydevice:MyMicConfig"
```

> 💡 `ovos-plugin-manager` accepts the legacy alias `ovos.plugin.microphone`. Register a plugin under `opm.microphone`.

The user selects the plugin with `listener.microphone.module`. The block with the plugin name
holds the settings of the plugin:

```json
{
  "listener": {
    "microphone": {
      "module": "ovos-microphone-plugin-mydevice",
      "ovos-microphone-plugin-mydevice": {
        "device": "hw:1,0",
        "fallback_module": "ovos-microphone-plugin-alsa"
      },
      "ovos-microphone-plugin-alsa": {}
    }
  }
}
```

`OVOSMicrophoneFactory.create()` passes each key of the plugin block, except
`fallback_module`, to the constructor as a keyword argument. Thus each key must be a parameter
of the class, and a `@dataclass` field gives you that parameter. A key that the class does not
accept raises `TypeError`, and the plugin does not load.

`fallback_module` names the module to try when this one does not load. Give the fallback
module its own block, which can be empty. `ovos-plugin-manager` 2.2.0 tries the fallback only
when that block exists.

### 3. Test it without OVOS

`Microphone` is a plain dataclass with no messagebus connection, so a unit test needs no
running OVOS stack:

```python
from ovos_microphone_plugin_mydevice import MyCustomMic

mic = MyCustomMic()
mic.start()
try:
    chunk = mic.read_chunk()
    assert chunk is None or len(chunk) == mic.chunk_size
finally:
    mic.stop()
```

### 4. Verify discovery

After `pip install -e .`:

```python
from ovos_plugin_manager.microphone import find_microphone_plugins

print(find_microphone_plugins())
# {'ovos-microphone-plugin-mydevice': <class '...MyCustomMic'>}
```

`load_microphone_plugin(name)` returns the same uninstantiated class for one plugin name, or
`None` when no plugin has that name. Pass the settings as keyword arguments:
`load_microphone_plugin(name)(**settings)`. `OVOSMicrophoneFactory.create()` does this from
the `listener.microphone` configuration.

### 5. Checklist before you publish

1. The class subclasses `Microphone` and implements `start`, `read_chunk`, and `stop`.
2. `read_chunk` blocks until a chunk is ready and returns raw little-endian PCM bytes of
   `chunk_size` length. It returns `None` only after a timeout or a device error. The listener
   calls `read_chunk` again immediately after `None`, so a `None` without a wait keeps the CPU
   busy.
3. The entry-point group in `pyproject.toml` is `opm.microphone`.
4. Unit tests exercise `start`/`read_chunk`/`stop` directly, with no OVOS services running.
5. `find_microphone_plugins()` discovers the installed plugin under the expected name.

## Standalone Usage

You can use microphone plugins independently of the full OVOS stack:

```python
from ovos_plugin_manager.microphone import find_microphone_plugins

# Find and load the plugin
plugins = find_microphone_plugins()
mic_class = plugins.get("ovos-microphone-plugin-alsa")
if mic_class is None:
    raise RuntimeError("ovos-microphone-plugin-alsa is not installed")
mic = mic_class()

mic.start()
try:
    while True:
        chunk = mic.read_chunk()
        if chunk:
            # Process your audio data here
            print(f"Captured {len(chunk)} bytes")
finally:
    mic.stop()

```

## Tips & Caveats

- **Performance**: For best results on Linux, the ALSA plugin typically provides the lowest latency.


- **Cross-platform development**: Use the `sounddevice` plugin when developing on non-Linux systems. The `files` plugin works on Linux only.


- **Testing**: The `files` plugin is ideal for automated testing environments where live input isn't available.


---
**Read next:** [Microphone Plugins](mic-plugins.md)
**Related:** [Wake-word Plugin Development](wake-word-plugin-development.md) · [Writing an STT Plugin](stt-plugin-development.md) · [Plugin Manager](plugin-manager.md)
