# Writing a Wake-word Plugin

<!-- agent-hint
covers: writing a wake-word plugin
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/hotwords.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/wakewords.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/config.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/hotwords.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/wake-word-plugin-development.md
see: wake-word-plugins.md
-->

!!! abstract "In a nutshell"
    A tutorial for building your own wake-word plugin: the `HotWordEngine` base class, its key methods, the entry point that makes a plugin installable, and how to test it. Looking for a plugin to use instead of writing one? Go to [Wake-word Plugins](wake-word-plugins.md).


All wake-word plugins inherit from the `HotWordEngine` base class provided by
[`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager).

### The HotWordEngine Interface

This is the core of the base class shipped in `ovos_plugin_manager.templates.hotwords`
(the real class also carries a `runtime_requirements` classproperty and a `shutdown()`
compatibility wrapper for `stop()`):

```python
class HotWordEngine:
    def __init__(self, key_phrase: str, config: Optional[Dict[str, Any]] = None):
        self.key_phrase = str(key_phrase).lower()
        self.config = config or Configuration().get("hotwords", {}).get(self.key_phrase, {})

    @abc.abstractmethod
    def found_wake_word(self) -> bool:
        """Check if wake word has been found, and reset internal tracking state."""
        raise NotImplementedError()

    def reset(self):
        """Reset the WW engine to prepare for a new detection (optional)."""

    @abc.abstractmethod
    def update(self, chunk: bytes):
        """Update the hotword engine with new audio data."""
        raise NotImplementedError()

    def stop(self):
        """Perform any actions needed to shut down the wake word engine (optional)."""

```

`self.config` is the plugin's own sub-dict from `hotwords.<key phrase>` in `mycroft.conf` (the lowercased wake-word phrase, for example `hey_mycroft`),
already resolved by the base `__init__` when a subclass doesn't pass its own `config`.

### Key Methods

- **`found_wake_word()`**: Required (abstract). Returns whether the wake word has been
  detected, and resets any internal tracking of the wake-word state. It takes no audio
  argument: the audio reaches the plugin only through `update(chunk)`.
- **`update(chunk)`**: Required (abstract). Processes one raw PCM audio chunk (16 kHz,
  16-bit, mono; see [the microphone interface](mic-plugin-development.md#the-microphone-interface)
  for the audio-format contract) and updates the engine's internal
  trigger state.
  The listener calls `update` once for each audio chunk while it waits for this type of
  wake word. A plain wake word gets fewer chunks in continuous listening mode, and in hybrid
  listening mode after a command: there the listener calls `update` only on the chunks in
  which the VAD plugin detects no speech. If the [pre-wake VAD gate](ww-verifier.md#pre-wake-vad)
  (`listener.vad_pre_wake_enabled`) is on, the listener does not call `update` on a
  listen word or a plain wake word while the gate is closed. The gate opens when the VAD
  plugin detects speech. Outside continuous listening mode, it closes again if no wake
  word follows within 5 seconds. The gate does not apply in sleep mode. So do not rely
  on a continuous stream of chunks. The call runs on the thread of the listener voice
  loop, which also reads the chunks from the microphone plugin. So `update` must return
  in much less time than one chunk lasts. For slow inference, put the chunk in a queue
  in `update`. Run the model on a background thread, and let that thread set the
  detection flag that `found_wake_word()` reads. A
  [streaming STT plugin's `stream_data()`](stt-plugin-development.md#chunk-semantics)
  has the same time limit.
- **`reset()`**: Optional. Resets internal state to prepare for a new detection. The base
  implementation is a no-op.
- **`stop()`**: Optional. Shuts down the plugin: unloading data, halting external
  processes. The base implementation is a no-op, so an override does not need to call
  `super().stop()`.

Python does not enforce the two abstract methods, because `HotWordEngine` does not use
`ABCMeta`. You can construct a subclass that omits one of them. The listener then writes
an error to its log when it calls the missing method.

### 1. A minimal working plugin

Project layout:

```
ovos-ww-plugin-mymodel/
├── pyproject.toml
└── ovos_ww_plugin_mymodel/
    └── __init__.py
```

`ovos_ww_plugin_mymodel/__init__.py`. The `MyWW` class is a stand-in detector that
triggers on a loud sound. Replace it with your engine.

```python
from array import array
from threading import Event

from ovos_plugin_manager.templates.hotwords import HotWordEngine


class MyWW:
    """Stand-in detector: it triggers on a loud sound."""

    def __init__(self, key_phrase, sensitivity=0.5):
        self.key_phrase = key_phrase
        self.sensitivity = sensitivity

    def found_it(self, chunk: bytes) -> bool:
        samples = array("h", chunk)  # 16-bit PCM
        peak = max(map(abs, samples), default=0) / 32768
        return peak > 1.0 - self.sensitivity

    def bye(self):
        """Release the resources of the engine."""


class MyWWPlugin(HotWordEngine):
    def __init__(self, key_phrase="hey_mycroft", config=None):
        super().__init__(key_phrase, config)
        # self.config is the plugin's own sub-dict from `hotwords.<name>` in
        # mycroft.conf — read your plugin-specific settings out of it here
        sensitivity = self.config.get("sensitivity", 0.5)
        self.detection = Event()
        self.engine = MyWW(self.key_phrase, sensitivity=sensitivity)

    def found_wake_word(self):
        # inference happens via the self.update method
        detected = self.detection.is_set()
        if detected:
            self.detection.clear()
        return detected

    def update(self, chunk):
        if self.engine.found_it(chunk):
            self.detection.set()

    def stop(self):
        self.engine.bye()


# configurations for UIs, keyed by language code
MyWWConfig = {
    "en-US": [{"module": "ovos-ww-plugin-mymodel",
               "sensitivity": 0.5,
               "display_name": "MyWW",
               "priority": 70}]
}

```

### 2. Registration

`pyproject.toml`. The entry-point name (left of `=`) is the string users put in the
`hotwords.<key phrase>.module` key of `mycroft.conf`:

```toml
[project]
name = "ovos-ww-plugin-mymodel"
version = "0.1.0"
dependencies = ["ovos-plugin-manager"]

[project.entry-points."opm.wake_word"]
ovos-ww-plugin-mymodel = "ovos_ww_plugin_mymodel:MyWWPlugin"

[project.entry-points."opm.wake_word.config"]
"ovos-ww-plugin-mymodel.config" = "ovos_ww_plugin_mymodel:MyWWConfig"

```

> **Entry point group**: `ovos-plugin-manager` also reads the
> `mycroft.plugin.wake_word` group. Register a plugin under `opm.wake_word`.

To enable the plugin in the listener, add a block to `mycroft.conf`:

```jsonc
{
  "listener": {"wake_word": "hey_computer"},
  "hotwords": {
    "hey_computer": {
      "module": "ovos-ww-plugin-mymodel",
      "sensitivity": 0.5,
      "listen": true
    }
  }
}
```

- Write the block name with underscores. The listener does not load a block name that
  contains spaces.
- The listener passes the block name as `key_phrase` (here `hey_computer`) and the whole
  block as `config`.
- A block with no `active` key is enabled only if it is the main wake word or the stand-up
  word. Any other block needs `"active": true`.
- `listener.wake_word` names the main wake word. A detection of that word starts speech
  recognition. Any other block needs `"listen": true` to do that.
- A block can have a `fallback_ww` key. If the plugin fails to load, the factory loads
  the block that the key names.

!!! warning "Alpha channel only"
    In `ovos-dinkum-listener` 0.11.0a1 and later (`pip install -U --pre ovos-dinkum-listener`),
    a block with no `active` key is also enabled if it is the stop word
    (`listener.stop_word`, default `stop_recording`).

For the other keys that the listener reads, see
[Wake-word entry types and keys](wake-word-plugins.md#wake-word-entry-types-and-keys).

### 3. Test it without OVOS

`HotWordEngine` is a plain class with no messagebus connection, so a unit test needs no
running OVOS stack:

```python
from ovos_ww_plugin_mymodel import MyWWPlugin

ww = MyWWPlugin(key_phrase="hey_mycroft", config={"sensitivity": 0.5})
silence_chunk = b"\x00" * 4096
ww.update(silence_chunk)
assert ww.found_wake_word() is False
```

### 4. Verify discovery

After `pip install -e .`:

```python
from ovos_plugin_manager.wakewords import find_wake_word_plugins

print(find_wake_word_plugins())
# {'ovos-ww-plugin-mymodel': <class '...MyWWPlugin'>}
```

`load_wake_word_plugin(name)` returns the same uninstantiated class for one plugin name.
You construct it yourself with a `key_phrase` and config dict.

### 5. Checklist before you publish

1. The class subclasses `HotWordEngine` and implements `found_wake_word() -> bool` and
   `update(chunk)`.
2. `__init__` accepts `key_phrase` and `config=None`, and calls
   `super().__init__(key_phrase, config)` (or otherwise sets `self.key_phrase` and
   `self.config`).
3. `found_wake_word()` takes no arguments and resets its own detection state before
   returning.
4. `update(chunk)` returns promptly; slow inference runs on a background thread.
5. The entry-point group in `pyproject.toml` is `opm.wake_word`, with a matching
   `opm.wake_word.config` entry once the plugin has settings worth advertising in UIs.
6. Unit tests exercise `update`/`found_wake_word` directly, with no OVOS services
   running.
7. `find_wake_word_plugins()` discovers the installed plugin under the expected name.


---
**Read next:** [Wake-word Plugins](wake-word-plugins.md)
**Related:** [Wake-word Verifiers](ww-verifier.md) · [Writing an STT Plugin](stt-plugin-development.md) · [Microphone Plugin Development](mic-plugin-development.md) · [Plugin Manager](plugin-manager.md)
