# Migrating OCP Config to ovos-media

<!-- agent-hint
covers: moving OCP settings to the ovos-media config section
source: OpenVoiceOS/ovos-media:ovos_media/player/__init__.py, OpenVoiceOS/ovos-media:ovos_media/media_backends/base.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-audio:ovos_audio/audio.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-ocp-audio-plugin:ovos_plugin_common_play/ocp/player.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ovos-media.md
-->

!!! abstract "In a nutshell"
    Deployers and plugin maintainers with OCP settings are affected. The
    separate [`ovos-media`](ovos-media.md) daemon reads its settings from the
    `media` block, and its MPRIS toggle has the opposite polarity. Fix it by
    moving your OCP settings from `Audio.backends.OCP` (or from a root `OCP`
    block) to `media`. Set `enable_mpris: false` if you want MPRIS off.

!!! note "Legacy audioservice and ovos-media are alternatives — pick one"
    Moving to `ovos-media` is an opt-in choice. It takes two steps.
    Set `enable_old_audioservice: false` (the [switch](audio-service.md) that
    turns the legacy half off). Also install and run the separate
    `ovos-media` daemon. The flag alone leaves you with no media playback at
    all. The legacy audioservice stays installed either way, so the switch
    works in both directions (switching back means `true` + stopping
    `ovos-media`). Don't run both at once. See
    [Audio Service](audio-service.md) for the coexistence model this
    migration guide assumes.

!!! warning "Alpha channel only"
    `ovos-media` and [`ovos-media-plugin-mpv`](https://github.com/OpenVoiceOS/ovos-media-plugin-mpv)
    have no stable release. Install the daemon with at least one media backend
    plugin, then start it. `ovos-media` plays nothing without a backend. The
    `mpv` plugin also needs the `mpv` program.

    ```bash
    pip install -U --pre ovos-media ovos-media-plugin-mpv
    ovos-media
    ```

    See [Media Playback Plugins](media-plugins.md) for the other backends.

### OCP → ovos-media config split

`ovos-media` is a separate daemon that takes over media playback from
`ovos-audio`. It reads its settings from the top-level `media` block. It
silently ignores the settings under an `OCP` key.

The MPRIS toggle is `media.enable_mpris`. It has the opposite polarity to
`disable_mpris`. `ovos-media` 2.4.0a2 and later turns MPRIS on unless
`media.enable_mpris` is `false`. In the legacy code, `disable_mpris` is off by
default. The shipped `mycroft.conf` sets `Audio.backends.OCP.disable_mpris` to
`true`, so a stock legacy install has MPRIS off. The same install has MPRIS on
after you move to `ovos-media`. To keep it off, set `media.enable_mpris` to
`false`.

Old, `mycroft.conf`, read by `ovos-media` 0.0.1a18 and earlier:

```json
{"OCP": {"disable_mpris": false}}
```

New, `mycroft.conf`, for `ovos-media` 0.0.1a20 and later:

```json
{"media": {"enable_mpris": true}}
```

The player settings and the MPRIS default depend on the `ovos-media` release:

| `ovos-media` release | Player settings block | MPRIS |
|---|---|---|
| 0.0.1a18 and earlier | `OCP` | on unless `disable_mpris` is `true` |
| 0.0.1a19 | `media` | on unless `enable_mpris` is `true` (inverted test, do not use this release) |
| 0.0.1a20 to 2.4.0a1 | `media` | on only when `enable_mpris` is `true` |
| 2.4.0a2 and later | `media` | on unless `enable_mpris` is `false` |

On the `ovos-audio` side, release 0.0.2a55 and later does not take OCP from the
audio plugin list. `AudioService.find_ocp()` imports `OCPAudioBackend` directly
and gives it the `Audio.backends.OCP` block.

### Move the legacy audio-service settings

The legacy audio service reads its OCP settings from `Audio.backends.OCP`.
`ovos-media` does not read that block. Copy each setting that you changed to the
top-level `media` block.

| `Audio.backends.OCP` | `media` |
|---|---|
| `disable_mpris` | `enable_mpris` (inverted) |
| `manage_external_players` | `manage_external_players` |
| `dbus_type` | `dbus_type` |
| `preferred_audio_services` | `preferred_audio_services` |
| `autoplay` | `autoplay` |
| `merge_search` | `merge_search` |
| `force_audioservice: true` | `playback_mode: "FORCE_AUDIO"` |

Each entry of `preferred_audio_services` is the name or an alias of a loaded
media backend, for example `mpv` or `vlc`.

---
**Read next:** [Updating From Older OVOS](updating-from-older-ovos.md)
**Related:** [ovos-media](ovos-media.md) · [MPRIS](ovos-media-mpris.md) · [OCP Audio Plugin](ocp-audio-plugin.md) · [Media Playback Plugins](media-plugins.md) · [ovos-media Legacy Compatibility](ovos-media-compat.md) · [For Device & Fleet Operators](updating-deployers.md) · [Version-Compatible Skills & Plugins](version-compat-guide.md)
**Source:** [ovos-media](https://github.com/OpenVoiceOS/ovos-media) · [ovos-audio](https://github.com/OpenVoiceOS/ovos-audio)
