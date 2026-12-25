# The OCP Audio Plugin (`ovos-plugin-common-play`)

<!-- agent-hint
covers: the legacy OCP audio plugin, its config block, MPRIS, standalone mode and its relation to ovos-media
source: OpenVoiceOS/ovos-ocp-audio-plugin:ovos_plugin_common_play/__init__.py, OpenVoiceOS/ovos-ocp-audio-plugin:ovos_plugin_common_play/launcher.py, OpenVoiceOS/ovos-ocp-audio-plugin:ovos_plugin_common_play/ocp/player.py, OpenVoiceOS/ovos-ocp-audio-plugin:ovos_plugin_common_play/ocp/mpris.py, OpenVoiceOS/ovos-audio:ovos_audio/audio.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ovos-media.md
-->

!!! abstract "In a nutshell"
    **OCP** ("OVOS Common Play") is the voice media player behind "play some jazz" or "play the
    news". It ships as a plugin for the legacy [audio service](audio-service.md): the package
    `ovos-plugin-common-play`, which registers as an *audio backend* called `ovos_common_play`.
    This is the **default** way OVOS plays media. It still works and is enabled out of
    the box, but it is **legacy**. The sections below explain what the OCP audio plugin is,
    why it lives inside the audio service, and how [`ovos-media`](ovos-media.md) relates to it. For the *intent*
    side of OCP (deciding that "play X" is a media request) see the
    [OCP Pipeline](ocp-pipeline.md); for the sources that supply results see
    [MediaProvider plugins](ocp-pipeline.md#mediaprovider-plugins) and [OCP Skills](ocp-skills.md).

!!! warning "Alpha channel only"
    [ovos-media](ovos-media.md) is the planned replacement for the legacy audio service. It is a
    proof of concept and has only prereleases.

--8<-- "snippets/what-ocp-means.md"

---

## What it is

The **OCP audio plugin** is OCP packaged as a classic [audio service](audio-service.md) backend.
The pieces:

- **Package / repo:** [`ovos-ocp-audio-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin)
  (PyPI name `ovos-plugin-common-play`, import name `ovos_plugin_common_play`).
- **Entry point:** registers in the legacy `mycroft.plugin.audioservice` group under the type
  name **`ovos_common_play`**.
- **What it does:** the full OCP player. It receives the chosen media (search results gathered
  by the [OCP pipeline](ocp-pipeline.md) from [MediaProvider plugins](ocp-pipeline.md#mediaprovider-plugins)
  and [OCP skills](ocp-skills.md)), then:
  1. manages the now-playing queue and player state,
  2. runs [stream extractors](ocp-plugins.md),
  3. can expose the player over [MPRIS](#mpris) (off by default), and
  4. drives the actual audio output through a lower-level audio backend (`mpv`, `vlc`, or
     `simple` in the shipped default order).

!!! warning "Alpha channel only"
    Only the prerelease of `ovos-ocp-pipeline-plugin` loads MediaProvider plugins. Its stable
    releases search OCP skills and do not load these plugins. Install the prerelease with
    `pip install -U --pre ovos-ocp-pipeline-plugin`.

```mermaid
flowchart TD
    A["OCP pipeline<br/>search results"] --> B["OCP audio plugin"]
    B --> C["Queue +<br/>player state"]
    C <--> E["MPRIS control<br/>(off by default)"]
    C --> D["Stream extractors"]
    D --> F["Audio backend<br/>mpv / vlc / simple"]
```

*Diagram:* Search results go into the OCP audio plugin, which holds the queue and the player state. The stream extractors resolve each track, and an audio track then goes to an audio backend. MPRIS is a control interface on the player, not a playback output.

OCP is a *coordinator*, not an audio codec: it does the voice/queue/MPRIS logic and then hands
the raw stream to one of the simple audio backends to make sound.

---

## Background: why OCP is an "audio service plugin"

OCP predates OVOS as a standalone project. It was first built for **mycroft-core**, which was
not extensible enough to add a real media player cleanly. At the time the **only** way to
intercept playback requests (and to sync with the GUI for things like video) was the audio
service, which had one job (play a sound file) and loaded small *audio backend* plugins (a VLC
backend, an mpv backend) to do it. The only extension point for "something that plays media" was
therefore the `mycroft.plugin.audioservice` group.

So OCP was bolted on as a **hack**: it registered itself as **the** audio backend (the
`ovos_common_play` type, set as the default backend), **captured** every playback request, and
then **delegated** the actual sound output back to a real audio backend.
Messy, but it slotted into the machinery that existed. The result was a **monolith**: a single
plugin doing *everything*, including NLP/intent matching, cross-skill search, the player state
machine, and MPRIS.

Since OVOS became its own project that monolith has been **split apart, repo by repo, and
properly integrated** into OVOS: intent matching moved to the [OCP pipeline](ocp-pipeline.md),
stream resolution to [stream-extractor plugins](ocp-plugins.md), shared types to `ovos-utils`,
and so on. [`ovos-media`](ovos-media.md) is the **final step**. It gives the media player itself
a proper home as a standalone service instead of masquerading as an audio backend inside
[`ovos-audio`](audio-service.md).

!!! note "This is *media* playback, not TTS/sound playback"
    The OCP audio plugin (and the `ovos-media` daemon) handles **media**
    playback only: music, podcasts, video, streams. The spoken-response and sound-effect
    playback queue inside [`ovos-audio`](audio-service.md) is a **separate subsystem** that is
    unaffected: turning OCP off (or switching to `ovos-media`) does not change how TTS or
    notification sounds are played.

---

## Status: legacy, but the default {#status-today-legacy-but-the-default}

The OCP audio plugin is **still the default media playback path**:

- It is installed as part of [`ovos-audio`](audio-service.md)'s `extras` extra
  (`pip install ovos-audio[extras]`, which pulls in `ovos_plugin_common_play[extractors]`), so most installs already have it.
- The default config ships with **`"enable_old_audioservice": true`**, which turns on the old
  audio service that loads OCP.
- In the default config the `"OCP"` backend (`type: ovos_common_play`) is `active`.

So unless you have explicitly switched to `ovos-media`, your OVOS device is playing media through
this plugin.

!!! warning "Legacy: bug fixes only, no new features"
    `ovos-ocp-audio-plugin` still receives bug fixes, but development goes into
    [`ovos-media`](ovos-media.md).

!!! warning "Alpha channel only"
    In the prerelease of `ovos-plugin-common-play`, a skip backwards in a shuffled queue plays the
    previous track in queue order. The stable releases select a random track of the queue instead.
    On the last track, or with a queue of one track, they select the next search result. Install the
    prerelease with `pip install -U --pre ovos-plugin-common-play`.

!!! warning "Planned removal: breaking"
    This legacy audioservice subsystem, including the OCP backend,
    is planned for removal from `ovos-audio` entirely. Media playback will then live wholly
    in [`ovos-media`](ovos-media.md). To move, follow [OCP to ovos-media](migration-ocp-to-media.md).

---

## Configuration

OCP is configured as a backend under the `Audio` section of [`mycroft.conf`](config.md):

```json
{
  "enable_old_audioservice": true,
  "Audio": {
    "backends": {
      "OCP": {
        "type": "ovos_common_play",
        "preferred_audio_services": ["mpv", "vlc", "simple"],
        "dbus_type": "session",
        "manage_external_players": false,
        "disable_mpris": true,
        "active": true
      }
    }
  }
}
```

`ovos-audio` reads this block by its name, `OCP`. It does not use `type` or `active` to decide if it loads OCP. To keep the legacy audio service and turn off only OCP, set the top-level key `"disable_ocp": true` (default `false`).

- **`preferred_audio_services`**: order in which OCP picks a lower-level audio backend to
  actually emit sound. The shipped `mycroft.conf` sets `["mpv", "vlc", "simple"]`, so that is
  the default under `ovos-audio` (the plugin source carries an unused `OCPPluginConfig` dict with a
  different list, dead code that is never merged into the runtime config).
  OCP stores its settings, this list included, in
  `~/.config/mycroft/apps/ovos.common_play/settings.json`. At the next start it keeps the stored
  order and only appends names from `mycroft.conf` that the stored list does not have. To change the
  order, stop `ovos-audio`, remove `preferred_audio_services` from that file, and set the key in
  `mycroft.conf`.
- **`autoplay`** (default `true`): OCP plays the next track of the queue when a track ends. It
  also skips a track that the audio backend reports as invalid.
- **`merge_search`** (default `true`): a "next" request on the last track of the queue continues
  with the other search results.
- **`dbus_type`** / MPRIS keys: see [MPRIS](#mpris) below.

!!! warning "`default-backend` must not be `"OCP"`"
    The `default-backend` key selects the backend that the legacy audio service uses when a
    `mycroft.audio.service.play` request names no backend. It has no effect on speech or sound
    effects. Its default is `mpv`. OCP has a block under `backends`, but **`"OCP"` is not a
    valid `default-backend` value**. Use `mpv` or another simple backend.

---

## MPRIS

OCP can expose the player over **MPRIS** (the standard Linux D-Bus media-control interface), so
phones, desktops, and physical media keys can see and control playback. The shipped
configuration sets `"disable_mpris": true`, so MPRIS is off by default. Set
`"disable_mpris": false` in the OCP backend block to turn it on.

With MPRIS on, OCP sends Stop to the other MPRIS players that play when it starts its own
playback, also when `manage_external_players` is `false`. With `manage_external_players` set to
`true`, OCP also shows the track of an external player (Spotify, a browser) and lets you control
that player by voice. It also stops the other players when one of them starts.

The `dbus_type` key selects the D-Bus that MPRIS uses: `"session"` (default) or `"system"`.

---

## Standalone mode

Normally [`ovos-audio`](audio-service.md) starts OCP. The package also has an
`ovos-ocp-standalone` console script that runs the OCP player as its own process. The plugin
[documentation](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin/blob/dev/docs/standalone.md)
marks this mode as deprecated.

The standalone process reads its settings from
`~/.config/mycroft/apps/ovos.common_play/settings.json`. It does not read the settings in the
`Audio.backends.OCP` block. Without settings in that file, MPRIS is on and
`preferred_audio_services` is `["vlc", "simple"]`.

The process takes the list of audio backends and `Audio.native_sources` from `mycroft.conf`. For
audio playback it sends `mycroft.audio.service.*` messages, so `ovos-audio` must run with the
legacy audio service.

The script does not check for a running OCP. Start it before `ovos-audio`, or set
`"disable_ocp": true` for `ovos-audio`.

The player does the commands `play`, `pause`, `resume`, `next`, `previous` and `seek` only for the
`default` session. It acts on `ovos.common_play.playlist.play`, `ovos.common_play.search.play` and
`ovos.common_play.skill.play` from each session. But an audio entry from a session other than
`default` does not start.

---

## How `ovos-media` replaces it

[`ovos-media`](ovos-media.md) is the **final step** of the decomposition described
[above](#background-why-ocp-is-an-audio-service-plugin) and the **opt-in** replacement
for this plugin. With the NLP, search, and extraction layers already split out into their own
repos, what remains is the player itself. Instead of cramming it into the audio service,
`ovos-media` gives it a **dedicated media daemon** with a cleaner design:

| | OCP audio plugin (legacy, default) | `ovos-media` (opt-in) |
|---|---|---|
| Where it runs | Inside [`ovos-audio`](audio-service.md) as a `mycroft.plugin.audioservice` backend | Its own service/daemon |
| Player plugins | One bundled player; delegates to `mpv`/`vlc`/`simple` audio backends | Typed plugins on `opm.media.audio` / `opm.media.video` / `opm.media.web` (see [Media Playback](media-plugins.md)) |
| Video / web | Limited | Dedicated audio **and** video **and** web players |
| Status | Enabled by default | Opt-in |

What stays the same: the **search layer is shared**. The [OCP pipeline](ocp-pipeline.md)
(intent matching) and its media sources are used by *both*. The sources are
[MediaProvider plugins](ocp-pipeline.md#mediaprovider-plugins), which replace OCP skills that
search a catalog, and [OCP skills](ocp-skills.md). A game stays an OCP skill, because the skill
is the media. Only the *playback backend* changes. `ovos-media` has no
`mycroft.audio.service.*` bridge of its own: only the legacy audio service of
`ovos-audio` answers these topics. With `"enable_old_audioservice": false`, no service answers them.
When no OCP player is available, the OCP pipeline plugin sends its requests on these topics to the
legacy audio service.

!!! warning "Alpha channel only"
    `ovos-media` is a proof of concept and publishes prerelease versions only. Install it with `pip install -U --pre ovos-media`.

To switch to `ovos-media`: set **`"enable_old_audioservice": false`** in `mycroft.conf` and run
the `ovos-media` daemon. See the [ovos-media](ovos-media.md) page for the full setup and the list
of player plugins.

The switch needs one config key:

```json
{
  "enable_old_audioservice": false
}
```

The OCP intent pipeline serves both backends. The default `mycroft.conf` has
`ovos-ocp-pipeline-plugin-high` and `ovos-ocp-pipeline-plugin-medium` in `intents.pipeline`. If
you set your own `intents.pipeline` list, keep these two entries in it. Your list replaces the
default list, so it must name each matcher that you want.

!!! note "Don't run both at once"
    `enable_old_audioservice: true` (OCP) and a running `ovos-media` daemon both want to own
    media playback. Pick one. When `ovos-media` is in use, the OCP backend config above does
    nothing.

---

*Source code: [OpenVoiceOS/ovos-ocp-audio-plugin](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin).*

---
**Read next:** [OCP Extractors](ocp-plugins.md)
**Related:** [Media Playback Plugins](media-plugins.md) · [OCP Pipeline](ocp-pipeline.md) · [Media Skills (OCP)](ocp-skills.md) · [ovos-media](ovos-media.md)
