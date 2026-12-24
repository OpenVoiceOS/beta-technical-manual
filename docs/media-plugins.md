# Media Plugins Reference

<!-- agent-hint
covers: the playback backend plugins for ovos-audio and ovos-media, their install lines and config keys, and ovos-media-classifier
source: OpenVoiceOS/ovos-media-plugin-spotify:ovos_media_plugin_spotify/autoconfigure.py, OpenVoiceOS/ovos-media-plugin-chromecast:ovos_media_plugin_chromecast/media.py, OpenVoiceOS/ovos-media-plugin-vlc:ovos_media_plugin_vlc/__init__.py, OpenVoiceOS/ovos-media-plugin-mplayer:pyproject.toml, OpenVoiceOS/ovos-media-plugin-mpv:ovos_plugin_mpv/__init__.py, OpenVoiceOS/ovos-media-plugin-ffplay:pyproject.toml, OpenVoiceOS/ovos-media-plugin-cli:ovos_media_plugin_cli/__init__.py, OpenVoiceOS/ovos-media-plugin-mass:ovos_media_plugin_mass/media.py, OpenVoiceOS/ovos-media:ovos_media/media_backends/base.py, OpenVoiceOS/ovos-audio:ovos_audio/audio.py, OpenVoiceOS/ovos-ocp-audio-plugin:ovos_plugin_common_play/ocp/player.py, OpenVoiceOS/ovos-media-classifier:ovos_media_classifier/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ovos-media.md
-->

!!! abstract "In a nutshell"
    These plugins are the **playback backends** that actually push audio/video to your
    speakers or screen (VLC, MPV, Chromecast, Spotify…). OVOS has two playback systems, the
    legacy audio-service backend and the [`ovos-media`](ovos-media.md) daemon, and a
    single plugin **package is meant to ship a version for both**. See
    [Media playback: legacy vs. ovos-media](ovos-media.md).

Writing a plugin instead of choosing one? See [Writing a Media Playback Backend Plugin](media-plugin-development.md).

