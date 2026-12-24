# ovos-media

<!-- agent-hint
covers: the ovos-media daemon, its install, backends, configuration, bus surface, failure behavior and session gating
source: OpenVoiceOS/ovos-media:ovos_media/service.py, OpenVoiceOS/ovos-media:ovos_media/bus/api.py, OpenVoiceOS/ovos-media:ovos_media/player/__init__.py, OpenVoiceOS/ovos-media:ovos_media/player/handlers.py, OpenVoiceOS/ovos-media:ovos_media/player/queue.py, OpenVoiceOS/ovos-media:ovos_media/media_backends/base.py, OpenVoiceOS/ovos-media:ovos_media/skill.py, OpenVoiceOS/ovos-media:ovos_media/utils.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ovos-media-pipeline.md
-->

!!! warning "Maturity — Proof-of-concept ⬤◯◯◯◯"
    The `ovos-media` daemon is **unfinished**. It is the replacement media-playback service for OVOS, under refactor, and **not enabled by default**. Stock installs play media through the **legacy audio backend**, the [`ovos-ocp-audio-plugin`](media-plugins.md#ovos-ocp-audio-plugin) ("old audio service") inside [`ovos-audio`](audio-service.md), which is **deprecated but shipped**. Switching to `ovos-media` is opt-in and the player-as-skill coupling remains. `ovos-media` has no in-process GUI surface; any GUI is an external bus client. Treat this description as the *target architecture*, for exploration only. Rated by [repository health](maturity.md), not version.

    OVOS has **two media-playback backends** sharing the same [OCP](ocp-pipeline.md) search framework (pipeline + [skills](ocp-skills.md) + extractors):

    | | Legacy (default) | ovos-media (replacement) |
    |---|---|---|
    | **Package** | `ovos-ocp-audio-plugin` in [`ovos-audio`](audio-service.md) | `ovos-media` (standalone daemon) |
    | **Status** | deprecated, shipped & on by default | opt-in refactor, not default |
    | **Playback** | audio backend plugins of `ovos-audio` (`mycroft.plugin.audioservice`) | per-request audio/video/web [media plugins](media-plugins.md) (`opm.media.*`) |
    | **Extras** | MPRIS (off by default) | MPRIS (on by default), play history |
    | **Config** | `enable_old_audioservice: true` (default) | `enable_old_audioservice: false` + run `ovos-media` |

    The OCP **pipeline** and **stream extractors** are unaffected by which backend you use. Only the *playback* layer differs. [MediaProvider plugins replace OCP skills](#mediaprovider-plugins-replace-ocp-skills) on the search side.

!!! abstract "In a nutshell"
    `ovos-media` is the planned replacement for how OVOS plays music, podcasts and videos. Stock installs use the legacy audio backend. `ovos-media` is an opt-in, work-in-progress rewrite meant to handle audio, video and web playback more cleanly and to support several playback backends. If you do not deliberately turn it on, you do not use it. See the [OCP Pipeline](ocp-pipeline.md) for how playback requests are recognized, or the [Glossary](glossary.md) for terms.

[`ovos-media`](https://github.com/OpenVoiceOS/ovos-media) is the standalone audio/video daemon for OpenVoiceOS. It is the **replacement** for the legacy audio service, and it provides a more capable and modular media player
built on the OpenVoiceOS [Common Play](ocp-pipeline.md) ([OCP](ocp-pipeline.md)) framework. It works with the [OCP pipeline plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin). The legacy path is the [OCP audio plugin](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin) in [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio).

**In plain terms:** `ovos-media` is a media daemon with separate audio, video and web players, and it selects one for each request. It exports itself over MPRIS, so desktop media controls work. It is one player for one device. In a [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) mesh, each satellite that plays media runs its own player.

??? info "📐 Formal specification"
    Media playback is specified by two architecture documents:
    **[OVOS-OCP-1 — OVOS Common Playback](https://github.com/OpenVoiceOS/architecture/blob/dev/ocp-1.md)**
    defines the per-session **virtual media player**, the single logical
    player every "play / pause / next / louder / stop" command targets, plus
    the MPRIS bridge to and from the host OS. Meanwhile,
    **[OVOS-AUDIO-1 — Audio Output Service](https://github.com/OpenVoiceOS/architecture/blob/dev/audio-out.md)**
    defines the **output service** that actually renders queued audio. OCP-1
    fixes the *observable control surface*. How a URI becomes bytes on a
    speaker is a backend concern. `ovos-media` is the implementation moving
    toward that contract. For the full set see the
    **[spec index](architecture-specs.md)**.

## Install and enable

!!! warning "Alpha channel only"
    `ovos-media` has prereleases only. The stable releases of the Spotify and Chromecast plugins need
    `ovos-plugin-manager<3`, so they do not install beside it.

```bash
pip install -U --pre "ovos-media[ner]" ovos-media-plugin-mpv
```

Install at least one audio backend, and the system player that it uses (for example `mpv` or `libvlc`).
The voice search of the liked songs and of the play history needs the `ner` extra.
The `extras` extra adds stream extractors.

To use `ovos-media`, turn off the legacy audio service in `mycroft.conf`, then start the `ovos-media` daemon:

```json
{
  "enable_old_audioservice": false
}
```

You do not need to edit `intents.pipeline`. The default list holds the `ovos-ocp-pipeline-plugin-high`
and `ovos-ocp-pipeline-plugin-medium` stages. If your configuration sets its own list, keep those stages in it.
Keep [`ovos-audio`](audio-service.md) running for text-to-speech.

For a first run, see [Play a local file with ovos-media](ovos-media-story.md). To move an `OCP`
configuration block, see [Migrating OCP config to ovos-media](migration-ocp-to-media.md).

---

## Architecture

OCP (OVOS Common Play) splits into a **search/match layer** and a **playback layer**. The search
layer, made up of the [`ocp-pipeline`](ocp-pipeline.md), MediaProvider plugins and OCP skills (media catalogs), and stream extractors,
is shared regardless of which playback layer you run. The playback layer has two implementations
that run in parallel: the legacy ["old audio service"](media-plugins.md#ovos-ocp-audio-plugin)
(`ovos-ocp-audio-plugin` inside [`ovos-audio`](audio-service.md)) and the standalone `ovos-media`
daemon described here, which is the target:

```mermaid
flowchart TD
    Core["ovos-core intent pipeline"] --> Pipeline["ocp-pipeline-plugin"]
    Pipeline -->|"enable_old_audioservice: true (default)"| Legacy["ovos-ocp-audio-plugin (in ovos-audio)"]
    Pipeline -->|"enable_old_audioservice: false"| Media["ovos-media (standalone daemon)"]
    Media --> PSM["Player state machine (OCPMediaPlayer)"]
    Media --> MPRIS
    Media --> Backends["Media backend plugins"]
    Media --> GUI["GUI (external bus clients)"]
```

*Diagram: the intent pipeline routes to either the legacy `ovos-ocp-audio-plugin` or the standalone `ovos-media` daemon, which drives the player state machine, MPRIS, backend plugins, and the GUI.*

---

## OCP Pipeline Plugin

The OCP pipeline plugin (`OCPPipelineMatcher`, import name `ocp_pipeline`) is the search/match
layer: it classifies a media request, searches the [MediaProvider plugins](#mediaprovider-plugins-replace-ocp-skills)
and the OCP skills, picks the
best-scoring result, and routes it to the active player. It does NOT handle playback. Full
detail (classification, per-session player state, pipeline configuration, media providers, bus
messages) is on **[ovos-media OCP Pipeline Plugin](ovos-media-pipeline.md)**.

---

## ovos-media Player

**Entry point:** `ovos-media` (runs `ovos_media.__main__:main`). The installed console script
parses `--help` and `--version` and exits before starting the daemon or touching any socket.

Key modules:

- `ovos_media/player/__init__.py`: `OCPMediaPlayer`, the player state machine (playlist, track history, playback/media/loop state). It combines mixins from `player/events.py` (backend events), `player/policy.py` (queue selection) and `player/handlers.py` (bus request handlers)
- `ovos_media/catalog/catalog.py`: `MediaCatalog` (aliased `OCPMediaCatalog` for back-compat, instantiated as the player's `self.media`) — a plain object with no bus subscriptions of its own. It holds the liked-songs store, the play history store, the search-results playlist and the list of announced OCP skills
- `ovos_media/skill.py`: `OCPVoiceSkill`, an `OVOSCommonPlaybackSkill` subclass constructed separately from the player and given a reference to its catalog — the actual voice front-end, registering the now-playing intents and the liked-songs `@ocp_search`


- `ovos_media/media_backends/`: `AudioService`, `VideoService`, `WebService`. Each manages typed backend plugins


- `ovos_media/player/__init__.py`: pushes player state only through `ovos.common_play.*` bus broadcasts. It has no in-process `GUIInterface`; any GUI, `ovos-control-panel` included, is an outboard bus client


- `ovos_media/mpris/`: MPRIS integration (`manager.py`, `exporter.py`, `loop.py`)

### Available Media Backend Plugins

Media backends are typed: audio players register on the `opm.media.audio` entry-point group,
video players on `opm.media.video`, and web players on `opm.media.web`. They are configured under
`media.audio_players` / `media.video_players` / `media.web_players` (see the config example below).

The table below lists the **pip package** to install. Each package registers one entry point per
type it supports, named `ovos-media-<type>-plugin-<name>` (e.g. the `ovos-media-plugin-vlc`
package registers `ovos-media-audio-plugin-vlc` and `ovos-media-video-plugin-vlc`). You configure
the player by its entry-point name.

| Package | Types | Description |
|---|---|---|
| [`ovos-media-plugin-vlc`](https://github.com/OpenVoiceOS/ovos-media-plugin-vlc) | audio, video | VLC instance |
| [`ovos-media-plugin-mplayer`](https://github.com/OpenVoiceOS/ovos-media-plugin-mplayer) | audio, video | mplayer |
| [`ovos-media-plugin-cli`](https://github.com/OpenVoiceOS/ovos-media-plugin-cli) | audio | Generic CLI-command player, minimal/default audio fallback |
| [`ovos-media-plugin-spotify`](https://github.com/OpenVoiceOS/ovos-media-plugin-spotify) | audio | Spotify Connect |
| [`ovos-media-plugin-chromecast`](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast) | audio, video | Cast to a Chromecast device |
| [`ovos-media-plugin-mass`](https://github.com/OpenVoiceOS/ovos-media-plugin-mass) | audio | Hands playback off to a [Music Assistant](music-assistant.md) server. `next()`/`previous()` on the legacy `AudioBackend` interface delegate to the Music Assistant queue API (see Known Coupling Issues below) |
| [`ovos-media-plugin-mpv`](https://github.com/OpenVoiceOS/ovos-media-plugin-mpv) | audio, video | mpv |
| [`ovos-media-plugin-ffplay`](https://github.com/OpenVoiceOS/ovos-media-plugin-ffplay) | audio | ffplay |

The [`ovos-media-plugin-qt5`](https://github.com/OpenVoiceOS/ovos-media-plugin-qt5) backend is archived.
It predates the MediaBackend v2 contract and does not load in `ovos-media`.
To write a backend, see [Writing a media playback backend plugin](media-plugin-development.md).

### Stream Extractor Plugins

OCP supports stream extractor plugins (`opm.ocp.extractor` entry-point group. The
`ovos.ocp.extractor` group is a deprecated alias) that transform non-playable URIs into playable
streams before handing them to the media backend:

- [`ovos-ocp-youtube-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin): extracts audio stream from YouTube URLs


- [`ovos-ocp-m3u-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-m3u-plugin): parses M3U playlists


- [`ovos-ocp-rss-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-rss-plugin): parses podcast RSS feeds

---

## Media Intents

These are the utterances the [OCP pipeline plugin](ovos-media-pipeline.md#pipeline-configuration)
described above matches. The `-high` stage matches `play {query}` and the playback controls. The
`-medium` and `-low` stages match play requests only, not the playback controls. Before the regular
intent stage, OCP handles these utterances (taking into account current player state):

- `"play {query}"`: always available


- `"previous"`: requires media loaded


- `"next"`: requires media loaded


- `"pause"`: requires media that plays


- `"play"` / `"resume"`: requires paused media


- `"stop"`: requires media loaded


- `"I like this song"`: on the legacy stack, **not matchable**, because `like_song.intent` and
  `play_favorites.intent` are commented out of the pipeline's intent list. With `ovos-media`,
  `OCPVoiceSkill` registers `like.intent` and `unlike.intent`, so the phrase matches. Only
  `ovos-media` handles the `ovos.common_play.like` and `ovos.common_play.unlike` bus messages.
  The legacy stack has no like handler.

### Now-Playing Intents

`OCPVoiceSkill` (the built-in `ovos-media` skill described under [ovos-media
Player](#ovos-media-player)) registers 14 padatious intents about the current playback: what song, what album, what
artist, shuffle on, shuffle off, what shuffle, what next, like, unlike, repeat on, repeat off,
repeat track, seek forward and seek backward.

`what_song` and `what_artist` answer from the player's global status
(`ovos.common_play.status`), the same read-only state every session gets back from a status
query. `what_album` reads the album from `ovos.common_play.track_info`. It speaks the album when
the track entry has one, and otherwise says that there is no album information. `what_shuffle`
and `what_next` only read the status. These five intents answer on **any** session, not just the
local device.

The intents that change the player follow the session gate: `shuffle_on`, `shuffle_off`, `like`,
`unlike`, the three repeat intents and the two seek intents. Only the local/"default" session may
trigger them, unless `media.validate_source` is `false` (see [HiveMind: multi-session
gating](#hivemind-multi-session-gating)). On a non-default session the intent handler declines
before it emits anything, and says that the device cannot be controlled from here.

---

## MPRIS Integration

`ovos-media` can register itself on D-Bus as an MPRIS player, so tools like `playerctl` and
desktop media widgets can control it, and can optionally reflect and take over other MPRIS
players already running on the machine. This section applies to `ovos-media`, where MPRIS is on by
default (`media.enable_mpris`). The legacy [OCP audio plugin](ocp-audio-plugin.md) has its own
MPRIS integration, which the default configuration turns off (`disable_mpris`). The full setup, dbus verification steps, and
the Role A / Role B reflection-and-takeover behavior are on:
**[ovos-media MPRIS Integration](ovos-media-mpris.md)**.

---

## Configuration

```jsonc
{
  "media": {
    "enable_mpris": true,        // expose OVOS playback on the MPRIS D-Bus interface (default true)
    "mpris_poll_interval": 1,    // seconds between scan steps for other MPRIS players (needs enable_mpris and manage_external_players)
    "ignored_players": ["org.mpris.MediaPlayer2.OCP", "org.mpris.MediaPlayer2.plasma-browser-integration"],  // default; MPRIS players OVOS does not track
    "dbus_type": "session",      // "session" (per-user, default) or "system" D-Bus

    // true (default): the daemon acts only on the "default" session.
    // false: only for a daemon embedded in a HiveMind player (see below)
    "validate_source": true,

    "manage_external_players": false,  // track and take over other MPRIS players (default false)
    "history": {"enabled": true, "max_entries": 500},  // play history (defaults)

    "preferred_audio_services": ["vlc", "mplayer", "cli"],
    "preferred_video_services": ["vlc", "mplayer"],
    "preferred_web_services": [],

    // force playback through the audio players, also for video and web media
    // (headless devices). Give the enum name as a string. A number is ignored.
    "playback_mode": "FORCE_AUDIO",

    "audio_players": {
      "vlc": { "module": "ovos-media-audio-plugin-vlc", "aliases": ["VLC"], "active": true },
      "cli": { "module": "ovos-media-audio-plugin-cli", "aliases": ["Command Line"], "active": true }
    },
    "video_players": {
      "vlc": { "module": "ovos-media-video-plugin-vlc", "aliases": ["VLC"], "active": true }
    }
  }
}
```

`dbus_type` picks which D-Bus the MPRIS integration registers and scans on: the per-user
**session** bus (default) or the system-wide **system** bus. `playback_mode` forces media that
would normally need a video or web player through the audio players instead (`PlaybackMode`
values such as `FORCE_AUDIO`) — useful on a headless/speaker-only device that has no screen to
show video on. `web_players` configures `opm.media.web` backends the same way `audio_players`
and `video_players` do, keyed by local name with a `module` entry-point name. The plugins in the
backend table register no web backend. A web track then plays on an audio backend that supports
its URI.

`gui` and `browser` are not backend modules. The
[backend table](#available-media-backend-plugins) lists the backends. `ovos-media` does not
install any of them.

!!! tip "Installed backend plugins load automatically"
    `audio_players`/`video_players`/`web_players` are optional. An installed backend plugin
    loads on its own. Use a `{type}_players` entry only to customize a plugin's name/aliases,
    reorder it, or disable it (`"active": false`). Set `"autoload_backends": false` under
    `media` to disable autoloading entirely. `Remote{Audio,Video,Web}PlayerBackend` subclasses
    (a backend driving a remote target) never autoload; they always need an explicit
    `{type}_players` entry. Local backends sort before remote backends. Among local backends,
    configured entries come before autoloaded ones.

    The `spotify`, `chromecast` and `mass` backends are remote backends. They load only with an
    explicit entry, for example:

    ```json
    {
      "media": {
        "audio_players": {
          "spotify": {"module": "ovos-media-audio-plugin-spotify"}
        }
      }
    }
    ```

Each entry's key is a local name. `module` is the plugin's **entry-point name**
(e.g. `ovos-media-audio-plugin-vlc`), which can differ from its pip package name
(`ovos-media-plugin-vlc`). `preferred_*_services` are ordered fallback lists. An empty type list falls back to every
loaded backend of that type. The audio list is used only when no backend of that type is
loaded.

Other `media.*` keys read by the player (all optional):

- `autoplay` (default `true`): play the next queued track automatically.
- `merge_search` (default `true`): playback steps through the queue and then the search results.
  With `false`, it steps through the queue only.

### First playback

`ovos-media` listens for `ovos.common_play.play` and expects a `media` dict plus an optional
`playlist` list:

```json
{
  "media": {
    "uri": "https://example.com/song.mp3",
    "title": "Some Jazz",
    "media_type": 2,
    "playback": 2
  },
  "playlist": [{"uri": "https://example.com/song.mp3", "title": "Some Jazz",
                "media_type": 2, "playback": 2}]
}
```

`media` is required. Without a valid `media`, `ovos-media` ignores the message and speaks the
`invalid_request` dialog. Three more keys are optional: `disambiguation` (the candidate list,
default `playlist`), `repeat` (`true` repeats the queue) and `announce_end` (`false` stops the
`queue_finished` dialog).

If `playlist` is omitted, `ovos-media` builds a single-track playlist containing only `media`.
Either way, playing then **replaces** the player's current playlist outright: an
`ovos.common_play.play` message always overwrites whatever was set by an earlier
`ovos.common_play.playlist.set` message, whether or not it includes a `playlist` key, and
next/previous navigation after a bare `play` (no `playlist` or `disambiguation` key) only ever
has the one track to work with. To play a track as part of a larger playlist, include the full track list under
`playlist` in the same `ovos.common_play.play` message.

Query-style bus messages follow a `.response` suffix convention: the reply to `<msg_type>` is
emitted as `<msg_type>.response`. For example, `ovos.common_play.status` is answered on
`ovos.common_play.status.response`, and `ovos.common_play.track_info` on
`ovos.common_play.track_info.response`.

### Service-level bus messages

All service-level media control speaks `ovos.common_play.*`. There is no per-player
`ovos.audio.service.*` / `ovos.video.service.*` bus surface. These bus messages
are handled inside the `ovos-media` process. The canonical reference for the full
`ovos.common_play.*` namespace is [Bus Events Reference: OCP / media playback](bus-events.md#ocp-media-playback);
this section covers only the service-level subset with `ovos-media`-specific behavior notes.

Two are on the `MediaService` daemon itself, in `_service_table()`
(`ovos_media/bus/api.py`): `ovos.common_play.ping`, the one to use for a liveness probe (the
daemon replies with `ovos.common_play.pong`), and
`opm.audio.query` (OPM plugin-discovery compatibility with the legacy `PlaybackService`
handler). `ovos.common_play.home`, `.search.start` and `.search.end` are pipeline-side
signals — the OCP pipeline plugin uses them to drive a GUI's own navigation/loading state.
`ovos-media` has no in-process GUI and nothing else that reacts to them, so neither the daemon
nor the player subscribes to any of the three; a bus message with no subscriber here is legal.

The rest are registered by `OCPMediaPlayer`:

| Bus message | Purpose |
|---|---|
| `ovos.common_play.seek` | Seek within the current track |
| `ovos.common_play.playlist.set` / `.queue` / `.clear` | Replace, append to, or empty the playlist |
| `ovos.common_play.shuffle.toggle` / `.set` / `.unset` | Toggle or explicitly set/unset shuffle mode |
| `ovos.common_play.repeat.toggle` / `.set` / `.unset` | Toggle or explicitly set/unset repeat mode |
| `ovos.common_play.duck` / `.unduck` | Duck/restore volume for a competing sound (e.g. TTS) |
| `ovos.common_play.cork` / `.uncork` | Pause/resume playback for a competing sound, without ducking |
| `ovos.common_play.like` / `.unlike` | Mark or unmark the current track as a liked song |
| `ovos.common_play.status` | Report full current player status |
| `ovos.common_play.disambiguation` | Report the candidate set from the last playback request, reply `{"entries": [...]}` |
| `ovos.common_play.likes` | Report the liked-songs store, reply `{"entries": [...]}` |
| `ovos.common_play.collection` | Report a [play history](#play-history) collection, reply `{"name": ..., "entries": [...]}` |
| `ovos.common_play.SEI.get` | Report the stream extractor identifiers `ovos-media` supports |

Ducking binds to ovos-audio's spec topics (`ovos.audio.output.started` / `.ended` trigger
duck/unduck), while
cork listens on `recognizer_loop:record_begin` / `record_end`, the legacy names of the spec
topics `ovos.listener.record.started` / `ovos.listener.record.ended`. The full handler list, with
each topic's `gated` value, is in `_player_table()` (`ovos_media/bus/api.py`). See [HiveMind: multi-session gating](#hivemind-multi-session-gating).

`ovos.common_play.playlist.set` validates the payload before touching the playlist. A
non-list `tracks` value is ignored outright and the current playlist is kept. For a list
payload, each entry is checked on its own: invalid entries are skipped with a warning,
and the valid entries are applied.

---

## Stop & Error Semantics

A few guarantees hold for `OCPMediaPlayer` regardless of which backend is active:

- **Stop never advances the queue.** No stop starts the next track. `ovos.common_play.stop` and
  `mycroft.stop` also reset the player: they clear the queue, the current track, the search
  results, shuffle and repeat. An MPRIS `Stop` command stops playback and keeps the queue.
  `ovos.common_play.stop` and an MPRIS `Stop` also cancel a pending bad-stream retry.
  `mycroft.stop` does nothing while the player state is `STOPPED`. A backend that cannot load a
  track puts the player in that state, so `mycroft.stop` does not cancel the retry that follows.
- **Unplayable tracks are skipped, not fatal.** A track a backend cannot load emits
  `MediaState.INVALID_MEDIA`. With `autoplay` on, the player then schedules a delayed retry that
  moves on to the next track in the queue, rather than failing the whole playback request
  outright.
- **A queue that is entirely broken stops instead of looping forever.** If every track in the
  current queue has already failed to load since the last successful one, `ovos-media` stops
  playback (`PlayerState.STOPPED`) instead of retrying indefinitely — this applies both to
  `LoopState.REPEAT_TRACK` on a single failed track and to `LoopState.REPEAT` restarting a
  wholly-failed queue.
- **End of queue emits `PlayerState.STOPPED`.** Reaching the end of the queue with repeat off
  updates the player state (and notifies the GUI/MPRIS/bus) rather than leaving it at `PLAYING`
  with nothing left to play.
- **Duplicate URIs in a playlist advance by position, not first match.** A playlist like
  `[a, b, a]` tracks the playing entry by object identity, falling back to playlist
  position and then to URI lookup only if identity is unavailable — so playback moves through
  the queue in order instead of ping-ponging back to the first track sharing a URI.

`ovos-media` speaks these failure and end-of-queue dialogs:

- **`no_playback_backend`** speaks once per daemon lifetime, at the first play attempt made
  while zero audio, video, or web backends are loaded. An install with no backend plugin fails
  every play request the same way, so the daemon does not repeat the warning on later attempts.
- **`track_failed`** speaks once until a track plays or the player resets, not once per skipped
  track, so a run of several broken tracks in a row does not talk over itself.
- **`queue_finished`** speaks when no track is left to play. It does not fire when a track
  ends with autoplay off, when an external MPRIS player's track ends, or when the play request sets
  `announce_end` to `false`.
- **`playback_failed`**: repeat or shuffle stops because the tracks that it can select failed.
- **`cannot_seek`**: a seek during web playback, on an external MPRIS player, or on an OCP skill that
  did not declare `can_seek`. It speaks once until a track plays or the player resets. An audio or
  video backend that cannot seek ignores the seek, and no dialog speaks.
- **`invalid_request`**: an `ovos.common_play.play` message has no valid `media`.
- **`nothing_playing`**: a like or unlike request with no track and no `uri`.

The `track_failed` guard resets on real evidence of playback starting, not on a track merely
loading, so a track that loads fine but fails to play does not reset the rate limit early. The
`no_playback_backend` guard never resets: it is a once-per-lifetime warning, not a per-queue one.

Shuffle mode obeys the same failure limits: a shuffled pick skips tracks whose URI
failed since a track last played. When every track of the queue failed, the player stops and speaks
`playback_failed`. When no track is left to pick, the player stops and speaks `queue_finished`.
Repeat mode with at least one good track continues to play. A shut-down player also stops
reacting to duck/unduck/cork on every spelling it
listens on (`ovos.common_play.*`, the `ovos.audio.output.*` duck triggers, and cork's
`recognizer_loop:record_*`), so a dead daemon does not adjust system volume.

---

## MediaProvider plugins replace OCP skills

Media catalogs live **in plugins, not skills**. The **MediaProvider** plugin type
(`opm.media.provider` / `PluginTypes.MEDIA_PROVIDER`) is what the [OCP pipeline](ocp-pipeline.md#mediaprovider-plugins)
loads in-process and calls `search()` on. See that page for the loading mechanism, the
`media_providers` config key, and how results merge with the legacy bus `@ocp_search` path.

!!! warning "Alpha channel only"
    The stable release of `ovos-ocp-pipeline-plugin` does not load MediaProvider plugins.

To install the providers, run this command in the environment of `ovos-core`:

```bash
pip install -U --pre "ovos-ocp-pipeline-plugin[providers]"
```

MediaProvider plugins replace the OCP skills for the eleven media sources below. Install the
provider plugin, not the skill:

| MediaProvider plugin | Replaces |
|---|---|
| [`ovos-media-provider-bandcamp`](https://github.com/OpenVoiceOS/ovos-media-provider-bandcamp) | [ovos-skill-bandcamp](https://github.com/OpenVoiceOS/ovos-skill-bandcamp) |
| [`ovos-media-provider-pyradios`](https://github.com/OpenVoiceOS/ovos-media-provider-pyradios) | [ovos-skill-pyradios](https://github.com/OpenVoiceOS/ovos-skill-pyradios) |
| [`ovos-media-provider-somafm`](https://github.com/OpenVoiceOS/ovos-media-provider-somafm) | [ovos-skill-somafm](https://github.com/OpenVoiceOS/ovos-skill-somafm) |
| [`ovos-media-provider-soundcloud`](https://github.com/OpenVoiceOS/ovos-media-provider-soundcloud) | [ovos-skill-soundcloud](https://github.com/OpenVoiceOS/ovos-skill-soundcloud) |
| [`ovos-media-provider-tunein`](https://github.com/OpenVoiceOS/ovos-media-provider-tunein) | [ovos-skill-tunein](https://github.com/OpenVoiceOS/ovos-skill-tunein) |
| [`ovos-media-provider-youtube`](https://github.com/OpenVoiceOS/ovos-media-provider-youtube) | [ovos-skill-youtube](https://github.com/OpenVoiceOS/ovos-skill-youtube) |
| [`ovos-media-provider-youtube-music`](https://github.com/OpenVoiceOS/ovos-media-provider-youtube-music) | [ovos-skill-youtube-music](https://github.com/OpenVoiceOS/ovos-skill-youtube-music) |
| [`ovos-media-provider-mass`](https://github.com/OpenVoiceOS/ovos-media-provider-mass) | `ovos-skill-music-assistant` (playback via the companion `ovos-media-plugin-mass` backend) |
| [`ovos-media-provider-news`](https://github.com/OpenVoiceOS/ovos-media-provider-news) | [ovos-skill-news](https://github.com/OpenVoiceOS/ovos-skill-news) |
| [`ovos-media-provider-spotify`](https://github.com/OpenVoiceOS/ovos-media-provider-spotify) | [ovos-skill-spotify](https://github.com/OpenVoiceOS/ovos-skill-spotify) (playback via the companion [ovos-media-plugin-spotify](https://github.com/OpenVoiceOS/ovos-media-plugin-spotify) backend) |
| [`ovos-media-provider-local`](https://github.com/OpenVoiceOS/ovos-media-provider-local) | [ovos-skill-local-media](https://github.com/OpenVoiceOS/ovos-skill-local-media). Uses `tinytag` (MIT) rather than `mutagen` (GPL) for metadata |

An installed OCP skill that is not in this table continues to work. To add a media source, write a
[MediaProvider plugin](ocp-pipeline.md#mediaprovider-plugins). Write an OCP skill only for a game.

## Legacy Compatibility & Known Coupling Issues

The OCP pipeline plugin uses the classic `mycroft.audio.service.*` bus messages only when no OCP
player answers, or when `intents.ovos-ocp-pipeline-plugin.legacy` is `true`. The separate
`ovos-ocp-pipeline-plugin-legacy` stage bridges pre-OCP `CommonPlaySkill` skills through `play:query`
and `play:start`. The default pipeline does not contain this stage. The media stack also carries some
architectural coupling, such as `OCPVoiceSkill` registering itself as a skill and how the Music
Assistant backend's `next()`/`previous()` delegate to MA's own queue API. The full detail is on:
**[ovos-media Legacy Compatibility](ovos-media-compat.md)**.

---

## HiveMind: multi-session gating

On a server that serves several [HiveMind](hivemind-agents.md) satellites (see the
[HiveMind docs](https://jarbashivemind.github.io/HiveMind-community-docs/)), not
every bus handler should act on behalf of every session. `ovos_media/bus/api.py`'s single
registration table marks each playback-executing topic `gated`, and applies `is_default_session()`
(`ovos_media/utils.py`) before dispatching it. Each playback control topic is gated to the local
("default") session this way — the full playback-control set
(`play`, `pause`, `play_pause`, `resume`, `stop`, `next`, `previous`, `seek`,
`set_track_position`), `search.populate`, the whole `playlist.*` group (`set`, `clear`, `queue`), the hardware-bound
`duck`/`unduck`/`cork`/`uncork` (which react to `ovos.audio.output.started`/`.ended` and
`recognizer_loop:record_begin`/`_end`), the whole `shuffle.*` and `repeat.*` groups,
`like`/`unlike`, and `ovos.utterance.handled`.

These are not gated: the queries, `mycroft.stop`, the backend state messages (`media.state`,
`track.state`, `playback_time`), `ovos.common_play.mpris.now_playing` and the skill
announcements. A `mycroft.stop` from any session stops the player. The registration tables in
`ovos_media/bus/api.py` (`_now_playing_table()`, `_catalog_table()`, `_player_table()` and
`_service_table()`) are the full list.

The `media.validate_source` config flag (see [Configuration](#configuration) above) sets how
strict this gate is:

- `true` (default): the daemon acts only on messages of the "default" session. Use it on a normal
  device, and on a server-side `ovos-media`. Each satellite runs its own player.
- `false`: the daemon acts on every session. Use it on a daemon that is embedded in a HiveMind
  player ([`hivemind-media-player`](https://github.com/JarbasHiveMind/hivemind-media-player) sets
  it in code). `hivemind-core` puts a namespace before the session id of a non-admin client on the
  server bus (`<namespace>:<session_id>`), and removes it from the messages that it sends to that
  client. The embedded daemon is on that server bus, so it gets the command of a non-admin client
  with the namespaced id, and that id is never "default". An admin client keeps the session id
  that it declared.

If an embedded player keeps `true`, it ignores the playback commands of its satellite. If a
server-side daemon uses `false`, a satellite request starts playback on the server. For the
`native_sources` key of the legacy stack, see
[Updating: deployers](updating-deployers.md#native_sources-config-key-replaced-by-session-based-routing).

---

## Features

### Liked Songs

Like the song that plays by voice ("I like this song"), or over the bus with
`ovos.common_play.like`.

On the legacy stack the voice route is **disabled**: `like_song.intent` and
`play_favorites.intent` are commented out of the OCP pipeline's intent list, so "I like this
song" and "play my favorite songs" never match. With `ovos-media`, `OCPVoiceSkill` matches
"I like this song". It also answers an OCP search for the liked songs, for example "play my
liked songs" or "play my favorite songs". It also finds one liked song by its title. The liked-songs
search, for the playlist and for one title, needs the `ner` extra (`ovos-media[ner]`). Without the
extra, it finds nothing.

A `like` request with nothing playing and no explicit `uri` is refused, with spoken
feedback, instead of silently storing a junk entry with no way to remove it later.

### Play history

`ovos-media` records the tracks that it plays. With the `ner` extra, you can ask it to play the
tracks that it played last or played most. The `ovos.common_play.collection` bus message with
`{"name": "recently played"}` or `{"name": "most played"}` returns the entries. The voice keywords
are English only ([issue 246](https://github.com/OpenVoiceOS/ovos-media/issues/246)). Set
`media.history.enabled` to `false` to turn the history off.

---
**Read next:** [Screens on OVOS](gui-status.md) · [Concepts Overview](concepts-overview.md)
**Related:** [Audio Service](audio-service.md) · [ovos-media OCP Pipeline Plugin](ovos-media-pipeline.md) · [OCP Pipeline](ocp-pipeline.md) · [Media Playback Plugins](media-plugins.md) · [OCP Extractors](ocp-plugins.md) · [OCP Skills](ocp-skills.md) · [ovos-media MPRIS Integration](ovos-media-mpris.md) · [ovos-media Legacy Compatibility](ovos-media-compat.md) · [OCP Audio Plugin](ocp-audio-plugin.md)
