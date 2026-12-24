# Migrating Audio-Transformer Priority Values

<!-- agent-hint
covers: the ascending priority order of audio transformers, and the config section and order list that control the chain
source: OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/transformers.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/transformer_services.py, OpenVoiceOS/ovos-core:ovos_core/transformers.py, OpenVoiceOS/ovos-audio:ovos_audio/transformers.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/migration-audio-transformer-order.md
see: audio-transformers.md
-->

!!! abstract "In a nutshell"
    This page is for a deployer who runs more than one audio-transformer plugin.
    [`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener) 0.8.1a1 and later run these plugins from the lowest `priority` number to the highest.
    Releases before 0.8.1a1 use the opposite order.
    If order matters, set an `order` list in the `audio_transformers` section of `mycroft.conf`.

!!! warning "Alpha channel only"
    The ascending order and the `order` list are in prerelease versions only.
    The stable releases `ovos-dinkum-listener` 0.5.0, `ovos-core` 2.1.1 and `ovos-audio` 1.2.0 run the highest `priority` number first.
    `ovos-dinkum-listener` 0.5.0 loads only the plugins that are in the `listener.audio_transformers` section, but the plugins read their settings from the top-level `audio_transformers` section.
    To install a listener that has the ascending order and the `order` list, run `pip install -U --pre "ovos-dinkum-listener>=0.8.2a2"`.

### Audio-transformer chain-order flip

`ovos-dinkum-listener` 0.8.1a1 and later run the audio-transformer chain in **ascending** `priority` order.
The lowest number runs first.
[OVOS-TRANSFORM-1 §4](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md) requires this order.
Releases before 0.8.1a1 run the highest number first.
An upgrade can thus reverse the sequence of your plugins, and no error message shows the difference.

The other transformer chains have the same difference.
If order matters in the utterance, metadata, intent, dialog or TTS chain, examine its configuration too.
See [Transformer Plugins](transformer-plugins.md).

Lifecycle:

| Change | Active | Deprecated but functional | Dropped |
|---|---|---|---|
| Highest `priority` first, audio chain | `ovos-dinkum-listener` before 0.8.1a1 | n/a | 0.8.1a1 |
| Highest `priority` first, utterance, metadata and intent chains | `ovos-core` before 2.5.5a2 | n/a | 2.5.5a2 |
| Highest `priority` first, dialog and TTS chains | `ovos-audio` before 2.1.1a2 | n/a | 2.1.1a2 |

### Set the order in `mycroft.conf`

The configuration section that the listener reads depends on its release:

| `ovos-dinkum-listener` release | Section that it reads |
|---|---|
| Before 0.8.2a2 | `listener.audio_transformers` selects the plugins to load. Each plugin reads its settings from the top-level `audio_transformers` section. |
| 0.8.2a2 to 0.10.0a1 | Both sections. For the same key, the top-level `audio_transformers` value wins. |
| 0.10.1a1 and later | Top-level `audio_transformers` |

With 0.10.1a1 or later, put the plugin entries in the top-level `audio_transformers` section.
Plugins that are configured only in `listener.audio_transformers` do not load.

To set the chain order, add an `order` list to the `audio_transformers` section.
The list wins over plugin priorities.
A loaded plugin that is not in the list does not run.
The `order` list needs `ovos-dinkum-listener` 0.8.2a2 or later.

```json
{
  "audio_transformers": {
    "order": [
      "ovos-audio-transformer-plugin-bandpass",
      "ovos-audio-transformer-plugin-speechbrain-langdetect"
    ],
    "ovos-audio-transformer-plugin-bandpass": {},
    "ovos-audio-transformer-plugin-speechbrain-langdetect": {}
  }
}
```

A `priority` key in a plugin entry has an effect only if the plugin code reads it.
The [band-pass](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-bandpass), [SpeechBrain language detection](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-speechbrain-langdetect) and [ggwave](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-ggwave) plugins set `priority` 10 in code.
Use an `order` list to set the sequence of these plugins.
If your own plugin code sets `priority`, reverse the relative order of your values.

---
**Read next:** [Updating From Older OVOS](updating-from-older-ovos.md)
**Related:** [Audio Transformers](audio-transformers.md) · [Transformer Plugins](transformer-plugins.md) · [For Device & Fleet Operators](updating-deployers.md) · [Version-Compatible Skills & Plugins](version-compat-guide.md)
