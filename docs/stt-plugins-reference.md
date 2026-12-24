# STT Plugins Reference
<!-- agent-hint
covers: Settings, defaults and warnings of each Speech-to-Text plugin that has a section on this page.
source: OpenVoiceOS/ovos-stt-plugin-wav2vec2:ovos_stt_plugin_wav2vec/__init__.py, OpenVoiceOS/ovos-stt-plugin-azure:ovos_stt_plugin_azure/__init__.py, OpenVoiceOS/ovos-stt-plugin-chromium:ovos_stt_plugin_chromium/__init__.py, OpenVoiceOS/ovos-stt-plugin-mms:ovos_stt_plugin_mms/__init__.py, OpenVoiceOS/ovos-stt-server-plugin:ovos_stt_plugin_server/__init__.py, OpenVoiceOS/ovos-stt-plugin-whisper:ovos_stt_plugin_whisper/__init__.py, OpenVoiceOS/ovos-stt-plugin-whispercpp:ovos_stt_plugin_whispercpp/__init__.py, OpenVoiceOS/ovos-stt-plugin-fasterwhisper:ovos_stt_plugin_fasterwhisper/__init__.py, OpenVoiceOS/ovos-stt-plugin-nemo:ovos_stt_plugin_nemo/__init__.py, OpenVoiceOS/ovos-stt-plugin-whisper-lm:ovos_stt_plugin_whisper_lm/__init__.py, OpenVoiceOS/ovos-stt-plugin-citrinet:ovos_stt_plugin_citrinet/__init__.py, OpenVoiceOS/ovos-stt-plugin-nos:ovos_stt_plugin_nos/__init__.py, OpenVoiceOS/ovos-stt-plugin-HiTZ:ovos_stt_plugin_HiTZ/__init__.py, OpenVoiceOS/ovos-stt-plugin-vosk:ovos_stt_plugin_vosk/__init__.py, OpenVoiceOS/ovos-stt-plugin-onnx-asr:ovos_stt_plugin_onnxasr/__init__.py, OpenVoiceOS/ovos-stt-plugin-onnx-asr:ovos_stt_plugin_onnxasr/defaults.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: stt-plugins.md
-->

!!! abstract "In a nutshell"
    Each section holds the technical entry for one STT plugin in the roster: repository link, warnings, and a configuration example where one exists. The license of each plugin is in the table on [STT Plugins](stt-plugins.md). Start there to pick a plugin, and come here for the settings.

## ovos-stt-plugin-wav2vec

