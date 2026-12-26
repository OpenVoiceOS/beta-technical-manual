# TTS Plugins Reference

<!-- agent-hint
covers: The repository link and settings of each TTS plugin, with the voices, options and voice cache of the phoonnx plugin.
source: TigreGotico/phoonnx:phoonnx/opm.py, TigreGotico/phoonnx:phoonnx/voice_cache.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/tts.py, OpenVoiceOS/ovos-tts-plugin-polly:ovos_tts_plugin_polly/__init__.py, OpenVoiceOS/ovos-tts-plugin-google-tx:ovos_tts_plugin_google_tx/__init__.py, OpenVoiceOS/ovos-tts-plugin-edge-tts:ovos_tts_plugin_edge_tts/__init__.py, OpenVoiceOS/ovos-tts-plugin-marytts:ovos_tts_plugin_marytts/__init__.py, OpenVoiceOS/ovos-tts-plugin-espeakNG:ovos_tts_plugin_espeakng/__init__.py, OpenVoiceOS/ovos-tts-plugin-cotovia:ovos_tts_plugin_cotovia/__init__.py, OpenVoiceOS/ovos-tts-plugin-mimic:ovos_tts_plugin_mimic/__init__.py, OpenVoiceOS/ovos-tts-plugin-SAM:ovos_tts_plugin_SAM/__init__.py, OpenVoiceOS/ovos-tts-plugin-azure:ovos_tts_plugin_azure/__init__.py, OpenVoiceOS/ovos-tts-plugin-ahotts:ovos_tts_plugin_ahotts/__init__.py, OpenVoiceOS/ovos-tts-server-plugin:ovos_tts_plugin_server/__init__.py, OpenVoiceOS/ovos-tts-plugin-coqui:ovos_tts_plugin_coqui/__init__.py, OpenVoiceOS/ovos-tts-plugin-pico:ovos_tts_plugin_pico/__init__.py, Jayanng/ovos-tts-plugin-gmicloud:ovos_tts_plugin_gmicloud/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: tts-plugins.md
-->

!!! abstract "In a nutshell"
    Each section holds the technical entry for a TTS plugin: the repository link and, for some plugins, a configuration snippet. The license of each plugin is in the table on [TTS Plugins](tts-plugins.md). Start there to pick a plugin, and come here for the settings.

## ovos-tts-server

- **GitHub**: [OpenVoiceOS/ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server)


- **Description**: Turn any OVOS TTS plugin into a micro service!

---

## ovos-tts-plugin-polly

