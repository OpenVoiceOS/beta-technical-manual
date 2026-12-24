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
    To target it, subclass `AudioBackend` from
    [`ovos_plugin_manager.templates.audio`](https://github.com/OpenVoiceOS/ovos-plugin-manager/blob/dev/ovos_plugin_manager/templates/audio.py).
    For background, see [OCP Audio Plugin](ocp-audio-plugin.md). Looking for
    a plugin to use instead of writing one? Go to [Media Plugins](media-plugins.md).

!!! warning "Alpha channel only"
    The `MediaBackend` contract on this page is in `ovos-plugin-manager` 3.0.0a1 and later,
    and `ovos-media` requires 3.1.0a1 or later. These versions are prereleases, and
    `ovos-media` has prerelease versions only. A stable 2.x install has an older contract.
    To install the prerelease, run `pip install -U --pre -U ovos-plugin-manager`.

A media backend plays **one track at a time**. OCP, in the
[`ovos-media`](https://github.com/OpenVoiceOS/ovos-media) daemon, owns the playlist. Your plugin only
starts, stops, pauses, resumes, and reports position/length for whatever URI it was just
handed. All three families subclass `ovos_plugin_manager.templates.media.MediaBackend`, from
[`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager),
through a media-type-specific parent. The parent selects the entry-point group, and the
`Remote*` variants add only `is_remote = True`:

| Your plugin plays... | Base class | Group | `.config` group |
|---|---|---|---|
| audio only | `AudioPlayerBackend` | `opm.media.audio` | `opm.media.audio.config` |
| video | `VideoPlayerBackend` | `opm.media.video` | `opm.media.video.config` |
| a webview/webpage | `WebPlayerBackend` | `opm.media.web` | `opm.media.web.config` |

If your backend drives a remote target (a Chromecast, a Mopidy server), subclass the
matching `Remote*PlayerBackend` instead (`RemoteAudioPlayerBackend`,
`RemoteVideoPlayerBackend`, `RemoteWebPlayerBackend`). They add no methods. They set
`is_remote = True`. [`ovos-media`](ovos-media.md) loads and orders a remote backend differently:

- It never autoloads a remote backend. The user must add an entry under
  `media.audio_players`, `media.video_players` or `media.web_players`.
- It lists local backends before remote ones.

There is no failover. The daemon selects one backend by URI scheme. When `load_track()`
returns `False`, the daemon does not try the next backend.

## Abstract methods

```python
from ovos_plugin_manager.templates.media import AudioPlayerBackend

class MyPlayer(AudioPlayerBackend):

    def __init__(self, config=None, bus=None):
        super().__init__(config, bus)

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

`ovos-media` calls `load_track(uri)` without `metadata`, so do not depend on it.

These six methods are abstract in `MediaBackend`
(`ovos_plugin_manager/templates/media.py`). Implement `_stop()`, not `stop()`: the
concrete `stop()` records that a stop was requested and then calls `_stop()`.

A backend can report `TRACK_START` for a track that `stop()` already ended.
`ovos-plugin-manager` 3.2.4a1 and later then call `_stop()` again, from a helper thread.
So `_stop()` must be safe to call from another thread and when nothing plays.

The base class gives defaults for the other methods. Override them when the engine
supports them:

| Method | Default |
|---|---|
| `lower_volume()`, `restore_volume()` | do nothing |
| `get_track_length()` | returns `None`. Override: milliseconds, `-1` for a stream with no finite duration (live), or `None` when nothing plays |
| `get_track_position()` | returns `None`. Override: milliseconds, or `None` when nothing plays |
| `set_track_position(milliseconds)` | logs a debug message and ignores the seek |

A backend that supports seeking overrides the three track methods and sets the class attribute
`can_seek = True`.

`load_track()` stores the track and returns `True` or `False`. The daemon changes the
media state when it returns `True`. The daemon calls `play()`, `pause()`, `resume()` and
`stop()`, and it owns the `ovos.common_play.*` bus messages. A backend must not emit them.
The daemon can call `load_track()` and `play()` for the next track while a track plays,
without a `stop()` call. Then `play()` must replace the old track.

A backend tells the daemon what happened with `self.report(PlaybackEvent.X)`. Import
`PlaybackEvent` from `ovos_plugin_manager.templates.media`. Its values are `TRACK_START`,
`PAUSED`, `RESUMED`, `STOPPED`, `END_OF_MEDIA` and `ERROR`.

- Report `TRACK_START` when the audio starts. An engine that starts playback in
  `load_track()` reports it from there.
- `END_OF_MEDIA` and `ERROR` must carry the uri:
  `self.report(PlaybackEvent.ERROR, error=str(exc), uri=uri)`.
  `ovos-plugin-manager` 3.1.1a1 and later drop these two events without it, and then the
  queue does not advance.
- Report `PAUSED` and `RESUMED` only from an external observer: a status listener, a
  poller or an engine callback. A backend without one does not report them.
- An exit callback cannot tell a requested stop from a natural end. Call
  `self.report_track_end(uri=uri, error=error)` from it. It reports `ERROR` when `error`
  is set, `STOPPED` after `stop()`, and `END_OF_MEDIA` in the other cases. Pass a nonzero
  process exit code as `error`, but not after a requested stop.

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
`seek(ms)`, `duration_ms()`, `set_volume(percent)`, and `on_exit(callback)`. `myplayer`
calls the `on_exit` callback when playback ends for any reason, with `error=None` or an
error text. A requested `stop()` gives no error, and `stop()` returns after the callback.

```python
from ovos_plugin_manager.templates.media import AudioPlayerBackend, PlaybackEvent


class NoopAudioService(AudioPlayerBackend):
    can_seek = True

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
        uri = self._uri
        player = myplayer.Player()
        old, self._player = self._player, player
        if old:  # the daemon can start the next track without stop()
            old.stop()

        def on_exit(error=None):
            if self._player in (player, None):  # a replaced player reports nothing
                # report_track_end() selects STOPPED, END_OF_MEDIA or ERROR
                self.report_track_end(uri=uri, error=error)

        player.on_exit(on_exit)
        player.play(uri)
        self.report(PlaybackEvent.TRACK_START, uri=uri)

    def _stop(self) -> bool:
        player, self._player = self._player, None
        if player:
            player.stop()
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
dependencies = ["ovos-plugin-manager>=3.1.0a1"]

[project.entry-points."opm.media.audio"]
ovos-media-plugin-noop = "ovos_media_plugin_noop:NoopAudioService"
```

Keep the version floor. `ovos-plugin-manager` 2.x has an older `MediaBackend` contract,
without `_stop()`, `report()` or `PlaybackEvent`.

`opm.media.audio.config` (or `.video`/`.web`) is the parallel, optional group where a
plugin registers a dict of config metadata for installers and GUIs. Add it once the
plugin has settings worth advertising.

---

## Configuration

`ovos-media` builds the plugin as `YourClass(config, bus)`. `config` is the user's entry
under `media.audio_players` (or `video_players`, `web_players`) in `mycroft.conf`:

```json
{
  "media": {
    "audio_players": {
      "noop": {
        "module": "ovos-media-plugin-noop",
        "active": true
      }
    }
  }
}
```

`module` is the entry-point name, and the daemon ignores an entry without it. It
autoloads a local backend with no entry, with an empty dict as `config`, unless
`media.autoload_backends` is `false`. A remote backend needs an entry. `"active": false`
disables a backend.
`media.preferred_audio_services` (and the video and web keys) select a backend by its name
or alias. See [Media Service (ovos-media)](ovos-media.md).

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
**Related:** [OCP Stream Extractor Plugin](ocp-plugin-development.md) · [OCP Audio Plugin](ocp-audio-plugin.md) · [Media Service (ovos-media)](ovos-media.md) · [Plugin Manager](plugin-manager.md)
**Source:** [ovos-media](https://github.com/OpenVoiceOS/ovos-media) · [ovos-plugin-manager `templates/media.py`](https://github.com/OpenVoiceOS/ovos-plugin-manager/blob/dev/ovos_plugin_manager/templates/media.py)