- **GitHub**: [OpenVoiceOS/ovos-stt-plugin-wav2vec2](https://github.com/OpenVoiceOS/ovos-stt-plugin-wav2vec2)
  (renamed from `ovos-stt-plugin-wav2vec`, whose URL redirects; the PyPI package and module id
  keep the old `ovos-stt-plugin-wav2vec` name)


- **Description**: OVOS plugin for [Wav2Vec2](https://ai.meta.com/blog/wav2vec-20-learning-the-structure-of-speech-from-raw-audio/)

### Example Configuration

```jsonc
  "stt": {
    "module": "ovos-stt-plugin-wav2vec",
    "ovos-stt-plugin-wav2vec": {
        "model": "proxectonos/Nos_ASR-wav2vec2-large-xlsr-53-gl-with-lm"
    }
  }

```

There is no single default model. Unless `model` is set, the plugin picks a model from a
per-language table in the [plugin source](https://github.com/OpenVoiceOS/ovos-stt-plugin-wav2vec2/blob/dev/ovos_stt_plugin_wav2vec/__init__.py),
with the primary language subtag as the key. The `proxectonos/Nos_ASR-...` model above is
the entry for Galician (`gl`).

The plugin transcribes only the languages in that table. For any other language it raises
an error, even when `model` is set. The keys for Japanese (`jp`) and Czech (`cz`) are not
standard codes, so the plugin rejects `ja` and `cs`.

Set `use_cuda` to `true` to run the model on a GPU.

---

## ovos-stt-plugin-azure

- **GitHub**: [OpenVoiceOS/ovos-stt-plugin-azure](https://github.com/OpenVoiceOS/ovos-stt-plugin-azure)


- **Description**: Microsoft Azure cloud speech-to-text.

### Example Configuration

```jsonc
  "stt": {
    "module": "ovos-stt-plugin-azure",
    "ovos-stt-plugin-azure": {
      "key": "<your Azure speech key>",
      "region": "westeurope",
      "profanity": "raw"
    }
  }
```

`key` is necessary. `region` is the region of your Azure speech resource (default
`westeurope`). `profanity` is `raw` (default), `masked` or `removed`.

!!! warning "Alpha channel only"
    This plugin has only prereleases on PyPI. Install it with `pip install -U --pre ovos-stt-plugin-azure`.

---

## ovos-stt-plugin-chromium

- **GitHub**: [OpenVoiceOS/ovos-stt-plugin-chromium](https://github.com/OpenVoiceOS/ovos-stt-plugin-chromium)


- **Description**: Speech-to-text using the Google Chrome browser speech API.

!!! note
    This plugin talks to the same unofficial, undocumented endpoint used by the Chrome
    browser's speech recognition feature. It is not a published Google Cloud Speech-to-Text
    API with an API key. Google can change or revoke access to this endpoint at any time.

The plugin sends a bundled key, so you do not need your own key. These settings in the
`ovos-stt-plugin-chromium` block are optional:

- `lang`: the language. The default is the global language.
- `key`: your own key.
- `pfilter`: the profanity filter (default `false`).
- `debug`: log all the candidate transcriptions (default `false`).

---

## ovos-stt-plugin-mms

- **GitHub**: [OpenVoiceOS/ovos-stt-plugin-mms](https://github.com/OpenVoiceOS/ovos-stt-plugin-mms)


- **Description**: OVOS plugin for [The Massively Multilingual Speech (MMS) project](https://huggingface.co/docs/transformers/main/en/model_doc/mms). Warning: archived. MMS uses one language adapter for each language. [ovos-stt-plugin-wav2vec2](https://github.com/OpenVoiceOS/ovos-stt-plugin-wav2vec2) (`pip install ovos-stt-plugin-wav2vec`) loads MMS checkpoints, but it does not select an adapter, and it rejects a language that is not in its own table. The MMS plugin uses that engine and has the same limits. For MMS adapters, use [onnx-asr](#ovos-stt-plugin-onnx-asr) with `"model": "OpenVoiceOS/mms-1b-all-onnx"`.

!!! warning "Alpha channel only"
    `OpenVoiceOS/mms-1b-all-onnx` has the model type `wav2vec2-adapters`, which needs a prerelease of ovos-stt-plugin-onnx-asr.

### Default Configuration

```jsonc
"stt": {
    "module": "ovos-stt-plugin-mms",
    "ovos-stt-plugin-mms": {
      "model": "facebook/mms-1b-all"
    }
}

```

---

## ovos-stt-server-plugin

- **GitHub**: [OpenVoiceOS/ovos-stt-server-plugin](https://github.com/OpenVoiceOS/ovos-stt-server-plugin)


- **Description**: OpenVoiceOS companion plugin for [OpenVoiceOS STT Server](https://github.com/OpenVoiceOS/ovos-stt-http-server)

!!! warning "Talks to a public community server by default"
    Leaving `urls` unset falls back to a best-effort, publicly-run community STT server, not
    a private or guaranteed-available endpoint. Point it at your own self-hosted server (see
    [stt-server](stt-server.md#companion-plugin)) if you need privacy or reliability.

### Recommended Configuration

```jsonc
  "stt": {
    "module": "ovos-stt-plugin-server",
    "ovos-stt-plugin-server": {
      "urls": ["https://your-own-server.example/stt"],
      "verify_ssl": true
    }
  }

```

Leaving `urls` unset falls back to a shuffled pick from the plugin's own hardcoded public
community-run server list, rather than failing. In the stable release, the list is
`whisper.tigregotico.pt` and `stt.smartgic.io`. See [stt-server](stt-server.md#companion-plugin) for a self-hosted alternative, or
pick a fully offline engine from the table on [STT Plugins](stt-plugins.md).

!!! warning "Alpha channel only"
    In the prereleases from `0.1.5a4`, the list is `stt.openvoiceos.pt` and `stt.smartgic.io`.

`timeout` is the time in seconds that the plugin waits for a server (default `5`). Increase
it for a slow server. `user_agent` replaces the default HTTP User-Agent.

The package also has the audio language detector `ovos-audio-lang-server-plugin`. To enable
an audio transformer, see [Audio Transformers](audio-transformers.md).

--8<-- "snippets/community-servers.md"

---

## ovos-stt-http-server

- **GitHub**: [OpenVoiceOS/ovos-stt-http-server](https://github.com/OpenVoiceOS/ovos-stt-http-server)


- **Description**: Turns an OVOS STT plugin into an HTTP service. See [STT Server](stt-server.md) for usage, endpoints and Docker.

---

## ovos-stt-plugin-whisper

- **GitHub**: [OpenVoiceOS/ovos-stt-plugin-whisper](https://github.com/OpenVoiceOS/ovos-stt-plugin-whisper)


- **Description**: OpenVoiceOS STT plugin for [Whisper](https://github.com/openai/whisper), using the transformers library

### Recommended Configuration

Defaults when unset: `model` is `openai/whisper-large-v3-turbo` and `use_cuda` is off (CPU).

```jsonc
  "stt": {
    "module": "ovos-stt-plugin-whisper",
    "ovos-stt-plugin-whisper": {
        "model": "openai/whisper-large-v3-turbo",
        "use_cuda": true
    }
  }

```

---

## ovos-stt-plugin-whispercpp

- **GitHub**: [OpenVoiceOS/ovos-stt-plugin-whispercpp](https://github.com/OpenVoiceOS/ovos-stt-plugin-whispercpp)


- **Description**: OpenVoiceOS STT plugin for [whispercpp](https://github.com/ggerganov/whisper.cpp)

### Default Configuration

```jsonc
  "stt": {
    "module": "ovos-stt-plugin-whispercpp",
    "ovos-stt-plugin-whispercpp": {
        "model": "base"
    }
  }
 

```

`model` is `base` when unset. It accepts only the names in `WhispercppSTT.MODELS` in the
[plugin source](https://github.com/OpenVoiceOS/ovos-stt-plugin-whispercpp/blob/dev/ovos_stt_plugin_whispercpp/__init__.py),
for example `tiny`, `base` or `small`. A local path or a Hugging Face repository ID does
not load.

---

## ovos-stt-plugin-fasterwhisper

- **GitHub**: [OpenVoiceOS/ovos-stt-plugin-fasterwhisper](https://github.com/OpenVoiceOS/ovos-stt-plugin-fasterwhisper)


- **Description**: OpenVoiceOS STT plugin for [Faster Whisper](https://github.com/SYSTRAN/faster-whisper)

`compute_type` is `int8` when unset, which keeps memory use low on a CPU. CTranslate2 also
has other compute types, for example `int8_float16`. The example below sets `float16`
together with `use_cuda`.

### Recommended Configuration

Defaults when unset:

| Config key | Default |
|---|---|
| `model` | `large-v3-turbo` |
| `compute_type` | `int8` |
| `use_cuda` | `false` |
| `beam_size` | `5` |
| `cpu_threads` | `4` |
| `vad_filter` | `false` |

A request with the language `auto` detects the language first. The package also has the
audio language detector `ovos-audio-transformer-plugin-fasterwhisper`. To enable an audio
transformer, see [Audio Transformers](audio-transformers.md).

```jsonc
  "stt": {
    "module": "ovos-stt-plugin-fasterwhisper",
    "ovos-stt-plugin-fasterwhisper": {
        "model": "large-v3-turbo",
        "use_cuda": true,
        "compute_type": "float16",
        "beam_size": 5,
        "cpu_threads": 4
    }
  }

```

---

## ovos-stt-plugin-nemo

- **GitHub**: [OpenVoiceOS/ovos-stt-plugin-nemo](https://github.com/OpenVoiceOS/ovos-stt-plugin-nemo)


- **Description**: OpenVoiceOS STT plugin for [Nemo](https://docs.nvidia.com/nemo-framework/user-guide/latest/nemotoolkit/asr/models.html), GPU is **strongly recommended**

CPU is the shipped default (`use_cuda: false`). Set `use_cuda: true` for acceptable throughput on supported GPUs. The GPU recommendation is about speed, not a required default.

### Example Configuration

```jsonc
  "stt": {
    "module": "ovos-stt-plugin-nemo",
    "ovos-stt-plugin-nemo": {
        "model": "stt_eu_conformer_ctc_large",
        "use_cuda": false
    }
  }

```

The model shown is the Basque pick. When `model` is unset, the plugin takes the model for the global `lang` from its internal table. In the stable release, `en` resolves to `stt_en_quartznet15x5`. `model` also accepts a URL or a local `.nemo` file.

!!! warning "Alpha channel only"
    In the prereleases from `0.2.7a1`, `en` resolves to `stt_en_citrinet_512_gamma_0_25`.


---

## ovos-stt-plugin-whisper-lm

- **GitHub**: [OpenVoiceOS/ovos-stt-plugin-whisper-lm](https://github.com/OpenVoiceOS/ovos-stt-plugin-whisper-lm)


- **Description**: OpenVoiceOS STT plugin for [Whisper-LM-transformers](https://github.com/hitz-zentroa/whisper-lm-transformers), KenLM and Large language model integration with Whisper ASR models implemented in Hugging Face library.

### Example Configuration

```jsonc
  "stt": {
    "module": "ovos-stt-plugin-whisper-lm",
    "ovos-stt-plugin-whisper-lm": {
        "model": "zuazo/whisper-medium-eu",
        "lm_repo": "HiTZ/whisper-lm-ngrams",
        "lm_model": "5gram-eu.bin",
        "lm_alpha": 0.33582369,
        "lm_beta": 0.68825565,
        "use_cuda": true
    }
  }

```

This is a Basque-language example. When `lm_model` is unset, the plugin selects a pretrained language model, and it has one only for `gl`, `es`, `eu` and `ca`. For any other language, set `lm_model`, or the plugin raises a `ValueError` when it loads.

When you set `lm_model` and no `model`, the Whisper model is `openai/whisper-large-v3-turbo`. Set `lm_repo` when `lm_model` is a file in a Hugging Face repository. Without `lm_repo`, `lm_model` is a local path. The plugin takes the language from the configured `lang` when it loads, and ignores the language of each request.


---

## ovos-stt-plugin-citrinet

- **GitHub**: [OpenVoiceOS/ovos-stt-plugin-citrinet](https://github.com/OpenVoiceOS/ovos-stt-plugin-citrinet)
- **Warning**: deprecated by its own README. [ovos-stt-plugin-onnx-asr](#ovos-stt-plugin-onnx-asr)
  runs the same Citrinet models (and more NeMo architectures) and is the maintained path.


- **Description**: OpenVoiceOS STT plugin

### Example Configuration

```jsonc
  "stt": {
    "module": "ovos-stt-plugin-citrinet",
    "ovos-stt-plugin-citrinet": {
      "lang": "ca"
    }
  }

```

`model` is optional: a local ONNX model folder or a Hugging Face repository ID. When you
set `model`, also set `lang` in the same block to the primary subtag (`ca`, not `ca-ES`).
When that `lang` has a region subtag, the plugin loads the default model instead of yours.
The same occurs when `lang` is unset and the global language has a region subtag.

The plugin transcribes only the languages that have a default model (`ca`, `de`, `en`,
`es`, `fr`, `it`, `nl`, `pt` and `uk`), also when `model` is set.

---

## ovos-stt-plugin-nos

- **GitHub**: [OpenVoiceOS/ovos-stt-plugin-nos](https://github.com/OpenVoiceOS/ovos-stt-plugin-nos)


- **Description**: Galician STT using [Proxecto Nós](https://github.com/proxectonos) wav2vec2 models. Warning: archived. Superseded by [ovos-stt-plugin-wav2vec2](https://github.com/OpenVoiceOS/ovos-stt-plugin-wav2vec2).

### Default Configuration

```jsonc
"stt": {
    "module": "ovos-stt-plugin-nos"
}

```

---

## ovos-stt-plugin-HiTZ

- **GitHub**: [OpenVoiceOS/ovos-stt-plugin-HiTZ](https://github.com/OpenVoiceOS/ovos-stt-plugin-HiTZ)


- **Description**: OpenVoiceOS STT plugin for **Basque** models trained by [HiTZ](https://huggingface.co/HiTZ). Warning: archived, deprecated. Use [onnx-asr](#ovos-stt-plugin-onnx-asr). This plugin does not pass `use_cuda` to its NeMo engine, so that key has no effect.

!!! warning "Alpha channel only"
    In the prereleases of ovos-stt-plugin-onnx-asr, an unset `model` serves `eu` with a HiTZ Conformer-Transducer model. The stable release uses `nemo-canary-1b-v2` for every language.

### Default Configuration

```jsonc
  "stt": {
    "module": "ovos-stt-plugin-HiTZ",
    "ovos-stt-plugin-HiTZ": {
        "model": "stt_eu_conformer_transducer_large"
    }
  }

```

---

## ovos-stt-plugin-vosk

- **GitHub**: [OpenVoiceOS/ovos-stt-plugin-vosk](https://github.com/OpenVoiceOS/ovos-stt-plugin-vosk)


- **Description**: OVOS STT plugin for [Vosk](https://alphacephei.com/vosk/). The package also has the module `ovos-stt-plugin-vosk-streaming`, which transcribes while you speak. It takes the same `model` key, plus `verbose` (default `false`) to log partial transcriptions.

### Example Configuration

```jsonc
  "stt": {
    "module": "ovos-stt-plugin-vosk",
    "ovos-stt-plugin-vosk": {
        "model": "/path/to/unzipped/model/folder"
    }
  }
 

```

The path in the example is a custom local model. With no `model` configured, the plugin downloads a default model for the configured language, and raises an error when it has none for that language. The table keys for Chinese, Greek and Vietnamese are `cn`, `gr` and `vn`, so `zh`, `el` and `vi` have no default model: set `model` for them. `model` also accepts a direct download URL.


---

## ovos-stt-plugin-onnx-asr

- **GitHub**: [OpenVoiceOS/ovos-stt-plugin-onnx-asr](https://github.com/OpenVoiceOS/ovos-stt-plugin-onnx-asr)


- **Description**: Runs [onnx-asr](https://github.com/istupakov/onnx-asr) models via ONNX Runtime with no PyTorch/transformers dependency. Inference is fully offline. Models are downloaded from Hugging Face on first load, so it runs offline **after the model has been fetched once** (set `model_dir` to load models from a local directory). Supports NeMo Parakeet and Canary, Whisper, and wav2vec2 model families.

!!! warning "Alpha channel only"
    This section describes the prereleases of the plugin. The stable release installs no ONNX Runtime and has no `[cpu]` or `[gpu]` extra. It reads only the `model` key, and uses `nemo-canary-1b-v2` when `model` is unset. See [Release Channels](release-channels.md).

### Install

```bash
pip install -U --pre "ovos-stt-plugin-onnx-asr[cpu]"
```

For an NVIDIA GPU, use the `[gpu]` extra in place of `[cpu]`. Install only one of the two.

### Recommended Configuration

If `model` is omitted, the built-in per-language registry picks the model (for example `nemo-parakeet-tdt-0.6b-v2` for `en`). A language that the registry does not cover gets `nemo-canary-1b-v2`, a model with about 1B parameters and a large footprint. A `model` value replaces the registry for every language. `nemo-parakeet-tdt-0.6b-v3` covers 25 European languages. Set it only when the device serves those languages:

```jsonc
  "stt": {
    "module": "ovos-stt-plugin-onnx-asr",
    "ovos-stt-plugin-onnx-asr": {
        "model": "nemo-parakeet-tdt-0.6b-v3"
    }
  }

```

| Config key | Default | Effect |
|---|---|---|
| `model` | per-language registry, else `nemo-canary-1b-v2` | Built-in alias, or the repo id of a Hugging Face ONNX ASR model whose root `config.json` declares a model type that the plugin knows |
| `quantization` | unset | Set `"int8"` to load int8 weights where a model ships them (smaller/faster) |
| `use_cuda` | `false` | Select the CUDA execution provider (with a CPU fallback) |
| `providers` | unset | Explicit list of onnxruntime execution providers, takes precedence over `use_cuda` |
| `lang2model` | unset | Per-language routing map, e.g. `{"ru": "gigaam-v2-rnnt"}`. BCP-47 keys, full tags beat primary subtags. A language named here (or via an `ONNX_ASR_DEFAULT_<LANG>` env var) beats `model`; an unnamed language still uses `model` if set, and only falls to the plugin's built-in best-model-per-language registry when neither is configured. Routed models load lazily on first request and stay cached |
| `max_loaded_models` | unset | LRU cap on resident models (each is multi-GB when serving many languages). Unset keeps every loaded model forever; when set, the least-recently-used model is evicted as a new one would exceed the cap. Bounds cache retention, not peak memory: a model mid-transcription is held by its thread |
| `model_dir` | `<xdg_data>/ovos_stt_plugin_onnxasr` | Root directory for model files |
| `cpu_models_only` | `false` | When `true`, drops any model whose id advertises 0.6B+ parameters from the built-in per-language registry and swaps the ultimate fallback from `nemo-canary-1b-v2` (1B) to `whisper-base` (74M). Naming an excluded model explicitly through `model` or `lang2model` is refused at startup rather than silently swapped. Off by default; leaving it unset keeps every model selectable |
| `pad_to_seconds` | unset | Adds silence to each request up to the next multiple of this number of seconds. On the CUDA provider this gives most requests the same length, which decreases latency. The added silence can change the text that a model writes |

!!! note "Language handling is model-family-gated"
    The configured/utterance language is only passed to the ASR call for **Whisper**, **Canary** (NeMo Conformer AED), SpeechLlm and Wav2Vec2Adapters models. Other families (Parakeet, GigaAM, Vosk, plain wav2vec2, T-one) ignore `lang`. For those, pick a language-specific model instead of relying on a `lang` setting to steer a multilingual one.

Besides the built-in aliases and the `onnx-asr` repository's own model hub, the plugin loads repo ids from the [OpenVoiceOS/stt-asr-onnx](https://huggingface.co/collections/OpenVoiceOS/stt-asr-onnx) collection. Apart from the built-in names, a repository loads by its id only when the `config.json` in its root folder declares a model type that the plugin knows. Not every repository in the collection loads this way. This collection holds curated ONNX conversions of NeMo, Whisper, wav2vec2, Vosk, GigaAM, Moonshine, Paraformer, SenseVoice, speech-LLM and other checkpoints, both single-language and multilingual. It includes: AI4Bharat/Vaani models for Indian languages, NVIDIA Conformer/Parakeet models for major European languages (plus Kabyle, Belarusian, Esperanto, Kinyarwanda), Iberian-language Conformer models, and per-language Whisper finetunes. Most ship both fp32 and int8 weights (`quantization: "int8"` works). Some models are fp32-only. For a registry model that has no int8 weights, the plugin loads fp32. See the collection itself for the exhaustive, current list. It grows independently of this plugin's release cycle.


---

---
**Read next:** [STT Plugins](stt-plugins.md)
**Related:** [Writing an STT Plugin](stt-plugin-development.md) · [Wake-word Plugins](wake-word-plugins.md) · [STT Server](stt-server.md)
