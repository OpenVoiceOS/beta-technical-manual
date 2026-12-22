# Writing a Media Playback Backend Plugin

<!-- agent-hint
covers: writing a media playback backend plugin
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/media.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/ocp.py, OpenVoiceOS/ovos-media:ovos_media/media_backends/base.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/media-plugin-development.md
see: media-plugins.md
-->

!!! abstract "In a nutshell"
    Write an [`ovos-media`](ovos-media.md) playback backend:
    which base class to subclass, what each method contract expects, how to register the
    entry point, and how to test the result. The guide covers the `opm.media.*` family only. The
    old audio service (`mycroft.plugin.audioservice`) is a separate, deprecated interface.
    See [OCP Audio Plugin](ocp-audio-plugin.md) if you must target it. Looking for
    a plugin to use instead of writing one? Go to [Media Plugins](media-plugins.md).

A media backend plays **one track at a time**. OCP owns the playlist. Your plugin only
starts, stops, pauses, resumes, and reports position/length for whatever URI it was just
handed. All three families subclass `ovos_plugin_manager.templates.media.MediaBackend`
through a media-type-specific parent. The parent selects the entry-point group, and the
`Remote*` variants add only `is_remote = True`:

| Your plugin plays... | Base class | Group | `.config` group |
|---|---|---|---|
| audio only | `AudioPlayerBackend` | `opm.media.audio` | `opm.media.audio.config` |
| video | `VideoPlayerBackend` | `opm.media.video` | `opm.media.video.config` |
| a webview/webpage | `WebPlayerBackend` | `opm.media.web` | `opm.media.web.config` |

If your backend is a remote service that should only be tried after local backends fail
(a Chromecast, a Mopidy server), subclass the matching `Remote*PlayerBackend` instead
(`RemoteAudioPlayerBackend`, `RemoteVideoPlayerBackend`, `RemoteWebPlayerBackend`). They
add no new methods. They only change load order.

## Abstract methods

```python
from ovos_plugin_manager.templates.media import AudioPlayerBackend

class MyPlayer(AudioPlayerBackend):

    def __init__(self, config=None, bus=None):
        super().__init__(config, bus)
        self.supports_mime_hints = False  # set True if play() can use a mime type hint

    def supported_uris(self) -> list:
        """List of supported uri schemes, e.g. ['file', 'http', 'https']."""

    def load_track(self, uri: str, metadata: dict = None) -> bool:
        """Store the uri for play(). Return True if the track loaded."""

    def play(self):
        """Start playback of the uri that load_track() stored."""

    def _stop(self) -> bool:
        """Stop playback. Return True if playback was stopped, else False."""

    def pause(self):
        """Pause playback; resume() must continue from this exact position."""

    def resume(self):
        """Resume playback after pause()."""
```

These six methods are abstract in `MediaBackend`
(`ovos_plugin_manager/templates/media.py`). Implement `_stop()`, not `stop()`: the
concrete `stop()` records that a stop was requested and then calls `_stop()`.

The base class gives defaults for the other methods. Override them when the engine
supports them:

| Method | Default |
|---|---|
| `lower_volume()`, `restore_volume()` | do nothing |
| `get_track_length()` | `None` (unknown); otherwise the duration in milliseconds |
| `get_track_position()` | `None` (unknown); otherwise the position in milliseconds |
| `set_track_position(milliseconds)` | logs a warning and ignores the seek |

`load_track()` stores the track and returns `True` or `False`. It reports nothing: the
ovos-media daemon changes the media state when `load_track()` returns `True`. The daemon
calls `play()`, `pause()`, `resume()` and `stop()`, and it owns the
`ovos.common_play.*` bus messages. A backend must not emit them. A backend tells the
daemon what happened with `self.report(PlaybackEvent.X)`, where `PlaybackEvent` has the
values `TRACK_START`, `PAUSED`, `RESUMED`, `STOPPED`, `END_OF_MEDIA` and `ERROR`.

Two constructor arguments matter: `config` (your plugin's settings dict) and `bus` (the
`MessageBusClient` OCP passes in). `bus` falls back to a `FakeBus()` when unset, which is
what makes the plugin importable and testable outside a running OVOS stack.

---

## Minimal complete example

**Project layout:**

```
ovos-media-plugin-noop/
├── pyproject.toml
└── ovos_media_plugin_noop/
    └── __init__.py
```