These plugins only play. Search in media catalogs comes from
[MediaProvider plugins](ovos-media.md#mediaprovider-plugins-replace-ocp-skills).

## Two interfaces, one package

A playback plugin can implement **two separate entry-point families**:

- **Old audio service**: `mycroft.plugin.audioservice` (used by the deprecated
  [`ovos-ocp-audio-plugin`](#ovos-ocp-audio-plugin) / "old audio service", the shipped default).
- **[`ovos-media`](ovos-media.md)**: `opm.media.{audio,video,web}` (the standalone daemon).

Media *classifiers* are a separate concern from playback backends: they recognize the
media intent and entities (artist, title, station, …) in an utterance before a stream is
resolved and played. See [ovos-media-classifier](#ovos-media-classifier) below.

These two families are **separate** (different entry-point groups and base classes), **but a
plugin package is meant to ship a version for *both***. This way a single `pip install` gives
you a backend that works whichever playback system you run. Packages are not required to ship
both families. The table below shows what each package supports.

| Package | Player | Ships for | License | Maturity |
|---|---|---|---|---|
| [ovos-media-plugin-spotify](#ovos-media-plugin-spotify) | Spotify Connect | yes: both (old audio service + ovos-media) | Apache-2.0 | Stable |
| [ovos-media-plugin-chromecast](#ovos-media-plugin-chromecast) | Chromecast (audio + video) | yes: both | Apache-2.0 | Stable |
| [ovos-media-plugin-vlc](#ovos-media-plugin-vlc) | VLC (audio + video) | yes: both | Apache-2.0 | Beta |
| [ovos-media-plugin-mplayer](#ovos-media-plugin-mplayer) | MPlayer (audio + video) | yes: both | Apache-2.0 | Stable |
| [ovos-media-plugin-mpv](#ovos-media-plugin-mpv) | MPV (audio + video) | yes: both | Apache-2.0 | Stable |
| [ovos-media-plugin-ffplay](#ovos-media-plugin-ffplay) | ffplay (audio) | yes: both | Apache-2.0 | Stable |
| [ovos-media-plugin-cli](#ovos-media-plugin-cli) | generic CLI-command player (audio) | yes: both | Apache-2.0 | Alpha |
| [ovos-plugin-vlc](#ovos-plugin-vlc) | VLC | old audio service only (legacy). Use ovos-media-plugin-vlc for ovos-media | Apache-2.0 | Deprecated |
| [ovos-media-plugin-mass](#ovos-media-plugin-mass) | Music Assistant server (audio) | yes: both (old audio service + ovos-media) | Apache-2.0 | Alpha |
| ovos-media-plugin-mpris | external MPRIS player (audio) | yes: both | — | Unpublished |

--8<-- "snippets/maturity-disclaimer.md"

--8<-- "snippets/license-maturity-axes.md"

The [`ovos-ocp-audio-plugin`](#ovos-ocp-audio-plugin) below is not a playback backend. It is the
**old audio service itself** (deprecated, still the shipped default).

!!! warning "Alpha channel only"
    The prereleases of the playback plugins on this page require `ovos-plugin-manager` 3.x.
    The stable `ovos-core` and `ovos-audio` releases require a version below 3.0.
    `ovos-media` has no stable release on PyPI. Install it and these prereleases only on an
    alpha-channel system. See [Release Channels](release-channels.md).

## Select a backend

The legacy `ovos-audio` service is the default. It loads a backend only from an entry in
`Audio.backends`. The `type` key of an entry selects the plugin:

```json
{
  "Audio": {
    "default-backend": "vlc",
    "backends": {
      "OCP": {"preferred_audio_services": ["vlc"]},
      "vlc": {"type": "ovos_vlc", "active": true}
    }
  }
}
```

The types are `ovos_spotify`, `ovos_chromecast`, `ovos_vlc`, `ovos_mplayer`, `ovos_mpv`,
`ovos_ffplay`, `ovos_cli` and `ovos_mass`. The default `mycroft.conf` already has entries named
`vlc`, `mpv` and `simple`. An MPV entry needs `"active": true`.

For media playback, [OCP](ocp-audio-plugin.md) picks the entry from
`Audio.backends.OCP.preferred_audio_services`. The default list is `["mpv", "vlc", "simple"]`.
OCP keeps the order that it stored at an earlier start, and a change in `mycroft.conf` only adds
names to the end of it. To change the order, stop `ovos-audio`, remove `preferred_audio_services`
from `~/.config/mycroft/apps/ovos.common_play/settings.json`, set the key in `mycroft.conf`, and
start `ovos-audio`. See [OCP configuration](ocp-audio-plugin.md#configuration).
`default-backend` names the entry that the audio service uses when a request prefers none.

[`ovos-media`](ovos-media.md) reads `media.audio_players` and `media.video_players`. The `module`
key of an entry is the entry-point name of the plugin, such as `ovos-media-audio-plugin-vlc`:

```json
{
  "media": {
    "preferred_audio_services": ["vlc"],
    "audio_players": {
      "vlc": {"module": "ovos-media-audio-plugin-vlc"}
    }
  }
}
```

In `ovos-media`, the VLC, MPlayer, MPV, ffplay and CLI backends load with no entry. The Spotify,
Chromecast and Music Assistant backends drive remote devices, and load only from an entry.


## ovos-media-plugin-spotify

- **GitHub**: [ovos-media-plugin-spotify](https://github.com/OpenVoiceOS/ovos-media-plugin-spotify)


- **Description**: Spotify Connect playback. Ships entry points for **both** the old audio service (`mycroft.plugin.audioservice`) and [ovos-media](https://github.com/OpenVoiceOS/ovos-media) (`opm.media.audio`).

```bash
pip install ovos-media-plugin-spotify
```

!!! warning "Alpha channel only"
    The stable release of this plugin requires `ovos-plugin-manager` below 3.0.
    `ovos-media` requires 3.1 or later, so the stable release serves only the legacy `ovos-audio` service.
    For `ovos-media`, install the prerelease with `pip install -U --pre ovos-media-plugin-spotify`.

Playback needs a Spotify Premium account, a Spotify developer application with the redirect URI
`https://127.0.0.1:8888`, and a Spotify Connect device that is online. Then run:

```bash
ovos-spotify-oauth
ovos-spotify-autoconfigure
```

`ovos-spotify-autoconfigure` writes an `ovos-media` entry for each device to `mycroft.conf`. It
writes a legacy entry for the default device that you select. The `identifier` key of an entry is
the device name that Spotify shows. See the
[system requirements](https://github.com/OpenVoiceOS/ovos-media-plugin-spotify/blob/dev/docs/requirements.md).

Then [select the backend](#select-a-backend). See [Media playback: legacy vs. ovos-media](ovos-media.md).

---

## ovos-media-plugin-vlc

- **GitHub**: [ovos-media-plugin-vlc](https://github.com/OpenVoiceOS/ovos-media-plugin-vlc)


- **Description**: VLC audio and video playback. The audio backend is headless. The video backend
  needs a display, and opens a full-screen window (`fullscreen`, default `true`). Ships entry
  points for both
  [ovos-media](https://github.com/OpenVoiceOS/ovos-media) (`opm.media.audio` / `opm.media.video`,
  classes `VLCOCPAudioService` / `VLCOCPVideoService`) and the old audio service
  (`mycroft.plugin.audioservice`, type `ovos_vlc`). The older, old-audio-service-only
  [ovos-plugin-vlc](#ovos-plugin-vlc) still exists as a separate package.

```bash
pip install -U --pre ovos-media-plugin-vlc
```

!!! warning "Needs the native `libvlc` system library"
    `ovos-media-plugin-vlc` wraps `python-vlc`, which needs the native `libvlc` system library
    to actually load. `pip install` does not fail when `libvlc` is missing. The plugin then fails
    to load, the log shows a `Failed to load` error, and no VLC backend is available.
    Install the system package too, e.g. `apt install vlc` (Debian/Ubuntu) or
    `libvlc-dev`/`libvlc5` on distros that split the runtime from the dev headers. If you want a
    backend with no native binding to install, see
    [ovos-media-plugin-ffplay](#ovos-media-plugin-ffplay) below.

Then [select the backend](#select-a-backend). In `ovos-media`, use the **entry-point name**
(`ovos-media-audio-plugin-vlc` for audio, `ovos-media-video-plugin-vlc` for video) as the
`module` value — this differs from the pip package name (`ovos-media-plugin-vlc`). See [Media
playback: legacy vs. ovos-media](ovos-media.md).

---

## ovos-media-plugin-chromecast

- **GitHub**: [ovos-media-plugin-chromecast](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast)


- **Description**: Cast audio/video to a Chromecast. Ships entry points for **both** the old audio service and [ovos-media](https://github.com/OpenVoiceOS/ovos-media) (`opm.media.audio` / `opm.media.video`).

```bash
pip install -U --pre ovos-media-plugin-chromecast
```

!!! warning "Alpha channel only"
    The stable release of this plugin requires `ovos-plugin-manager` below 3.0, and `ovos-media`
    requires 3.1 or later. The legacy `ovos-audio` service does not load the stable release either:
    its entry point names a class, and the service needs a module with a `load_service` or
    `autodetect` function. For both services, install the prerelease with
    `pip install -U --pre ovos-media-plugin-chromecast`.

Each entry needs an `identifier`, the name that the Chromecast announces on the network. Without
it, the backend does not load. `ovos-chromecast-autoconfigure` finds the devices and writes the
entries to `mycroft.conf`:

```bash
ovos-chromecast-autoconfigure
```

It writes `ovos-media` audio and video entries for each device. It writes a legacy entry for the
default device that you select.

Then [select the backend](#select-a-backend). See [Media playback: legacy vs. ovos-media](ovos-media.md).

---

## ovos-ocp-audio-plugin

- **GitHub**: [ovos-ocp-audio-plugin](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin)


- **Description**: The legacy **"old audio service"** OCP backend. It combines the play queue, the player state machine, MPRIS and the GUI into a single `ovos-audio` `AudioBackend`. The [OCP pipeline](ocp-pipeline.md) does the search. Warning: deprecated but still shipped and enabled by default (`enable_old_audioservice: true`). The standalone [ovos-media](ovos-media.md) daemon supersedes it. See the dedicated **[OCP Audio Plugin](ocp-audio-plugin.md)** page for the full background, configuration, and migration path.

---

## ovos-plugin-vlc

- **PyPI**: [ovos-plugin-vlc](https://pypi.org/project/ovos-plugin-vlc) (legacy package, no separate source repository, superseded by [ovos-media-plugin-vlc](#ovos-media-plugin-vlc))


- **Description**: VLC `AudioBackend` for the **old audio service** (`mycroft.plugin.audioservice`). For the [ovos-media](ovos-media.md) backend use [ovos-media-plugin-vlc](#ovos-media-plugin-vlc).

```bash
pip install ovos-plugin-vlc
```

Then select it in your audio/media backend config. See [Media playback: legacy vs. ovos-media](ovos-media.md).

---

## ovos-media-plugin-mplayer

- **GitHub**: [ovos-media-plugin-mplayer](https://github.com/OpenVoiceOS/ovos-media-plugin-mplayer)


- **Description**: MPlayer audio/video playback. Ships entry points for both
  [ovos-media](https://github.com/OpenVoiceOS/ovos-media) (`opm.media.audio` / `opm.media.video`)
  and the old audio service (`mycroft.plugin.audioservice`, type `ovos_mplayer`).

```bash
pip install -U --pre ovos-media-plugin-mplayer
```

The plugin runs the `mplayer` program. Install it on the system, for example with
`apt install mplayer`. Video playback needs a display.

Then [select the backend](#select-a-backend). See [Media playback: legacy vs. ovos-media](ovos-media.md).

---

## ovos-media-plugin-mpv

- **GitHub**: [ovos-media-plugin-mpv](https://github.com/OpenVoiceOS/ovos-media-plugin-mpv)
  (PyPI publishes under the same name; the pre-rename `ovos-audio-plugin-mpv` package still
  exists but stopped at 0.2.1 and lacks the dual-target backend).


- **Description**: MPV audio/video playback. Ships entry points for both
  [ovos-media](https://github.com/OpenVoiceOS/ovos-media) (`opm.media.audio` / `opm.media.video`)
  and the old audio service (`mycroft.plugin.audioservice`, type `ovos_mpv`).

```bash
pip install -U --pre ovos-media-plugin-mpv
```

The plugin controls the `mpv` program. Install it on the system, for example with
`apt install mpv`. Video playback needs a display.

Then [select the backend](#select-a-backend). See [Media playback: legacy vs. ovos-media](ovos-media.md).

---

## ovos-media-plugin-ffplay

- **GitHub**: [ovos-media-plugin-ffplay](https://github.com/OpenVoiceOS/ovos-media-plugin-ffplay)


- **Description**: ffplay-based audio playback backend. Ships entry points for both
  [ovos-media](https://github.com/OpenVoiceOS/ovos-media) (`opm.media.audio`, class
  `FFPlayOCPAudioService`) and the old audio service (`mycroft.plugin.audioservice`, type
  `ovos_ffplay`). Direct programmatic access is available via `FFPlayAudioPlayer`.

```bash
pip install -U --pre ovos-media-plugin-ffplay
```

A good default for a headless box: it only needs `ffmpeg`/`ffplay` on the `PATH`, which most
systems already have or can install with a single package (`apt install ffmpeg`), with no
separate native binding to install (unlike [ovos-media-plugin-vlc](#ovos-media-plugin-vlc)
above).

Then [select the backend](#select-a-backend). See [Media playback: legacy vs. ovos-media](ovos-media.md).

---

## ovos-media-plugin-cli

- **GitHub**: [ovos-media-plugin-cli](https://github.com/OpenVoiceOS/ovos-media-plugin-cli)


- **Description**: Generic command-line playback backend. Shells out to any CLI media
  player. With an explicit `command` set (e.g. `"mpv --no-terminal"`, `"ffplay -nodisp
  -autoexit"`), it appends the track URI as the final argument. With no `command` set it
  auto-detects the best available player for the platform (`sox`/`play` preferred, then
  `mpg123`/`paplay`/`aplay` on Linux, `afplay` on macOS). Pause/resume use process signals
  (`SIGSTOP`/`SIGCONT`). Ships entry points for both ovos-media (`opm.media.audio`, class
  `CLIAudioService`) and the old audio service (`mycroft.plugin.audioservice`, type
  `ovos_cli`).

The backend accepts `file` and `http` URIs. It accepts `https` URIs only when the sox `play`
program is on the `PATH`, also when `command` names another player. Install sox to play `https`
streams.

The legacy entry point also serves the types `cli`, `simple`, `ovos_simple` and
`ovos_audio_simple`. The default `mycroft.conf` has a `simple` entry of type
`ovos_audio_simple`, and this package serves it in place of `ovos-audio-plugin-simple`.

!!! warning "Alpha channel only"
    `ovos-media-plugin-cli` has no stable release on PyPI, so it installs from the prerelease
    channel alone:

    ```bash
    pip install -U --pre ovos-media-plugin-cli
    ```

[Select the backend](#select-a-backend). You can set the `command` key to
a specific CLI player. See [Media playback: legacy vs. ovos-media](ovos-media.md).

---

## ovos-media-plugin-mass

- **GitHub**: [ovos-media-plugin-mass](https://github.com/OpenVoiceOS/ovos-media-plugin-mass)
- **Description**: Hands playback off to a [Music Assistant](https://music-assistant.io/) server
  instead of playing the stream directly. It registers under both `opm.media.audio`
  (`ovos-media`) and the legacy `mycroft.plugin.audioservice` group (old `ovos-audio`), each
  with the same Music Assistant client. Play and pause go through the Music Assistant queue API,
  and stop and seek go through its player API. On the legacy `ovos-audio` service, `next()` and
  `previous()` also go through the queue API.
  The reverse direction, Music Assistant playing on an OVOS device, is [ovos-ma-player](https://pypi.org/project/ovos-ma-player/), a Music Assistant player provider.

```bash
pip install -U --pre ovos-media-plugin-mass
```

The plugin needs Python 3.12 or later. `ovos-mass-autoconfigure` writes an `ovos-media` entry for
each Music Assistant player to `mycroft.conf`, except the players of the `builtin_player` provider.
Only the entry of the default player that you select is `active`. It also writes a legacy entry
for that player.

You can also write an entry by hand. `url` and `identifier` (the Music Assistant `player_id`) are
required. Music Assistant 2.7 and later also needs `token`:

```json
{
  "media": {
    "audio_players": {
      "living-room": {
        "module": "ovos-media-audio-plugin-mass",
        "url": "http://192.168.1.100:8095",
        "identifier": "<player_id>",
        "token": "<api token>"
      }
    }
  }
}
```

For legacy `ovos-audio`, put the same `url`, `identifier` and `token` keys in an `Audio.backends`
entry with `"type": "ovos_mass"`. The backend accepts `library://` URIs. Set `force_enable_http`
to also accept `http` and `https` URIs, and `force_enable_spotify` to also accept `spotify` URIs.

Then [select the backend](#select-a-backend). See [Media playback: legacy vs.
ovos-media](ovos-media.md).

---

## ovos-media-plugin-mpris

- **Status**: unpublished. No public repository or PyPI package exists, so you cannot install it.
- **Description**: Drives an already-running external MPRIS player (e.g. a desktop media app)
  rather than playing the stream itself. `opm.media.audio` (`ovos-media`) and
  `mycroft.plugin.audioservice` (legacy), audio only. Complements (but is separate from)
  `ovos-media`'s own MPRIS exporter/reflector — see [MPRIS Integration](ovos-media-mpris.md).

---

## ovos-media-classifier

- **GitHub**: [ovos-media-classifier](https://github.com/OpenVoiceOS/ovos-media-classifier)


- **Description**: Classifies an utterance's media intent and extracts entities (artist,
  title, station, …) ahead of stream resolution. Several backends are available depending on
  installed extras. `KeywordMediaClassifier` (bundled locale keyword lists) is the always-available
  default, with `EmbeddingMediaClassifier`, `HybridMediaClassifier`, `OnnxMediaClassifier`, an
  Aho-Corasick exact-entity-list matcher (`AhocorasickMediaClassifier`, `[ner]` extra), and a
  `metadatarr`-backed classifier (`MetadatarrMediaClassifier`) as optional upgrades. Every backend
  is importable from the top-level package. The optional ones resolve lazily so their extras are
  only touched when actually used.

```bash
pip install -U --pre ovos-media-classifier          # keyword backend only
pip install -U --pre ovos-media-classifier[ner]     # adds the Aho-Corasick NER backend
```

```python
from ovos_media_classifier import KeywordMediaClassifier, load_media_classifier
```

The `[ner]` extra adds `AhocorasickMediaClassifier` (in `ovos_media_classifier.ahocorasick`), a gazetteer/entity-list backend built on Aho-Corasick matching.

!!! note
    The `[ner]` extra's "NER" is exact entity-list matching, not statistical named-entity
    recognition: `AhocorasickMediaClassifier` compiles the configured entity lists (your actual
    library: artists, titles, stations) into an Aho-Corasick automaton and matches verbatim. No
    model guesses spans.

The package defines the `opm.media.classifier` entry-point group, and it registers its own
keyword backend there as `ovos-media-classifier-keyword`. The default path of
`load_media_classifier` builds the keyword backend by direct import. An external classifier
registers under the same group, and `media_classifier_plugin` in the config selects it. See the
docstring in `ovos_media_classifier/plugins.py`.

!!! warning "Alpha channel only"
    `ovos-media-classifier` has no stable release on PyPI. The stable `ovos-ocp-pipeline-plugin`
    release does not depend on it and does not read the keys below. Use the prereleases of both
    packages on an alpha-channel system. See [Release Channels](release-channels.md).

The [OCP pipeline](ocp-pipeline.md) reads the classifier keys from
`intents.ovos-ocp-pipeline-plugin.media_classifier` in `mycroft.conf`. When that block is absent,
it reads them from `intents.ovos-ocp-pipeline-plugin` itself.

| Key | Backend | Extra |
|---|---|---|
| `media_classifier_plugin` | an external `opm.media.classifier` plugin | none |
| `media_classifier_onnx_model` | ONNX bundle | `[onnx]` |
| `media_classifier_embedding_router` | embedding router, hybrid with the keyword backend by default | `[onnx]` |
| `media_classifier_entities`, `media_classifier_wordlists` or `media_classifier_ner_csv` | Aho-Corasick entity matching | `[ner]` |

The classifier tries the configured backends in the order of the table. When a backend fails to
load, it logs a warning and tries the next one. The keyword backend is the last choice. The hybrid
embedding router has an online metadata layer. To use it, set
`media_classifier_online_metadatarr: true` and install the `[online]` extra.

---
**Read next:** [GUI Protocol](gui-protocol.md)
**Related:** [Audio Service](audio-service.md) · [Media Service (ovos-media)](ovos-media.md) · [MediaProvider plugins (search)](ovos-media.md#mediaprovider-plugins-replace-ocp-skills) · [OCP Pipeline](ocp-pipeline.md) · [Music Assistant](music-assistant.md) · [OCP Extractors](ocp-plugins.md) · [Choosing Plugins](choosing-plugins.md)
