# Troubleshooting Media and Playback

<!-- agent-hint
covers: media search, stream start and audio output faults
source: OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/media_provider.py, OpenVoiceOS/ovos-media:ovos_media/player/__init__.py, OpenVoiceOS/ovos-media:ovos_media/player/events.py, OpenVoiceOS/ovos-media:ovos_media/media_backends/base.py, OpenVoiceOS/ovos-audio:ovos_audio/audio.py, OpenVoiceOS/ovos-ocp-audio-plugin:ovos_plugin_common_play/ocp/player.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: troubleshooting.md
-->

!!! abstract "In a nutshell"
    The deep dive for Stage 7 of [Troubleshooting & Debugging](troubleshooting.md)
    covers what to check when a media request ("play some jazz") matched but nothing plays:
    empty search results, stream extraction failures, and audio-sink problems. For hardware-level
    mic/speaker checks, see [Troubleshooting → Prove the microphone and speaker
    work](troubleshooting.md#prove-the-microphone-and-speaker-work) instead.

**Log:** `skills.log` (the search, in `ovos-core`), then `audio.log` (playback, in `ovos-audio`)
or `media.log` (playback, in `ovos-media` if enabled). **Bus filter:**
`ovos.common_play.search.*`, `ovos.common_play.query` / `ovos.common_play.query.response`,
`ovos.common_play.status`

This stage only applies to media requests ("play some jazz", "next song"), not plain spoken
answers. It starts once [Stage 4](troubleshooting.md#stage-4-which-pipeline-stage-matched-or-didnt)
has already matched the utterance to the [OCP pipeline](ocp-pipeline.md)
(`ovos-ocp-pipeline-plugin-high` / `-medium` / `-low`). If OCP never claims the utterance at all,
that is a Stage 4 problem, not a Stage 7 one: check the pipeline miss log described there first.

OCP takes a control command ("next song", "pause", "resume") only when its player is active
(playing or paused). Otherwise the utterance goes to the next pipeline stage. `skills.log` then
shows a line that starts with `Ignoring OCP`, for example
`Ignoring OCP intent match next, OCP Virtual Player is not active`.

---

## (a) Search found nothing

Once OCP classifies the utterance as a playback request, it searches the installed media sources.
It emits `ovos.common_play.query` to the [OCP-enabled media skills](ocp-skills.md) and collects
their `ovos.common_play.query.response` results. If no source gives a usable result, OVOS says
that it does not know how to play the request. If no media source is installed, OVOS says that it
has no media skills.

!!! warning "Alpha channel only"
    [MediaProvider plugins](ovos-media.md#mediaprovider-plugins-replace-ocp-skills)
    (`opm.media.provider`) replace OCP search skills. The
    [OCP pipeline](ocp-pipeline.md#mediaprovider-plugins) runs them in its own process and merges
    their results with the results of OCP skills. A stable install searches OCP skills only.

    Providers need a prerelease of
    [`ovos-ocp-pipeline-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin). Install
    a provider for the catalog that you want, for example
    [`ovos-media-provider-youtube-music`](https://github.com/OpenVoiceOS/ovos-media-provider-youtube-music)
    or [`ovos-media-provider-local`](https://github.com/OpenVoiceOS/ovos-media-provider-local):

    ```bash
    pip install -U --pre -U ovos-ocp-pipeline-plugin ovos-media-provider-youtube-music
    ```

    Checks for providers:

    - Is a provider loaded? `skills.log` shows `Loaded N MediaProvider plugins` when the pipeline
      starts.
    - Is a provider disabled? `media_providers.<name>.enabled: false` turns one provider off.
      `<name>` is the entry-point name of the provider, for example `local`.
      `intents.ovos-ocp-pipeline-plugin.media_providers.enabled: false` turns all providers off.
    - Are the provider settings read? A `media_providers` block in
      `intents.ovos-ocp-pipeline-plugin` replaces the top-level `media_providers` block of
      `mycroft.conf`.
    - Did a provider fail? Search `skills.log` for `MediaProvider '<name>' search failed` or
      `MediaProvider search timed out`.
    - What did the providers return? OCP sends `ovos.common_play.query` only to OCP skills. With
      providers only, you see no query on the bus. At `DEBUG` level, `skills.log` shows
      `MediaProviders returned N results`.

Checks:

- Is a media source installed and loaded? A source is a catalog: with none installed, there is
  nothing to search. See [Media Skills (OCP)](ocp-skills.md).
- Watch the search live in [`ovos-busmon`](troubleshooting-bus.md). Filter by
  `ovos.common_play.search.*` to confirm that the search started and ended. Filter by
  `ovos.common_play.query*` to see which skills answered, and with what results.
- Did OCP drop the results? Set the log level to `DEBUG` (see
  [Turning up log detail](troubleshooting.md#turning-up-log-detail)) and search `skills.log` for
  `filtered`. OCP drops these results:
    - a result with a confidence below `min_score` (shipped value 40)
    - a result of a different media type (`filter_media`)
    - a result with a URI that names a stream extractor that is not installed (`filter_SEI`)
    - a result that is not audio, when no OCP player answers
- Is the source blacklisted? OCP skips a result from a source that is in the `blacklisted_skills`
  list of the session.
- Reproduce it without speech: `ovos-say-to "play some jazz"` (see
  [Troubleshooting Stage 3](troubleshooting.md#stage-3-did-stt-produce-text)), then check
  `skills.log`.

The filter keys are in `intents.ovos-ocp-pipeline-plugin`. See
[OCP Pipeline: search and result filtering](ocp-pipeline.md#search-and-result-filtering).

---

## (b) A result was found but the stream never starts

A search result is only a candidate URI. OCP plays a direct stream or a local file as it is. For
other results, such as a web page link, a [stream extractor](ocp-plugins.md) has to resolve the
URI to the real, directly-playable stream before OCP can play it (this is
what the `ovos-ocp-*-plugin` packages do, for example
[`ovos-ocp-youtube-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin) or
[`ovos-ocp-bandcamp-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-bandcamp-plugin)). If the
extractor is misconfigured, or the remote service changes, extraction fails and playback does not
start.

A missing extractor can have a different symptom. When the result URI names the extractor (for
example `youtube//...`), OCP drops the result during the search (`filter_SEI`), and you see case
(a). OCP does not drop a plain `http` or `https` link, a playlist, or a result that names its
extractor in the `extractor_id` field. For those results, the failure shows at playback.

Check `audio.log` (the [audio service](audio-service.md), which hosts the OCP audio plugin by
default) for an extractor exception around the time of the request. If
[`ovos-media`](ovos-media.md) is enabled, check `media.log`. See
[OCP Plugins Reference](ocp-plugins.md) for which extractor handles which source. Confirm that
the right one is installed for the kind of link that the source returned.

---

## (c) Audio plays on the wrong output, or not at all

If a stream extracted fine but nothing (or the wrong device) makes sound, this is the same class
of problem as [Troubleshooting Stage 6](troubleshooting.md#stage-6-did-tts-speak)'s audio sink
failure, not a media-specific bug:

- Run the hardware and mixer checks in [Troubleshooting → Prove the microphone and speaker
  work](troubleshooting.md#prove-the-microphone-and-speaker-work) (`aplay -l`, `alsamixer`,
  `wpctl status` / `pactl list short sinks`) to confirm the speaker is present, unmuted, and set
  as the default sink.
- Check the OCP backend's audio configuration: the `preferred_audio_services` order it uses to
  pick a lower-level backend (shipped default `mpv`, `vlc`, `simple`), described in [OCP Audio
  Plugin](ocp-audio-plugin.md#configuration). OCP asks for the first name in that list that is
  configured in `Audio.backends`.
    - If no name in the list is configured, OCP logs
      `Preferred audio service backend not installed` and asks for `simple`.
    - `ovos-audio` uses that backend if it can play the URI. If not, it uses the
      `default-backend`, or any loaded backend that can play the URI. So audio can play on a
      backend that you did not expect.
    - When no loaded backend can play the URI, `audio.log` shows `No service found for uri_type`.

!!! warning "Alpha channel only"
    [`ovos-media`](ovos-media.md) has prerelease versions only. The `Audio.backends.OCP` section
    applies only to `ovos-audio`. With `ovos-media`, check `media.preferred_audio_services` and
    `media.audio_players` in [its configuration](ovos-media.md#configuration). In `media.log`,
    `No audio backends loaded` means that the daemon loaded no audio backend.
    `matches no loaded backend` means that no loaded backend has that name or alias. The name in
    the preferred list is wrong, or its plugin did not load. The plugin can be absent, disabled or
    broken. A plugin for a remote device also needs an entry in `media.audio_players`.

In [`ovos-busmon`](troubleshooting-bus.md), filter by `ovos.common_play.player.state`
(0 stopped, 1 playing, 2 paused). A value of 1 means that the player sent the stream to a
backend. It does not show that the backend plays it. So also filter by
`ovos.common_play.media.state`:

- A media state of 8 (`INVALID_MEDIA`) means that the stream could not be played, even if the
  player state showed 1 before it. With `ovos-audio`, a failed extractor can show this pattern:
  OCP sends the unresolved URI to the audio service, and no backend can play it. See (b) above.
- A player state of 1 with no `INVALID_MEDIA` and no sound points to the audio output.
- A player state that never shows 1 points to the search, (a) above, or to a stream extractor, (b)
  above. With `ovos-audio`, a missing extractor can give this pattern: search `audio.log` for
  `stream extractor not installed`. With `ovos-media`, a failed extractor can also give it.

---
**Read next:** [Troubleshooting & Debugging](troubleshooting.md)
**Related:** [OCP Pipeline](ocp-pipeline.md) · [MediaProvider plugins](ovos-media.md#mediaprovider-plugins-replace-ocp-skills) · [OCP Plugins Reference](ocp-plugins.md) · [OCP Audio Plugin](ocp-audio-plugin.md) · [ovos-media](ovos-media.md) · [Media Playback Plugins](media-plugins.md)

**Source:** [ovos-ocp-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin) · [ovos-audio](https://github.com/OpenVoiceOS/ovos-audio) · [ovos-media](https://github.com/OpenVoiceOS/ovos-media) · [ovos-ocp-audio-plugin](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin)