**`ovos_media_plugin_noop/__init__.py`**: an audio backend wrapping a hypothetical
`myplayer` library with `play(uri)`, `stop()`, `pause()`, `resume()`, `position_ms()`,
`seek(ms)`, `duration_ms()`, and `set_volume(percent)`:

```python
from ovos_plugin_manager.templates.media import AudioPlayerBackend


class NoopAudioService(AudioPlayerBackend):

    def __init__(self, config=None, bus=None):
        super().__init__(config, bus)
        self._volume = 100
        self._uri = None
        self._player = None  # created in play()

    def supported_uris(self) -> list:
        return ["file", "http", "https"]

    def load_track(self, uri: str, metadata: dict = None) -> bool:
        self._uri = uri
        return True

    def play(self):
        import myplayer
        self._player = myplayer.Player()
        self._player.play(self._uri)

    def _stop(self) -> bool:
        if self._player:
            self._player.stop()
            self._player = None
            return True
        return False

    def pause(self):
        if self._player:
            self._player.pause()

    def resume(self):
        if self._player:
            self._player.resume()

    def lower_volume(self):
        if self._player:
            self._player.set_volume(int(self._volume * 0.3))

    def restore_volume(self):
        if self._player:
            self._player.set_volume(self._volume)

    def get_track_length(self):
        return self._player.duration_ms() if self._player else None

    def get_track_position(self):
        return self._player.position_ms() if self._player else None

    def set_track_position(self, milliseconds):
        if self._player:
            self._player.seek(milliseconds)
```

**`pyproject.toml`**. The entry-point group must match the base class:

```toml
[project]
name = "ovos-media-plugin-noop"
version = "0.1.0"
dependencies = ["ovos-plugin-manager"]

[project.entry-points."opm.media.audio"]
ovos-media-plugin-noop = "ovos_media_plugin_noop:NoopAudioService"
```

`opm.media.audio.config` (or `.video`/`.web`) is the parallel, optional group where a
plugin registers a dict of config metadata for installers and GUIs. Add it once the
plugin has settings worth advertising.

---

## Unit-testing without OVOS

The base class defaults `bus` to a `FakeBus()`, so a backend is testable with no
messagebus and no running OVOS stack:

```python
from ovos_media_plugin_noop import NoopAudioService

backend = NoopAudioService()
assert "https" in backend.supported_uris()
assert backend.load_track("https://example.com/track.mp3")
assert backend._uri == "https://example.com/track.mp3"
```

## Verify discovery

After `pip install -e .`:

```python
from ovos_plugin_manager.ocp import find_ocp_audio_plugins
print(find_ocp_audio_plugins())
# {'ovos-media-plugin-noop': <class 'ovos_media_plugin_noop.NoopAudioService'>}
```

`find_ocp_video_plugins()` and `find_ocp_web_plugins()` are the matching lookups for the
other two groups (all three live in `ovos_plugin_manager.ocp`).

## Publish checklist

1. The class subclasses `AudioPlayerBackend`, `VideoPlayerBackend`, or
   `WebPlayerBackend` (or their `Remote*` variant) and implements the six abstract
   methods: `supported_uris`, `load_track`, `play`, `_stop`, `pause`, `resume`.
   `MediaBackend` uses `ABCMeta`, so a missing one is a `TypeError` the first time the
   plugin is instantiated.
2. The entry-point group in `pyproject.toml` matches that base class
   (`opm.media.audio` / `.video` / `.web`).
3. `__init__` accepts `config=None, bus=None` and works with an empty config and a
   `FakeBus()`.
4. `load_track()` stores the URI, and `play()` reads it from there. Do not require
   callers to pass the URI again.
5. Unit tests exercise the backend directly, with no OVOS services running.
6. `find_ocp_audio_plugins()` (or the `_video`/`_web` equivalent) discovers the
   installed plugin under the expected name.
7. If shipping a dual old-audio-service entry point too, keep the `opm.media.*` class
   and the `mycroft.plugin.audioservice` class separate. They are different contracts,
   not the same class registered twice.

---
**Read next:** [Media Plugins](media-plugins.md)
**Related:** [OCP Audio Plugin](ocp-audio-plugin.md) · [Media Service (ovos-media)](ovos-media.md) · [Plugin Manager](plugin-manager.md)