- **GitHub**: [OpenVoiceOS/ovos-tts-plugin-polly](https://github.com/OpenVoiceOS/ovos-tts-plugin-polly)


- **Description**: Amazon Polly cloud text-to-speech.

### Example Configuration

```jsonc
  "tts": {
    "module": "ovos-tts-plugin-polly",
    "ovos-tts-plugin-polly": {
      "access_key_id": "insert_your_key_id",
      "secret_access_key": "insert_your_secret_key",
      "region": "us-east-1",
      "voice": "Matthew",
      "engine": "standard"
    }
  }

```

The values of `region`, `voice` and `engine` are the defaults. Never put a real key in version
control.

!!! warning "Alpha channel only"
    With neither key set, the plugin reads the AWS credentials from the usual `boto3` sources.
    Set both keys or neither. When the configured `voice` does not serve the language of a
    request, the plugin uses a voice of that language.

---

## ovos-tts-plugin-google-tx

- **GitHub**: [OpenVoiceOS/ovos-tts-plugin-google-tx](https://github.com/OpenVoiceOS/ovos-tts-plugin-google-tx)


- **Description**: OVOS TTS plugin for [gTTS](https://github.com/pndurette/gTTS)

!!! note
    gTTS works by calling the same unofficial, undocumented endpoint used by the Google
    Translate web UI's "listen" feature. It is not a published, API-keyed Google Cloud
    Text-to-Speech API. Google can change or revoke access to this endpoint at any time.

### Default Configuration

```jsonc
  "tts": {
    "module": "ovos-tts-plugin-google-tx",
    "ovos-tts-plugin-google-tx": {
        "tld": "com",
        "slow": false,
        "lang_check": false
    }
  }

```

`tld` only takes the configured value for languages outside the plugin's internal
regional table. Seventeen common locales (`en-US`, `en-GB`, `fr-FR`, `pt-PT`, `es-ES`, and
others) always use that table's fixed TLD instead, no matter what `tld` is set to.

---

## ovos-tts-plugin-edge-tts

- **GitHub**: [OpenVoiceOS/ovos-tts-plugin-edge-tts](https://github.com/OpenVoiceOS/ovos-tts-plugin-edge-tts)


- **Description**: TTS plugin for [OVOS](https://openvoiceos.org) based on [Edge-TTS](https://github.com/rany2/edge-tts)

### Default Configuration

```jsonc
  "tts": {
    "module": "ovos-tts-plugin-edge-tts",
    "ovos-tts-plugin-edge-tts": {
      "voice": "en-US-AriaNeural",
      "rate": "+0%"
    }
  }

```

`rate` sets the speaking speed, for example `"-20%"`.

!!! warning "Alpha channel only"
    When the configured `voice` does not belong to the language of a request, the plugin uses
    the first voice of that language. A stable install keeps the configured `voice`.

---

## ovos-tts-plugin-matxa-multispeaker-cat

- **GitHub**: [OpenVoiceOS/ovos-tts-plugin-matxa-multispeaker-cat](https://github.com/OpenVoiceOS/ovos-tts-plugin-matxa-multispeaker-cat)


- **Description**: [Matxa-TTS](https://huggingface.co/projecte-aina/matxa-tts-cat-multiaccent), the multispeaker, multidialectal neural TTS model. It works together with the vocoder model [alVoCat](https://huggingface.co/projecte-aina/alvocat-vocos-22khz) to generate speech in four Catalan dialects. Warning: archived, deprecated.

The replacement is [ovos-tts-plugin-phoonnx](#ovos-tts-plugin-phoonnx).

!!! warning "Alpha channel only"
    Install `phoonnx` with its eSpeak extra: `pip install -U --pre "phoonnx[espeak]"`. Set `voice`
    to `OpenVoiceOS/matxa-cat-multiaccent-wavenext`. Set `speaker_id` to one of these
    values: `0` balear/quim, `1` balear/olga, `2` central/grau, `3` central/elia,
    `4` nord-occidental/pere, `5` nord-occidental/emma, `6` valencia/lluc, `7` valencia/gina.

### Example Configuration

```jsonc
  "tts": {
    "module": "ovos-tts-plugin-matxa-multispeaker-cat",
    "ovos-tts-plugin-matxa-multispeaker-cat": {
      "voice": "valencia/gina"
    }
  }

```

---

## ovos-tts-plugin-piper

- **GitHub**: [https://github.com/OpenVoiceOS/ovos-tts-plugin-piper](https://github.com/OpenVoiceOS/ovos-tts-plugin-piper)

- **Description**: Offline neural TTS using the [Piper](https://github.com/rhasspy/piper) engine (ONNX voices). The published [raspOVOS](install-raspovos.md) `hybrid` and `offline` images for English, German, Spanish, Italian, Dutch, Portuguese, French and Danish install this plugin. Warning: archived. [phoonnx](https://github.com/TigreGotico/phoonnx) runs Piper ONNX voices and is the maintained successor.

- **Config**: set `"module": "ovos-tts-plugin-piper"` in the `tts` block. A `"voice"` key selects a specific Piper voice model, without it the plugin picks a voice for the configured language.

!!! warning "Alpha channel only"
    A `phoonnx` prerelease accepts Piper voice names such as `en_US-lessac-medium`. These voices
    need the eSpeak extra: `pip install -U --pre "phoonnx[espeak]"`. The `kusal` model of the Piper
    catalog `v1.0.0` has the id `piper_community/swqg-messiah/en-US_chitti`.

## ovos-tts-plugin-marytts

- **GitHub**: [OpenVoiceOS/ovos-tts-plugin-marytts](https://github.com/OpenVoiceOS/ovos-tts-plugin-marytts)


- **Description**: TTS Plugin for [MaryTTS](https://github.com/marytts/marytts)

### Recommended Configuration

`url` is required (the plugin refuses to load without it); only `voice` has a default
(`cmu-slt-hsmm`). Point `url` at your own MaryTTS server:

```jsonc
"tts": {
    "module": "ovos-tts-plugin-marytts",
    "ovos-tts-plugin-marytts": {
      "url": "http://0.0.0.0:59125",
      "voice": "cmu-slt-hsmm"
    }
}

```

---

## ovos-tts-plugin-espeakNG

- **GitHub**: [OpenVoiceOS/ovos-tts-plugin-espeakNG](https://github.com/OpenVoiceOS/ovos-tts-plugin-espeakNG)
- **PyPI name**: `ovos-tts-plugin-espeakng`, in lower case. The repository name is `ovos-tts-plugin-espeakNG`. The stable `0.0.2` has the plugin id (the `module` value) `ovos_tts_plugin_espeakng`, and it does not load with `ovos-plugin-manager` `1.0.0` or later. Use a prerelease with these versions.


- **Description**: eSpeak NG offline text-to-speech (robotic, supports many languages).

The plugin needs the `espeak-ng` program. Install it with the system package manager, for
example `apt-get install espeak-ng`. Without the program, the plugin does not load. `voice`
selects the eSpeak voice variant. `f1` is a female variant.

!!! warning "Alpha channel only"
    Install a prerelease: `pip install -U --pre ovos-tts-plugin-espeakng`. A prerelease has the
    plugin id `ovos-tts-plugin-espeakng` and uses the variant `m1` when `voice` is not set. It
    also accepts the `espeak` program, and reads the path of the program from `binary`.

---

## ovos-tts-plugin-beepspeak

- **GitHub**: [OpenVoiceOS/ovos-tts-plugin-beepspeak](https://github.com/OpenVoiceOS/ovos-tts-plugin-beepspeak)


- **Description**: Novelty R2-D2-style beep text-to-speech.

---

## ovos-tts-plugin-cotovia

- **GitHub**: [OpenVoiceOS/ovos-tts-plugin-cotovia](https://github.com/OpenVoiceOS/ovos-tts-plugin-cotovia)


- **Description**: OVOS TTS plugin for [Cotovia TTS](https://web.archive.org/web/2023/http://gtm.uvigo.es/cotovia)

### Example Configuration

```jsonc
  "tts": {
    "module": "ovos-tts-plugin-cotovia",
    "ovos-tts-plugin-cotovia": {
      "voice": "sabela"
    }
  }
 

```

The plugin supports Galician (`gl`) and Spanish (`es`) only, and raises a `ValueError` at load
for another language. It needs the Cotovia voice packages.

Leaving `voice` unset (or `"default"`) does not resolve to a fixed voice: the plugin lists
whatever `cotovia-voice-*` packages are installed under `data_path`
(`/usr/share/cotovia/data` unless overridden) and picks the first entry in directory order,
which is not deterministic across installs. Cotovia's own docs call `sabela` the recommended
default among its three voices (`iago`, `sabela-large`, `sabela`), so set `voice` explicitly
if a stable choice matters.

---

## ovos-tts-plugin-mimic

- **GitHub**: [OpenVoiceOS/ovos-tts-plugin-mimic](https://github.com/OpenVoiceOS/ovos-tts-plugin-mimic)


- **Description**: OVOS TTS plugin for [Mimic](https://github.com/MycroftAI/mimic1)

### Default Configuration

```jsonc
  "tts": {
    "module": "ovos-tts-plugin-mimic",
    "ovos-tts-plugin-mimic": {
      "voice": "ap"
    }
  }

```

Two more keys default unset: `binary` (path to the `mimic` executable) and `duration_stretch`
(unset applies no stretch; when set, passed through as mimic's
`--setf duration_stretch=<value>`). When `binary` is unset, the plugin looks for a premium
`mimic_tn` binary, then for `mimic` on `PATH`. It looks for `mimic_tn` in the `voices` folder
of `~/.config/mycroft`, of `data_dir` and of `/opt/mycroft`.

The package also registers the G2P plugin `ovos-g2p-plugin-mimic`, see
[G2P Plugins](g2p-plugins.md).

---

## ovos-tts-plugin-SAM

- **GitHub**: [OpenVoiceOS/ovos-tts-plugin-SAM](https://github.com/OpenVoiceOS/ovos-tts-plugin-SAM)


- **Description**: S.A.M., Software Automatic Mouth, the classic retro speech synthesizer.

S.A.M. speaks English only, and the plugin rejects another language. When the device has no
usable `sam` program, the plugin clones [vidarh/SAM](https://github.com/vidarh/SAM), builds it
and installs it in `~/.local/bin`. The build needs `git`, `make`, a C compiler, the SDL 1.2
development files (`libsdl1.2-dev` on Debian) and network access. The voices are `SAM`
(default), `elf`, `little robot`, `stuffy guy`, `little old lady` and `extra-terrestrial`.

---

## ovos-tts-plugin-azure

- **GitHub**: [OpenVoiceOS/ovos-tts-plugin-azure](https://github.com/OpenVoiceOS/ovos-tts-plugin-azure)


- **Description**: This TTS service for OpenVoiceOS requires a subscription to Microsoft Azure and the creation of a Speech resource (https://docs.microsoft.com/en-us/azure/cognitive-services/speech-service/overview#create-the-azure-resource)

### Default Configuration

!!! warning "Never commit a real `api_key`"
    Treat this like any other credential: keep the real value out of version control and
    shared config files. Use a local, untracked config or an environment-backed secret
    store instead of hard-coding it in `mycroft.conf`.

```jsonc
"tts": {
    "module": "ovos-tts-plugin-azure",
    "ovos-tts-plugin-azure": {
        "api_key": "insert_your_key_here",
        "voice": "en-US-JennyNeural",  // optional, this is already the default
        "region": "westus" // optional, if your region is westus
    }
}

```

The plugin always uses the configured `voice`. It does not select a voice from the language,
and it ignores the language and the voice of a request. Set a voice of your language.

---

## ovos-tts-plugin-ahotts

- **GitHub**: [OpenVoiceOS/ovos-tts-plugin-ahotts](https://github.com/OpenVoiceOS/ovos-tts-plugin-ahotts)


- **Description**: OVOS TTS plugin for [AhoTTS](https://github.com/aholab/AhoTTS)

### Example Configuration

```jsonc
  "tts": {
    "module": "ovos-tts-plugin-ahotts",
    "ovos-tts-plugin-ahotts": {
        "lang": "eu"
    }
  }

```

The plugin supports `es` and `eu` only, and raises a `ValueError` at load for another
language. `lang` defaults to the top-level `lang` of the configuration. Set it in this block
when the device uses another language.


---

## ovos-tts-server-plugin

- **GitHub**: [OpenVoiceOS/ovos-tts-server-plugin](https://github.com/OpenVoiceOS/ovos-tts-server-plugin)


- **Description**: OpenVoiceOS companion plugin for [OpenVoiceOS TTS Server](https://github.com/OpenVoiceOS/ovos-tts-server)

Install the package `ovos-tts-plugin-server`: `pip install ovos-tts-plugin-server`.
`ovos-tts-server-plugin` is the repository name only.

!!! warning "Talks to a public community server by default"
    The `host` below points at a best-effort, publicly-run community server, not a private
    or guaranteed-available endpoint. Point it at your own self-hosted server (see
    [tts-server](tts-server-deployment.md#companion-plugin)) if you need privacy or reliability.

### Recommended Configuration

```jsonc
  "tts": {
    "module": "ovos-tts-plugin-server",
    "ovos-tts-plugin-server": {
        "host": "https://tts.smartgic.io/piper",
        "v2": true,
        "verify_ssl": true,
        "tts_timeout": 5
     }
 } 

```

`host` accepts one URL or a list of URLs. The plugin tries the URLs of a list in order.

When `host` is omitted (the true default), the plugin shuffles the public community
server list (`tts.openvoiceos.pt` and `tts.smartgic.io/piper`) and tries them in order.
Either way these are public community-run servers, not addresses on your network. See
[tts-server](tts-server-deployment.md#companion-plugin) to self-host, or pick a fully offline voice from the
table on the [TTS Plugins](tts-plugins.md) page.

!!! warning "Alpha channel only"
    A prerelease has the server list above. The stable `0.0.5` tries `pipertts.ziggyai.online`
    and `tts.smartgic.io/piper`. Set `host` on a stable install.

--8<-- "snippets/community-servers.md"

---

## ovos-tts-plugin-coqui

- **GitHub**: [OpenVoiceOS/ovos-tts-plugin-coqui](https://github.com/OpenVoiceOS/ovos-tts-plugin-coqui)


- **Description**: OVOS TTS plugin for [Coqui TTS](https://coqui-tts.readthedocs.io/en/latest)

### Example Configuration

```jsonc
  "tts": {
    "module": "ovos-tts-plugin-coqui",
    "ovos-tts-plugin-coqui": {}
  }
 

```

Without `model`, the plugin selects a model from an internal `LANG2MODEL` table. The stable `0.2.0`
ignores the configured `lang` at load. It loads the English model, or the configured `model` in its
place. A request in another language uses the table model of that language, also when `model` is
set, and raises a `ValueError` when the table has no entry.

!!! warning "Alpha channel only"
    A prerelease loads the model of the configured `lang`. It raises a `ValueError` at load when the
    table has no entry for that language and `model` is not set. Set `model` for such a language.

The package also registers three more plugins. `ovos-tts-plugin-coqui-xtts` runs XTTS-v2. In the stable `0.2.0`, it does this for `en-US` only, and uses the `LANG2MODEL` model for another language.
`ovos-tts-plugin-coqui-freevc` converts the voice of the output of another TTS plugin, and
needs `reference_speaker`. In the stable `0.2.0`, `ovos-tts-plugin-coqui-fairseq` runs the Meta
MMS models. See the [repository README](https://github.com/OpenVoiceOS/ovos-tts-plugin-coqui#readme).

!!! warning "Alpha channel only"
    In a `0.2.2` prerelease, `ovos-tts-plugin-coqui-fairseq` raises a `TypeError` at synthesis.

---

## ovos-tts-plugin-pico

- **GitHub**: [OpenVoiceOS/ovos-tts-plugin-pico](https://github.com/OpenVoiceOS/ovos-tts-plugin-pico)


- **Description**: SVOX Pico lightweight offline text-to-speech.

The plugin needs the `pico2wave` program from the system, and does not load without it. It
speaks German, English (US and GB), Spanish, French and Italian.

!!! warning "Alpha channel only"
    A prerelease also accepts the `nanotts` or `pico-tts` program in place of `pico2wave`.
    Install the prerelease with `pip install -U --pre ovos-tts-plugin-pico`.

---

## ovos-tts-plugin-phoonnx

- **GitHub**: [TigreGotico/phoonnx](https://github.com/TigreGotico/phoonnx)


- **Description**: OVOS's own multilingual, ONNX-based neural TTS engine, distributed as part of the `phoonnx` package. Install a prerelease of the package. Model files are fetched and cached automatically the first time a voice is used.

```bash
pip install -U --pre phoonnx
```

!!! warning "Alpha channel only"
    Except for `voice` and `add_diacritics`, the settings in this section need a `phoonnx`
    prerelease. A plain `pip install phoonnx` gets the stable `1.3.3`, which has no
    `lang2voice`, voice cache limits, ONNX Runtime options or SSML support.
    See [Release Channels](release-channels.md).

Some voices need an extra. eSpeak voices, Piper voices included, need `phoonnx[espeak]`.
`tugaphone` voices need `phoonnx[pt]`. See
[phoonnx installation](https://github.com/TigreGotico/phoonnx/blob/dev/docs/installation.md).

### Example Configuration

```jsonc
  "tts": {
    "module": "ovos-tts-plugin-phoonnx",
    "ovos-tts-plugin-phoonnx": {
      "voice": "OpenVoiceOS/phoonnx_pt-PT_miro_unicode"
    }
  }

```

> If `"voice"` is omitted, the plugin uses the `lang2voice` entry for the language, then the `PHOONNX_DEFAULT_VOICE_<LANG>` environment variable, then the bundled `default_voices.json` entry for the language, then the first voice-index entry for the language. It downloads that voice on the first synthesis. If no voice matches the language, it raises `ValueError`.

### Per-language default voices

A configured `voice` pins one voice regardless of request language. For multilingual serving,
the `lang2voice` config map, e.g. `{"pt-br": "...", "gl": "..."}`, and
`PHOONNX_DEFAULT_VOICE_<LANG>` env vars resolve the default voice per request language. Keys
are BCP-47 tags. The lookup tries three tags in this order: the standard tag, the tag with
its default region added (a bare `en` also matches an `en-GB` key), and the primary subtag.
Resolution is table-major: the
whole `lang2voice` table wins outright for any language it names before env vars are consulted
at all. Spellings are normalized on both sides (`gl-ES`/`gl`, `pt-br`/`pt_BR` agree). An entry
naming a nonexistent voice logs the mistake and falls back to the bundled default voice, then to the voice index's first voice
rather than refusing to serve the language.

### Runtime and SSML options

| Key | Effect | Default |
|---|---|---|
| `onnx_providers` (alias `providers`) | Ordered list of ONNX Runtime execution providers, for example `["ROCMExecutionProvider", "CPUExecutionProvider"]`. A string sets one provider. | unset: `PHOONNX_ONNX_PROVIDERS`, else auto-detection |
| `onnx_threads` | Threads per graph operator in each ONNX session. `0` gives the ONNX Runtime default. | unset: `PHOONNX_ORT_THREADS`, else the ONNX Runtime default |
| `precision` | The model files to load: `int8`, `full` or `auto`. `auto` loads an int8 variant marked `"auto": true` when no GPU provider is in use, and full files in all other cases. `int8` or `full` raises an error when the voice has no such files. | unset: `PHOONNX_PRECISION`, else `auto` |
| `stretch_pace` | For an engine that cannot change its pace, apply `length_scale` and the SSML rate with a time stretch. | `false` |
| `speaker_id`, `speaker` | The speaker of a multi-speaker voice: an index, or a name from the speaker map of the voice. | unset |
| `length_scale`, `noise_scale`, `noise_w_scale` | The speaking rate (a larger `length_scale` is slower) and the two sampling noises. | the values of the voice |
| `ref_wav` (alias `speaker_reference`), `ref_text`, `ref_lang` | The reference clip, its transcript and its language, for voice cloning engines. | unset |
| `add_diacritics` | Add diacritics before phonemization, for Arabic and Hebrew voices. | from the voice config |
| `super_resolution`, `super_resolution_model` | Upscale the audio to 48 kHz. This needs the `audiosr` extra. | `false`, `novasr` |

For all keys, see
[phoonnx plugin configuration](https://github.com/TigreGotico/phoonnx/blob/dev/docs/ovos_plugin.md).

The plugin reads SSML: common W3C tags and the `amazon:` and `alexa:` extensions. For the tag
list and the effect of each tag, see
[phoonnx SSML](https://github.com/TigreGotico/phoonnx/blob/dev/docs/ssml.md) and [SSML](ssml.md).

### Bounding the voice cache

Loaded voice models stay resident in an in-process cache. Two settings bound it, and they are
not equivalent:

| Key | Bounds by | Default |
|---|---|---|
| `max_loaded_bytes` | Total size on disk of the model files of the loaded voices, as an estimate of their memory, LRU-evicted. Accepts a plain byte count or a human size like `"3GB"`, `"512MB"`, `"1.5GiB"` (`KB/MB/GB/TB` are powers of 1000, `KiB/MiB/GiB/TiB` powers of 1024). | unset (no budget) |
| `max_loaded_voices` | Count of resident voices, LRU-evicted. | unset (no limit) |
| `load_wait_timeout` | Seconds a load waits for resident memory to free up before proceeding anyway. | `300` |

`max_loaded_voices` is a poor bound on this catalog: a Piper voice is
around 64 MB while an omnivoice voice is around 3.2 GB, roughly a 50x spread, so a count that is
safe for small voices is fatal for large ones. `max_loaded_bytes` bounds by the size of the model files
instead, and is the one to reach for on a mixed catalog. It does not count the memory that ONNX Runtime allocates, so set it below the free memory. (Mirrors `max_loaded_mb` on the
[linguonnx plugins](linguonnx-plugins.md#translation-settings).)

```jsonc
  "tts": {
    "module": "ovos-tts-plugin-phoonnx",
    "ovos-tts-plugin-phoonnx": {
      "voice": "OpenVoiceOS/phoonnx_pt-PT_miro_unicode",
      "pinned_voices": ["OpenVoiceOS/phoonnx_pt-PT_miro_unicode"],
      "max_loaded_bytes": "3GB"
    }
  }

```

`pinned_voices` (a string or a list) names voices that are loaded at startup and never
evicted. The two caps treat pins differently. If more voices are pinned than
`max_loaded_voices` allows, that **count** limit is raised to fit them (logged as an error so
the mismatch isn't silent). The `max_loaded_bytes` **size** budget is never raised: a pin that
fits individually still loads even when resident usage then exceeds the budget (again logged,
not fatal). A failed pin never stops the service from starting.

A voice whose known size on disk is larger than the whole `max_loaded_bytes` budget is refused
with `VoiceExceedsMemoryBudget` and is not loaded. This applies to each voice load, not only
to pins.

For a voice that fits alone but not beside the loaded voices, the cache removes voices that are not pinned and not in use.
It starts with the one that was not used for the longest time. It waits, for a maximum of
`load_wait_timeout` seconds (default `300`), only while another load is in progress or a
request still uses a voice that the cache removed. A cached voice that is in use keeps its
memory. When the cache cannot remove more, the voice loads above the budget and the cache logs
a warning. A voice that is not downloaded has no known size, so the cache counts it as the
whole budget.

Size the budget for the actual peak, not just the steady state. Peak resident memory is the
cached models, the removed models that a request still uses, and the loads in progress. A
request that arrives during a load can use more memory than the box has, even when the limit
of the cache looks safe.

---
## ovos-tts-plugin-gmicloud

- **GitHub**: [Jayanng/ovos-tts-plugin-gmicloud](https://github.com/Jayanng/ovos-tts-plugin-gmicloud)
- **PyPI**: [ovos-tts-plugin-gmicloud](https://pypi.org/project/ovos-tts-plugin-gmicloud/)


- **Description**: GMI Cloud text-to-speech. One plugin covers the Inworld, MiniMax and Chatterbox speech model families behind the GMI Cloud request-queue API. It requires a GMI Cloud account and API key, and the text to speak is sent to GMI Cloud for synthesis. Inworld (`inworld-tts-2`) and MiniMax (`minimax-tts-speech-2.8-turbo`) are live-verified through the plugin; Chatterbox is mapped but not live-verified. Only `en-us` is advertised. Community-maintained by Jayanng (GMI Cloud Ambassador); not an official GMI Cloud or OpenVoiceOS project.

Install: `pip install ovos-tts-plugin-gmicloud`

### Example Configuration

!!! warning "Never commit a real `api_key`"
    Treat this like any other credential: keep the real value out of version control and
    shared config files. Use a local, untracked config or an environment-backed secret
    store instead of hard-coding it in `mycroft.conf`. The plugin also reads the
    `GMI_CLOUD_API_KEY` environment variable, so the key never has to sit in the config.

```jsonc
"tts": {
    "module": "ovos-tts-plugin-gmicloud",
    "ovos-tts-plugin-gmicloud": {
        "api_key": "insert_your_key_here",
        "model": "inworld-tts-2",  // optional, this is already the default
        "voice": "Dennis",  // optional, the default voice of the model family
        "lang": "en-us"  // optional, the only advertised language
    }
}

```

Set `model` to another GMI Cloud audio model id to switch family; `voice` then takes that
family's voice id (a Resemble `voice_uuid` for Chatterbox).

---
**Read next:** [TTS Plugins](tts-plugins.md)
**Related:** [Writing a TTS Plugin](tts-plugin-development.md) · [TTS Server](tts-server.md) · [SSML](ssml.md)
