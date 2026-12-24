!!! info "What OCP means here"
    "OCP" names several different things in OVOS. Know which one a page is about:

    - **The OCP pipeline plugin**
      ([`ovos-ocp-pipeline-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin)):
      matches utterances like "play some jazz" to a media request.
      See [OCP Pipeline](ocp-pipeline.md).
    - **The OCP skill base class**: `OVOSCommonPlaybackSkill`, from
      [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop). Use it for a skill
      that is itself the playable media, such as a game. See [OCP Skills](ocp-skills.md).
    - **OCP stream extractor plugins** (entry point group `opm.ocp.extractor`): turn a URL
      into a playable stream. See [OCP Plugins](ocp-plugins.md).
    - **The legacy OCP audio plugin**
      ([`ovos-plugin-common-play`](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin)):
      the default playback engine running inside `ovos-audio`.
      See [The OCP Audio Plugin](ocp-audio-plugin.md). Its planned replacement is
      [`ovos-media`](ovos-media.md).

!!! warning "Alpha channel only"
    A catalog of external media is a
    [MediaProvider plugin](ocp-pipeline.md#mediaprovider-plugins), not a skill. The OCP
    pipeline of a stable install does not load MediaProvider plugins.
