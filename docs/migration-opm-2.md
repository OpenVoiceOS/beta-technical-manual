# Migrating Wake-word Plugins to the Split HotWordEngine Contract

<!-- agent-hint
covers: the HotWordEngine change in ovos-plugin-manager 1.0.0 and how each listener calls a wake-word plugin
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/hotwords.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/wakewords.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/hotwords.py, OpenVoiceOS/ovos-simple-listener:ovos_simple_listener/__init__.py, OpenVoiceOS/mycroft-classic-listener:mycroft_classic_listener/listener.py, OpenVoiceOS/mycroft-classic-listener:mycroft_classic_listener/mic.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/migration-opm-2.md
see: wake-word-plugin-development.md
-->

!!! abstract "In a nutshell"
    Wake-word plugin maintainers are affected.
    [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager)
    `1.0.0` removed the audio argument of `found_wake_word()`. A plugin gets
    audio through `update(chunk)`. Implement both methods.

### Wake-word plugin `found_wake_word()` signature change

Before `1.0.0`, `HotWordEngine` had `update(chunk)` and
`found_wake_word(frame_data)`, and it marked `frame_data` as deprecated. From
`ovos-plugin-manager` `1.0.0` (commit `ce1c97b`), `found_wake_word()` takes no
argument. The base `update()` raises `NotImplementedError` instead of doing
nothing. Each plugin must implement both methods.

The base constructor changed in the same release. It takes only
`(key_phrase, config=None)`, and `key_phrase` has no default:

- Do not pass `lang` to `super().__init__()`. It raises `TypeError` and the
  plugin does not load. OVOS then tries the `fallback_ww` of that wake word, if
  one is set.
- The base class does not set `self.lang`, `self.listener_config`,
  `self.num_phonemes` or `self.expected_duration`. Read what you need from
  `self.config` or from `Configuration()`.

```python
# before opm 1.0.0
class MyWakeWordPlugin(HotWordEngine):
    def found_wake_word(self, audio_data) -> bool:
        ...

# opm 1.0.0 and later
class MyWakeWordPlugin(HotWordEngine):
    def update(self, chunk: bytes) -> None:
        ...  # feed audio incrementally
    def found_wake_word(self) -> bool:
        ...  # poll with no arguments
```

An old plugin still loads if its constructor is compatible, but it fails at run
time. Without its own `update()`, it raises `NotImplementedError`. With a
`found_wake_word()` that requires the audio argument, a zero-argument call raises
`TypeError`.

| Listener | What you see |
|---|---|
| `ovos-dinkum-listener` | The error is logged. The wake word never fires. |
| `ovos-simple-listener` | The wake word never fires. The error shows only at `DEBUG` log level. |
| `mycroft-classic-listener` | The exception is logged and the microphone thread stops. |

The listener services call the zero-argument form from these versions. The same
commits raise the minimum `ovos-plugin-manager` version to `1.0.2` for
`ovos-dinkum-listener` and to `2.1.1` for the other two:

| Listener | Commit | First stable release on PyPI |
|---|---|---|
| [`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener) | `b2322ee` | `0.4.1` |
| [`ovos-simple-listener`](https://github.com/OpenVoiceOS/ovos-simple-listener) | `34e2219` | `0.1.0` |
| [`mycroft-classic-listener`](https://github.com/OpenVoiceOS/mycroft-classic-listener) (main wake word only) | `19d9961` | none, see below |

!!! warning "Alpha channel only"
    On PyPI, only prereleases of `mycroft-classic-listener` (`0.1.1a4` and later)
    call the zero-argument form. The latest stable release there, `0.1.0`, requires
    `ovos-plugin-manager<1.0.0` and passes the audio to `found_wake_word()`.

!!! warning "Stand-up word in mycroft-classic-listener"
    `mycroft-classic-listener` calls the engine for `listener.stand_up_word` (the
    word that ends sleep mode) with one argument, the recorded audio. It does not
    call `update()` on that engine. A plugin with only the zero-argument form
    raises `TypeError` there, and the thread that handles recorded audio stops. An
    optional argument prevents this `TypeError`:

    ```python
    def found_wake_word(self, frame_data=None) -> bool:
        if frame_data is not None:
            self.update(frame_data)
        ...
    ```

    The optional argument does not make the stand-up word usable on this listener.
    After a detection, the listener leaves sleep mode and then reads an attribute
    that does not exist (`self.metrics`). The `AttributeError` stops the same
    thread, and recorded audio is not handled until the listener restarts.

Lifecycle:

| Change | Active | Deprecated but functional | Dropped |
|---|---|---|---|
| `found_wake_word(audio_data)` one-arg form | before opm `1.0.0` | before opm `1.0.0` (the base class marks the argument as deprecated) | opm `1.0.0` (`ce1c97b`) · caller side in `b2322ee` / `34e2219` / `19d9961` |

---
**Read next:** [Updating From Older OVOS](updating-from-older-ovos.md)
**Related:** [Writing a Wake-word Plugin](wake-word-plugin-development.md) · [Wake-word Plugins](wake-word-plugins.md) · [Listener Service](speech-service.md) · [For Plugin Maintainers](updating-plugins.md) · [Version-Compatible Skills & Plugins](version-compat-guide.md)
