# Language Support Tables

<!-- agent-hint
covers: supported languages and the per-language plugin defaults
source: OpenVoiceOS/ovos-config:ovos_config/recommends/, OpenVoiceOS/ovos-config:ovos_config/__main__.py, OpenVoiceOS/ovos-config:ovos_config/utils.py, TigreGotico/numtag:numtag/lexicon/, TigreGotico/chronologia:chronologia/locale/
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: lang-support.md
-->

!!! abstract "In a nutshell"
    The per-language STT/TTS/parser coverage tables for OVOS: which languages have a bundled offline STT or TTS recommendation, and which languages the number and date parsers read. Use it to look up one language. For the narrative on how language support works and how to improve it, see [Language Support](lang-support.md).

---

## Supported Languages

`ovos-config autoconfigure` (see [Configuration](config.md)) reads the recommendation files in the
[`recommends/`](https://github.com/OpenVoiceOS/ovos-config/tree/dev/ovos_config/recommends)
directory of your installed [`ovos-config`](https://github.com/OpenVoiceOS/ovos-config). These
files are the authoritative list. The tables below show what each release channel ships.

To apply the offline recommendations of these tables, pass `--offline`. To get a TTS voice, pass
`--female` or `--male`. For example:

```bash
ovos-config autoconfigure -l de-de --offline --female
```

Without `--offline` or `--online`, `autoconfigure` uses hybrid mode, which selects an online STT
recommendation. Without `--female` or `--male`, it does not configure a TTS voice. In the testing
and alpha channels, `--gpu` selects the GPU tier and implies `--offline`.

### Stable channel

The stable channel installs `ovos-config` 1.2.2. It recommends offline speech recognition for
11 languages: `ca-es`, `da-dk`, `de-de`, `en-us`, `es-es`, `eu-es`, `fr-fr`, `gl-es`, `it-it`,
`nl-nl` and `pt-pt`. It has no `--gpu` tier.

| Offline STT plugin | Languages |
|---|---|
| `ovos-stt-plugin-citrinet` | `ca-es`, `de-de`, `fr-fr`, `it-it`, `nl-nl` |
| `ovos-stt-plugin-fasterwhisper` | `da-dk`, `en-us`, `pt-pt` |
| `ovos-stt-plugin-fasterwhisper-zuazo` | `es-es`, `eu-es`, `gl-es` |

### Testing channel

The testing channel installs `ovos-config` 2.1.1. It covers the same 11 languages and adds a
`--gpu` tier.

| Tier | STT plugin | Languages |
|---|---|---|
| Offline | `ovos-stt-plugin-citrinet` | `ca-es`, `de-de`, `en-us`, `es-es`, `fr-fr`, `it-it`, `nl-nl`, `pt-pt` |
| Offline | `ovos-stt-plugin-fasterwhisper` | `da-dk`, `eu-es`, `gl-es` |
| GPU | `ovos-stt-plugin-fasterwhisper` | every language except `eu-es` |
| GPU | `ovos-stt-plugin-HiTZ` | `eu-es` |

### Alpha channel

!!! warning "Alpha channel only"
    The alpha `ovos-config` recommends offline speech recognition for 69 languages and a GPU
    tier for 60. Both tiers use [`ovos-stt-plugin-onnx-asr`](stt-plugins-reference.md#ovos-stt-plugin-onnx-asr),
    one plugin that runs every model architecture in the table.

    `int8` next to a model means that the recommendation uses quantized weights. The GPU tier
    sets `use_cuda: true`. It keeps the `int8` setting of the offline recommendation, unless the
    GPU file sets another value. The GPU column does not show that setting.

    Where the table shows offline TTS voices, the recommendation is
    [`ovos-tts-plugin-phoonnx`](tts-plugins-reference.md#ovos-tts-plugin-phoonnx) with one pinned
    voice for each gender listed. A single-speaker Facebook MMS voice counts as male.
    `autoconfigure` adds a voice only when you pass `--female` or `--male`.

    "none" means `ovos-config` has no recommendation file with that language tag for the tier.
    `autoconfigure` then takes the file of the closest language tag, if one is close enough:

    - `en-GB` gets the `en-US` STT models.
    - `ca-ba`, `ca-nw` and `ca-va` get the `ca-ES` STT models.
    - `pt-BR` gets the `pt-PT` offline CPU model.

    When no tag is close enough (for example `arg`, `ast`, `fy-NL` or `oci`), `autoconfigure`
    skips that part of the configuration and tells you so. Use an online STT plugin, or
    configure a multilingual model by hand, for example
    [`ovos-stt-plugin-server`](stt-plugins-reference.md#ovos-stt-server-plugin) pointed at a
    [self-hosted STT server](stt-server.md).

    Source of this table:
    [`ovos_config/recommends/`](https://github.com/OpenVoiceOS/ovos-config/tree/dev/ovos_config/recommends).

    | Language | Offline STT model | GPU STT model | Offline TTS voices |
    |---|---|---|---|
    | **arb** | `OpenVoiceOS/stt_ar_fastconformer_hybrid_large_pcd_v1.0_onnx` | none | female, male |
    | **arg** | none | none | female, male |
    | **as-IN** | `OpenVoiceOS/ai4bharat-indicconformer-as-onnx` | `OpenVoiceOS/ai4bharat-indicconformer-as-onnx` | male |
    | **ast** | none | none | female, male |
    | **be-BY** | `OpenVoiceOS/nvidia-be-conformer-transducer-large-onnx` (int8) | `OpenVoiceOS/nvidia-be-conformer-transducer-large-onnx` | none |
    | **bn-IN** | `OpenVoiceOS/ai4bharat-indicconformer-bn-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-bn-onnx` | male |
    | **brx-IN** | `OpenVoiceOS/ai4bharat-indicconformer-brx-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-brx-onnx` | none |
    | **ca-ba** | none | none | female, male |
    | **ca-ES** | `OpenVoiceOS/stt-ca-es-conformer-transducer-large-onnx` | `OpenVoiceOS/whisper-large-v3-ca-punctuated-3370h-onnx` | female, male |
    | **ca-nw** | none | none | female, male |
    | **ca-va** | none | none | female, male |
    | **da-DK** | `OpenVoiceOS/nvidia-parakeet-rnnt-110m-da-dk-onnx` (int8) | `nemo-canary-1b-v2` | male |
    | **de-DE** | `nemo-parakeet-tdt-0.6b-v3` (int8) | `nemo-canary-1b-v2` | female, male |
    | **doi-IN** | `OpenVoiceOS/ai4bharat-indicconformer-doi-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-doi-onnx` | none |
    | **en-GB** | none | none | female, male |
    | **en-US** | `nemo-parakeet-tdt-0.6b-v3` (int8) | `nemo-canary-1b-v2` | female, male |
    | **eo** | `OpenVoiceOS/nvidia-eo-conformer-transducer-large-onnx` (int8) | `OpenVoiceOS/nvidia-eo-conformer-transducer-large-onnx` | none |
    | **es-ES** | `OpenVoiceOS/parakeet-rnnt-1.1b-cv17-es-ep18-1270h-onnx` (int8) | `OpenVoiceOS/parakeet-rnnt-1.1b-cv17-es-ep18-1270h-onnx` | female, male |
    | **et-EE** | `OpenVoiceOS/yuriyvnv-parakeet-tdt-0.6b-et-onnx` (int8) | `OpenVoiceOS/yuriyvnv-parakeet-tdt-0.6b-et-onnx` | none |
    | **eus** | `OpenVoiceOS/stt-eu-conformer-transducer-large-onnx` | `OpenVoiceOS/hitz-eu-conformer-transducer-large-v2-onnx` | female, male |
    | **fa-IR** | `OpenVoiceOS/nvidia-fa-fastconformer-hybrid-large-onnx` (int8) | `OpenVoiceOS/nvidia-fa-fastconformer-hybrid-large-onnx` | female, male |
    | **fo-FO** | `OpenVoiceOS/carlosdanielhernandezmena-stt_fo_quartznet15x5_sp_ep163_100h_onnx` | none | none |
    | **fon-BJ** | `OpenVoiceOS/misterkissi-whisper-small-fongbe-onnx` | `OpenVoiceOS/misterkissi-whisper-small-fongbe-onnx` | male |
    | **fr-FR** | `nemo-parakeet-tdt-0.6b-v3` (int8) | `nemo-canary-1b-v2` | female, male |
    | **fy-NL** | none | none | female, male |
    | **ga-IE** | `OpenVoiceOS/misterkissi-w2v2-lg-xls-r-300m-ga-onnx` | `OpenVoiceOS/misterkissi-w2v2-lg-xls-r-300m-ga-onnx` | none |
    | **gl-ES** | `OpenVoiceOS/proxectonos-gl-conformer-ctc-large-onnx` | `onnx-community/whisper-large-v3-turbo` | female, male |
    | **gu-IN** | `OpenVoiceOS/ai4bharat-indicconformer-gu-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-gu-onnx` | male |
    | **hi-IN** | `OpenVoiceOS/ai4bharat-indicconformer-hi-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-hi-onnx` | female, male |
    | **hr-HR** | `OpenVoiceOS/nvidia-hr-conformer-transducer-large-onnx` (int8) | `OpenVoiceOS/nvidia-hr-conformer-transducer-large-onnx` | none |
    | **ht-HT** | `OpenVoiceOS/misterkissi-whisper-small-haitian-creole-onnx` | `OpenVoiceOS/misterkissi-whisper-small-haitian-creole-onnx` | male |
    | **hy-AM** | `OpenVoiceOS/stt_hy_fastconformer_hybrid_large_pc_onnx` | none | none |
    | **is-IS** | `OpenVoiceOS/carlosdanielhernandezmena-stt_is_quartznet15x5_ft_ep56_875h_onnx` | none | none |
    | **it-IT** | `nemo-parakeet-tdt-0.6b-v3` (int8) | `nemo-canary-1b-v2` | female, male |
    | **ja-JP** | `OpenVoiceOS/nvidia-parakeet-tdt_ctc-0.6b-ja-onnx` (int8) | `OpenVoiceOS/nvidia-parakeet-tdt_ctc-0.6b-ja-onnx` | female, male |
    | **ka-GE** | `OpenVoiceOS/stt_ka_fastconformer_hybrid_large_pc_onnx` | none | none |
    | **kab** | `OpenVoiceOS/nvidia-kab-conformer-transducer-large-onnx` (int8) | `OpenVoiceOS/nvidia-kab-conformer-transducer-large-onnx` | male |
    | **kk-KZ** | `OpenVoiceOS/stt_kk_ru_fastconformer_hybrid_large_onnx` | none | none |
    | **kn-IN** | `OpenVoiceOS/ai4bharat-indicconformer-kn-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-kn-onnx` | male |
    | **ko-KR** | `OpenVoiceOS/stt_kr_citrinet1024_PublicCallCenter_1000H_onnx` | none | none |
    | **kok-IN** | `OpenVoiceOS/ai4bharat-indicconformer-kok-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-kok-onnx` | none |
    | **kpo-TG** | `OpenVoiceOS/misterkissi-whisper-small-kposo-onnx` | `OpenVoiceOS/misterkissi-whisper-small-kposo-onnx` | none |
    | **ks-IN** | `OpenVoiceOS/ai4bharat-indicconformer-ks-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-ks-onnx` | none |
    | **mai-IN** | `OpenVoiceOS/ai4bharat-indicconformer-mai-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-mai-onnx` | male |
    | **mg-MG** | `OpenVoiceOS/misterkissi-whisper-small-malagasy-onnx` | `OpenVoiceOS/misterkissi-whisper-small-malagasy-onnx` | male |
    | **ml-IN** | `OpenVoiceOS/ai4bharat-indicconformer-ml-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-ml-onnx` | male |
    | **mni-IN** | `OpenVoiceOS/ai4bharat-indicconformer-mni-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-mni-onnx` | none |
    | **mr-IN** | `OpenVoiceOS/ai4bharat-indicconformer-mr-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-mr-onnx` | male |
    | **mt-MT** | `OpenVoiceOS/carlosdanielhernandezmena-stt_mt_quartznet15x5_sp_ep255_64h_onnx` | none | none |
    | **ne-NP** | `OpenVoiceOS/ai4bharat-indicconformer-ne-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-ne-onnx` | none |
    | **ngl-MZ** | `OpenVoiceOS/misterkissi-whisper-small-lomwe-onnx` | `OpenVoiceOS/misterkissi-whisper-small-lomwe-onnx` | male |
    | **nl-NL** | `nemo-parakeet-tdt-0.6b-v3` (int8) | `nemo-canary-1b-v2` | female, male |
    | **oci** | none | none | female, male |
    | **or-IN** | `OpenVoiceOS/ai4bharat-indicconformer-or-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-or-onnx` | none |
    | **pa-IN** | `OpenVoiceOS/ai4bharat-indicconformer-pa-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-pa-onnx` | male |
    | **pl-PL** | `OpenVoiceOS/yuriyvnv-parakeet-tdt-0.6b-pl-onnx` | `OpenVoiceOS/yuriyvnv-parakeet-tdt-0.6b-pl-onnx` | female, male |
    | **pt-BR** | none | `OpenVoiceOS/whisper-large-v3-pt-onnx` | female, male |
    | **pt-PT** | `nemo-parakeet-tdt-0.6b-v3` (int8) | `OpenVoiceOS/whisper-large-v3-pt-onnx` | female, male |
    | **ru-RU** | `OpenVoiceOS/nvidia-ru-conformer-transducer-large-onnx` (int8) | `OpenVoiceOS/nvidia-ru-conformer-transducer-large-onnx` | female, male |
    | **rw-RW** | `OpenVoiceOS/nvidia-rw-conformer-transducer-large-onnx` (int8) | `OpenVoiceOS/nvidia-rw-conformer-transducer-large-onnx` | male |
    | **sa-IN** | `OpenVoiceOS/ai4bharat-indicconformer-sa-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-sa-onnx` | none |
    | **sat-IN** | `OpenVoiceOS/ai4bharat-indicconformer-sat-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-sat-onnx` | none |
    | **sd-IN** | `OpenVoiceOS/ai4bharat-indicconformer-sd-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-sd-onnx` | none |
    | **sl-SI** | `OpenVoiceOS/yuriyvnv-parakeet-tdt-0.6b-sl-onnx` (int8) | `OpenVoiceOS/yuriyvnv-parakeet-tdt-0.6b-sl-onnx` | female |
    | **sn-ZW** | `OpenVoiceOS/misterkissi-whisper-small-shona-onnx` | `OpenVoiceOS/misterkissi-whisper-small-shona-onnx` | male |
    | **st-ZA** | `OpenVoiceOS/misterkissi-whisper-small-sesotho-onnx` | `OpenVoiceOS/misterkissi-whisper-small-sesotho-onnx` | none |
    | **ta-IN** | `OpenVoiceOS/ai4bharat-indicconformer-ta-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-ta-onnx` | male |
    | **te-IN** | `OpenVoiceOS/ai4bharat-indicconformer-te-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-te-onnx` | male |
    | **tig-ER** | `OpenVoiceOS/misterkissi-whisper-small-tigre-onnx` | `OpenVoiceOS/misterkissi-whisper-small-tigre-onnx` | none |
    | **tl-PH** | `OpenVoiceOS/stt-tl-fastconformer-hybrid-large-onnx` | `OpenVoiceOS/stt-tl-fastconformer-hybrid-large-onnx` | male |
    | **tn-ZA** | `OpenVoiceOS/misterkissi-whisper-small-setswana-onnx` | `OpenVoiceOS/misterkissi-whisper-small-setswana-onnx` | none |
    | **uk-UA** | `OpenVoiceOS/stt_ua_fastconformer_hybrid_large_pc_onnx` | none | none |
    | **umb-AO** | `OpenVoiceOS/misterkissi-whisper-small-umbundu-onnx` | `OpenVoiceOS/misterkissi-whisper-small-umbundu-onnx` | none |
    | **ur-PK** | `OpenVoiceOS/ai4bharat-indicconformer-ur-onnx` (int8) | `OpenVoiceOS/ai4bharat-indicconformer-ur-onnx` | male |
    | **uz-UZ** | `OpenVoiceOS/asr-uz-fastconformer-large-onnx` | `OpenVoiceOS/asr-uz-fastconformer-large-onnx` | none |
    | **vai-LR** | `OpenVoiceOS/misterkissi-whisper-small-vai-onnx` | `OpenVoiceOS/misterkissi-whisper-small-vai-onnx` | none |
    | **vi-VN** | `OpenVoiceOS/nvidia-parakeet-ctc-0.6b-vietnamese-onnx` (int8) | `OpenVoiceOS/nvidia-parakeet-ctc-0.6b-vietnamese-onnx` | male |
    | **zh-CN** | `OpenVoiceOS/stt_zh_citrinet_1024_gamma_0_25_onnx` | none | none |

A regional variant that is in no table can take the recommendation of a close listed tag. For
example, `es-MX`, `de-AT` and `pt-AO` take the `es-ES`, `de-DE` and `pt-PT` STT recommendations.

A language with no close tag has no bundled STT or TTS recommendation. Thai is one example:
`autoconfigure -l th-th` selects no speech plugins. Configure Thai STT and TTS by hand until
somebody contributes a recommendation.

---

## Per-language status matrix

The STT and TTS columns summarize the alpha-channel table above. "yes" means a bundled
offline recommendation exists. For TTS, "yes" means a female voice and a male voice.
"partial" means a voice exists for one gender only. "no" means there is no bundled offline
recommendation file for that tag.

A yes in the parser columns means that [`numtag`](https://github.com/TigreGotico/numtag)
(numbers) or [`chronologia`](https://github.com/TigreGotico/chronologia) (dates) reads the
language. It does not mean that the library reads every phrasing.

!!! warning "Alpha channel only"
    `numtag` has prereleases only, so the number parser column applies to prereleases. Install
    it with `pip install -U --pre numtag`.

This matrix tracks the original, longest-supported languages. See the
[Supported Languages](#supported-languages) table above for the full, larger set of
languages with a bundled offline STT and/or TTS recommendation.

| Language | Offline STT | Offline TTS | Number parser | Date parser |
|----------|:---:|:---:|:---:|:---:|
| en-US | yes | yes | yes | yes |
| en-GB | no | yes | yes | yes |
| en-AU | no | no | yes | yes |
| de-DE | yes | yes | yes | yes |
| fr-FR | yes | yes | yes | yes |
| es-ES | yes | yes | yes | yes |
| it-IT | yes | yes | yes | yes |
| nl-NL | yes | yes | yes | yes |
| pt-PT | yes | yes | yes | yes |
| pt-BR | no | yes | yes | yes |
| ca-ES | yes | yes | yes | yes |
| gl-ES | yes | yes | yes | yes |
| eu-ES | yes | yes | yes | yes |
| da-DK | yes | partial (male only) | yes | yes |

The STT and TTS columns show the recommendation files for each tag. A "no" does not always
mean that `autoconfigure` skips that part, because it can take the file of a close tag. For
example, `en-AU` gets the `en-US` STT model.

`numtag` and `chronologia` cover far more languages than this matrix, including several with
no offline STT or TTS recommendation, for example Hebrew and Turkish. Adding language support
for parsing text is much cheaper than shipping a full speech model, so these columns tend to
run ahead of STT/TTS.

!!! warning "pt-BR has no offline CPU STT recommendation of its own"
    `ovos-config` has no `offline_stt` file for `pt-BR`.
    `ovos-config autoconfigure -l pt-br --offline` takes the closest file, `pt-PT`, so it
    selects a model that is recommended for European Portuguese. Check that this model is good
    enough for your speech, use an online STT plugin, or configure a different model by hand.

!!! warning "Alpha channel only"
    `--gpu` selects `OpenVoiceOS/whisper-large-v3-pt-onnx` for `pt-br`.

!!! warning "Alpha channel only"
    `numtag` and `chronologia` read Japanese in their prereleases. Install them with
    `pip install -U --pre numtag chronologia`. Call `numtag.tag_numbers(text, "ja")` to read
    Japanese numbers. Call `chronologia.extract_timespan(text, "ja")` to read Japanese dates.

---
**Read next:** [Language Support](lang-support.md)
**Related:** [STT Plugins](stt-plugins.md) · [TTS Plugins](tts-plugins.md) · [Number Parser](number-parser.md) · [Date Parser](date-parser.md) · [Language Selection (internals)](lang-selection.md)
