# OVOS & Music Assistant
<!-- agent-hint
covers: the two directions between OVOS and Music Assistant, with their install steps and permissions
source: OpenVoiceOS/ovos-media-provider-mass:ovos_media_provider_mass/__init__.py, OpenVoiceOS/ovos-media-plugin-mass:ovos_media_plugin_mass/autoconfigure.py, OpenVoiceOS/ovos-media-plugin-mass:ovos_media_plugin_mass/media.py, OpenVoiceOS/ovos-media-plugin-mass:ovos_media_plugin_mass/audio.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-media:ovos_media/player/handlers.py, JarbasHiveMind/hivemind-homeassistant:docs/permissions.md, JarbasHiveMind/hivemind-homeassistant:tests/entities.json, JarbasHiveMind/HiveMind-core:hivemind_core/scripts.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ovos-media.md
-->

!!! abstract "In a nutshell"
    OVOS and [Music Assistant](https://music-assistant.io/) (MA) are two different
    open-source projects. OVOS can use an MA server as a media backend. An OVOS device that
    runs [`hivemind-core`](https://github.com/JarbasHiveMind/HiveMind-core) can also be a
    playback endpoint that MA streams to, through Home Assistant. There is no
    single combined install; pick the direction that matches what you want.

| Direction | What it does | Status |
|---|---|---|
| **OVOS plays media through MA** | An OVOS assistant searches and plays music/radio/podcasts via a running Music Assistant server | Both pieces public and on PyPI as alpha releases (see below) |
| **MA streams to an OVOS device** | Music Assistant sees an OVOS-powered device as a playback endpoint, and streams music from the Music Assistant library to it | Via `hivemind-core` on the device, the [`hivemind-homeassistant`](https://github.com/JarbasHiveMind/hivemind-homeassistant) integration, and MA's [Home Assistant player support](https://music-assistant.io/player-support/home-assistant/); see below |

---

## Direction 1: OVOS plays media through Music Assistant

Two pieces work together, all named after the [OCP media stack](ovos-media.md):

- **[`ovos-media-provider-mass`](https://github.com/OpenVoiceOS/ovos-media-provider-mass)**
  (public, PyPI): the catalog/search half, loaded by the [OCP pipeline](ocp-pipeline.md#mediaprovider-plugins).
  Registers under `opm.media.provider` as `music_assistant`.
- **[`ovos-media-plugin-mass`](https://github.com/OpenVoiceOS/ovos-media-plugin-mass)**:
  the playback backend for [`ovos-media`](ovos-media.md). Hands playback off to the MA
  server itself. Its `next()`/`previous()` on the legacy `AudioBackend` interface
  delegate to the Music Assistant queue API (see
  [Legacy Compatibility](ovos-media-compat.md)).

[`ovos-skill-music-assistant`](https://github.com/OpenVoiceOS/ovos-skill-music-assistant),
the OCP skill that `ovos-media-provider-mass` replaces, is **archived**.
Install `ovos-media-provider-mass` and `ovos-media-plugin-mass` instead. See
[MediaProvider plugins](ovos-media.md#mediaprovider-plugins-replace-ocp-skills) for the
full replacement table.

### Install and configure

!!! warning "Alpha channel only"
    Run these packages on an OVOS stack from the alpha channel.
    `ovos-media-plugin-mass` needs `ovos-plugin-manager` 3.2.4a1 or later. The stable
    `ovos-core` and `ovos-audio` accept only releases below 3.

    Both Music Assistant packages need Python 3.12 or later. Install them into the environment
    that runs `ovos-core` and the media service (`ovos-audio` or `ovos-media`). The OCP pipeline
    must be release 1.5.8a1 or later, which loads MediaProvider plugins and accepts
    `ovos-plugin-manager` 3.

    ```bash
    pip install -U --pre "ovos-ocp-pipeline-plugin>=1.5.8a1" ovos-media-provider-mass ovos-media-plugin-mass
    ovos-mass-autoconfigure --url http://<ma-host>:8095 --token <token>
    ```

`ovos-mass-autoconfigure` writes the playback settings to `mycroft.conf`:

- `ovos-media` gets one backend for each MA player, except the `builtin_player` players.
  Only the default player is active.
- The legacy `ovos-audio` service gets a backend for the default player only.

If the server has more than one player, the command asks for the default. You can also give
it with `--default`.

The command does not configure the search half. Add the server to the OCP pipeline
configuration:

```json
{
  "intents": {
    "ovos-ocp-pipeline-plugin": {
      "media_providers": {
        "music_assistant": {
          "url": "http://<ma-host>:8095",
          "token": "<token>"
        }
      }
    }
  }
}
```

`url` is required. Without it, the search returns no results. Music Assistant 2.7 and later
also needs the token.

## Direction 2: Music Assistant streams to an OVOS device

!!! info "Via Home Assistant, not a direct OVOS↔MA link"
    This path goes through Home Assistant: **Home Assistant is the HiveMind client**,
    not the OVOS device. It connects to whatever runs `hivemind-core` on the OVOS side
    and drives it as an admin, so it can trigger playback on the device's real
    `"default"` session rather than an isolated one. Music Assistant then sees the
    resulting HA entity as a playback endpoint. On this path, HiveMind and
    Music Assistant do not connect to each other directly.

The OVOS side runs `hivemind-core` plus whatever agent answers `ovos.common_play.*`,
since it's the same bus messages regardless of what runs behind it. Two options:

- A full **[`hivemind-ovos-agent-plugin`](https://github.com/JarbasHiveMind/hivemind-ovos-agent-plugin)**
  node ([Remote agents](hivemind-agents.md)): a complete
  `ovos-core` install exposed over HiveMind. Heavier, but you get the whole assistant,
  not just playback.
- **[`hivemind-player-protocol`](https://github.com/JarbasHiveMind/hivemind-media-player)**:
  a lighter HiveMind agent plugin for when you only want playback and don't want to run
  full `ovos-core`. It embeds [`ovos-media`](ovos-media.md) for playback and uses `ovos-audio` only for TTS.

For the full assistant, follow
[Expose an OVOS install](hivemind-agents.md#quickstart-expose-an-ovos-install). For the
playback-only device, install the server and the player. You need Python 3.11 or later.

!!! warning "Alpha channel only"
    Install with `--pre`. `hivemind-player-protocol` has only prereleases, and its
    requirements conflict with those of the stable `hivemind-core`.

    ```bash
    pip install -U --pre hivemind-core "hivemind-player-protocol[extras]" "ovos-phal-plugin-alsa>=0.1.9a1"
    ```

The `extras` set installs the VLC playback plugin and `ovos-PHAL`.
`ovos-phal-plugin-alsa` is the PHAL plugin that handles the volume messages. Then do these
steps:

1. Select the player as the agent, as
   [A remote media renderer](hivemind-agents.md#a-remote-media-renderer-hivemind-player-agent-plugin)
   shows.
2. Configure TTS and the playback backend, as the
   [`hivemind-media-player` README](https://github.com/JarbasHiveMind/hivemind-media-player)
   shows.
3. Start the server with `hivemind-core listen`.

Home Assistant needs an **admin** client to reach the device's real `"default"` session
instead of an isolated one translated away from it (see
[Session isolation between clients](hivemind-agents.md#session-isolation-between-clients)).
The server also refuses each message type that you do not allow, from an admin too.

On the server, create the client with one `--allow` option for each message type. Copy the
command from
[Permissions](https://github.com/JarbasHiveMind/hivemind-homeassistant/blob/dev/docs/permissions.md#add-the-client).
That command covers each device type of the integration. The Media Player type sends no
skills status, listener or GUI messages, so you can remove those `--allow` lines. To remove
a control, such as reboot or SSH, do not allow its type.

In Home Assistant 2024.6.0 or later, add
`https://github.com/JarbasHiveMind/hivemind-homeassistant` to HACS as a custom repository of
category *Integration*. Install **HiveMind**, and restart Home Assistant.

[`hivemind-homeassistant`](https://github.com/JarbasHiveMind/hivemind-homeassistant)
connects to `hivemind-core` with the access key and password of that client. Once you pick
"Media Player" as the device type in the HA config flow, it exposes the device as a
`media_player` entity plus a `notify` entity for TTS.

Once that entity exists, set up the Music Assistant side. See
[Home Assistant players](https://music-assistant.io/player-support/home-assistant/) in the
Music Assistant documentation. Music Assistant can then browse your library and stream to the
device. No more configuration is necessary on the OVOS side.

---
**Related:** [ovos-media](ovos-media.md) · [Media plugins](media-plugins.md#ovos-media-plugin-mass) · [HiveMind](hivemind-agents.md) · [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/) · [Home Assistant](home-assistant.md)
