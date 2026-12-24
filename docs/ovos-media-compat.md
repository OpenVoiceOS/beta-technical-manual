# ovos-media Legacy Compatibility

<!-- agent-hint
covers: ovos-media bridges for the legacy audio service and CommonPlay
source: OpenVoiceOS/ovos-media:ovos_media/skill.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/ocp.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/legacy.py, OpenVoiceOS/ovos-media-plugin-mass:ovos_media_plugin_mass/audio.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ovos-media.md
-->

!!! abstract "In a nutshell"
    How `ovos-media` and its [OCP pipeline plugin](ocp-pipeline.md) stay compatible with the legacy audio backend and with old-style pre-OCP skills, plus the known architectural coupling issues carried over from that history. For the core `ovos-media` service this extends, see [ovos-media](ovos-media.md). For the legacy audio backend itself, see [Audio Service](audio-service.md).

---

## Legacy Compatibility

### ClassicAudioServiceInterface

By default, the [OCP pipeline plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin)
looks for an OCP player before it starts or controls playback. It sends `ovos.common_play.SEI.get` and waits
1 second for `ovos.common_play.SEI.get.response`. After a player answers, the plugin does not ask
again for that Session.

Two players answer this request:

- [`ovos-media`](https://github.com/OpenVoiceOS/ovos-media).
- The classic [OCP audio plugin](ocp-audio-plugin.md)
  ([`ovos-ocp-audio-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin)) inside
  [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio).

With either player, the pipeline plugin uses the `ovos.common_play.*` bus API.

The pipeline plugin uses the classic audio service in two cases only:

- No OCP player answers.
- `intents.ovos-ocp-pipeline-plugin.legacy` is `true` (default `false`).

It then emits `mycroft.audio.service.*` bus messages through
`ovos_bus_client.apis.ocp.ClassicAudioServiceInterface`, a deprecated class of
[`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client). In this mode the plugin
plays audio results only.

### LegacyCommonPlay Bridge

For skills that use the old Mycroft `CommonPlaySkill` base class (pre-OCP), the pipeline
plugin includes a bridge. The bridge is a separate pipeline stage,
`ovos-ocp-pipeline-plugin-legacy` (class `MycroftCPSLegacyPipeline`), in the same package. See
[OCP Pipeline](ocp-pipeline.md#pipeline-matchers).

The default `intents.pipeline` list does not contain the stage. To enable the bridge, add this ID
to `intents.pipeline`. The stage does nothing when
`intents.ovos-ocp-pipeline-plugin-legacy.legacy_cps` is `false` (default `true`).

The order of the list is important. When an OCP skill is loaded, `ovos-ocp-pipeline-plugin-high`
takes the `play` requests, and a legacy stage after it does not get them. A legacy stage before it
takes those requests, and only `CommonPlaySkill` skills get the search.

!!! warning "Alpha channel only"
    A loaded MediaProvider plugin has the same effect as a loaded OCP skill. The stable release of
    `ovos-ocp-pipeline-plugin` does not load MediaProvider plugins.

The bridge does these steps:

- Emits `play:query` instead of `ovos.common_play.query`


- Collects `play:query.response` from old-style skills


- Emits `play:start` to tell the winning skill to handle playback itself

The bridge is legacy-support code with no confirmed removal date.

---

## Known Coupling Issues

!!! warning "Alpha channel only"
    `ovos-media` and `ovos-media-plugin-mass` have prereleases only. Install them with
    `pip install -U --pre ovos-media` and `pip install -U --pre ovos-media-plugin-mass`.

### OCPVoiceSkill is a skill

`OCPVoiceSkill` in `ovos_media/skill.py` inherits from `OVOSCommonPlaybackSkill`, constructed
separately from the player and given a reference to its `MediaCatalog` (`OCPMediaCatalog` is
an alias of the same class). It is a skill on the bus with the ID
`ovos.common_play.favorites`, so it loads skill infrastructure (settings, locale).

The skill speaks the `ovos-media` dialogs. It registers the "what is playing", shuffle, repeat, like
and seek intents. Its `@ocp_search()` handler returns liked songs and these playlists: Liked
Songs, `Recently Played` and `Most Played`. The two history playlists need `media.history.enabled`
(default `true`). There is no `@ocp_featured_media()` handler.

### Music Assistant next/prev delegate to the queue API

The [Music Assistant](music-assistant.md) audio backend is in
[`ovos-media-plugin-mass`](https://github.com/OpenVoiceOS/ovos-media-plugin-mass). Its
`next()`/`previous()` on the legacy `AudioBackend` interface work. They delegate to Music
Assistant's own queue API through the
[`py-music-assistant`](https://pypi.org/project/py-music-assistant/) client: `next()` calls
`queue_command_next()` and `previous()` calls `queue_command_previous()`. The backend does not implement track skipping itself.

---
**Read next:** [ovos-media HiveMind: multi-session gating](ovos-media.md#hivemind-multi-session-gating)
**Related:** [ovos-media](ovos-media.md) · [OCP Pipeline](ocp-pipeline.md) · [ovos-media OCP Pipeline Plugin](ovos-media-pipeline.md) · [OCP Audio Plugin](ocp-audio-plugin.md) · [Audio Service](audio-service.md) · [ovos-media MPRIS Integration](ovos-media-mpris.md) · [Music Assistant](music-assistant.md) · [Migrating OCP Config to ovos-media](migration-ocp-to-media.md) · [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/)
