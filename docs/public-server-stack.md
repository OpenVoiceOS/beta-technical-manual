# Public Server Stack

<!-- agent-hint
covers: the container deployment of the TTS, STT and translation servers, with images, ports, cache volumes, config sections and health checks
source: TigreGotico/phoonnx:Dockerfile, TigreGotico/phoonnx:docker-entrypoint.sh, OpenVoiceOS/ovos-stt-plugin-onnx-asr:Dockerfile, OpenVoiceOS/ovos-stt-plugin-onnx-asr:ovos_stt_plugin_onnxasr/__init__.py, OpenVoiceOS/ovos-plugin-linguonnx:Dockerfile, TigreGotico/linguonnx:linguonnx/model_manager.py, TigreGotico/linguonnx:linguonnx/model_index/translate.json, OpenVoiceOS/ovos-translate-server:ovos_translate_server/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: docker-deployment.md
-->

!!! abstract "In a nutshell"
    The community's public speech and translation servers
    are put together as described below, so you can build the same thing yourself. Three services,
    text-to-speech, speech-to-text, and translation, each run as a small HTTP
    server in its own container, sharing one machine. It is a
    reference deployment, not a product. Everything here is ordinary Docker and
    ordinary OVOS plugins.

--8<-- "snippets/community-servers.md"

## The Three Services

| Service | Server | Plugin | Port |
|---|---|---|---|
| Text-to-speech | [`ovos-tts-server`](tts-server.md) | `phoonnx` | `9666` |
| Speech-to-text | [`ovos-stt-server`](stt-server.md) | `onnx-asr` | `8080` |
| Translation & language ID | [`ovos-translate-server`](translate-server.md) | [`linguonnx`](linguonnx-plugins.md) | `9686` |

The pattern is the same in all three: a plugin does the work, a thin FastAPI
server puts it on HTTP, and a client plugin on the device points at the URL. The
device-side packages are
[`ovos-tts-plugin-server`](https://github.com/OpenVoiceOS/ovos-tts-server-plugin),
[`ovos-stt-plugin-server`](https://github.com/OpenVoiceOS/ovos-stt-server-plugin), and
[`ovos-translate-server-plugin`](https://github.com/OpenVoiceOS/ovos-translate-server-plugin).
Each is pointed at the server with one config key —
`host` for the TTS and translate plugins, `urls` (a list) for the STT plugin — plus a
few optional plugin-specific keys such as timeouts.

`host` is a base URL. Each entry of `urls` is the full `/stt` endpoint. The config
id of the translation plugin is `ovos-translate-plugin-server`, which differs from
its package name. Language detection is a separate plugin with its own `host`. A
client plugin with no server address uses public servers.

```json
{
  "tts": {
    "module": "ovos-tts-plugin-server",
    "ovos-tts-plugin-server": {"host": "http://server:9666"}
  },
  "stt": {
    "module": "ovos-stt-plugin-server",
    "ovos-stt-plugin-server": {"urls": ["http://server:8080/stt"]}
  },
  "language": {
    "translation_module": "ovos-translate-plugin-server",
    "detection_module": "ovos-lang-detector-plugin-server",
    "ovos-translate-plugin-server": {"host": "http://server:9686"},
    "ovos-lang-detector-plugin-server": {"host": "http://server:9686"}
  }
}
```

All three run ONNX models on CPU. There is no GPU in this deployment and none is
required. The choice of ONNX runtimes throughout is what makes a single
modest server able to host the set.

### Images and compose file

Each plugin repository builds an image that holds the server and the plugin.

| Plugin repository | Image | Server | Engine ids |
|---|---|---|---|
| [`phoonnx`](https://github.com/TigreGotico/phoonnx) | `ghcr.io/tigregotico/phoonnx` | [`ovos-tts-server`](https://github.com/OpenVoiceOS/ovos-tts-server) | `ovos-tts-plugin-phoonnx` |
| [`ovos-stt-plugin-onnx-asr`](https://github.com/OpenVoiceOS/ovos-stt-plugin-onnx-asr) | `ghcr.io/openvoiceos/ovos-stt-plugin-onnx-asr` | [`ovos-stt-http-server`](https://github.com/OpenVoiceOS/ovos-stt-http-server) | `ovos-stt-plugin-onnx-asr` |
| [`ovos-plugin-linguonnx`](https://github.com/OpenVoiceOS/ovos-plugin-linguonnx) | `ghcr.io/openvoiceos/ovos-plugin-linguonnx` | [`ovos-translate-server`](https://github.com/OpenVoiceOS/ovos-translate-server) | `ovos-translate-plugin-linguonnx`, `ovos-lang-detect-plugin-linguonnx` |

!!! warning "Alpha channel only"
    The `dev` image tags hold prerelease code. The thread variables
    `PHOONNX_ORT_THREADS` and `LINGUONNX_THREADS`, described under
    [Machine Shape](#machine-shape), are in prereleases only.

Create `mycroft.conf` next to the compose file before you start it. An empty
object, `{}`, keeps the defaults.

```yaml
services:
  tts:
    image: ghcr.io/tigregotico/phoonnx:dev
    restart: unless-stopped
    ports: ["9666:9666"]
    volumes:
      - phoonnx-cache:/home/ovos/.cache
      - ./mycroft.conf:/home/ovos/.config/mycroft/mycroft.conf:ro
  stt:
    image: ghcr.io/openvoiceos/ovos-stt-plugin-onnx-asr:dev
    restart: unless-stopped
    ports: ["8080:8080"]
    mem_limit: 6g
    environment:
      XDG_DATA_HOME: /home/ovos/.cache/data
    volumes:
      - onnx-asr-cache:/home/ovos/.cache
      - ./mycroft.conf:/home/ovos/.config/mycroft/mycroft.conf:ro
  translate:
    image: ghcr.io/openvoiceos/ovos-plugin-linguonnx:dev
    restart: unless-stopped
    ports: ["9686:9686"]
    mem_limit: 12g
    volumes:
      - linguonnx-cache:/home/ovos/.cache
      - ./mycroft.conf:/home/ovos/.config/mycroft/mycroft.conf:ro

volumes:
  phoonnx-cache:
  onnx-asr-cache:
  linguonnx-cache:
```

## Machine Shape

A host that runs the three services together wants:

- **Memory.** Translation dominates. Budget 12 GB for the translation container
  alone, and give each container a hard `mem_limit` so an overrun restarts one
  service instead of OOM-killing the host. See
  [`linguonnx` deployment](https://github.com/OpenVoiceOS/ovos-plugin-linguonnx/blob/dev/docs/deployment.md)
  for how that number is derived. That page shows the settings under `language`,
  which is the section an OVOS device reads. The translate server reads them from
  `translation`:

    ```json
    {
      "translation": {
        "ovos-translate-plugin-linguonnx": {
          "precision": "int8",
          "max_model_mb": 500,
          "oversize_fallback": true,
          "count_cached_as_free": false,
          "max_loaded_mb": 1024,
          "max_concurrent_translations": 1
        }
      }
    }
    ```

    With these values, the formula on that page gives about 11 GB. Without
    `max_loaded_mb` and `max_concurrent_translations`, nothing bounds the memory in
    megabytes.

- **Disk.** The int8 translation models that the default settings select are
  about 150 GB. With the non-commercial models, they are about 180 GB.
  `linguonnx` keeps each downloaded file twice: in the Hugging Face cache and in
  `~/.cache/linguonnx`. Plan twice the model size for the translation volume. The
  [model list](https://github.com/TigreGotico/linguonnx/blob/dev/docs/models.md)
  gives the model sizes. Speech models are a few GB. Put the cache on a volume
  that survives container replacement, and do not put it on the same disk you
  need free.
- **CPU.** Threads matter more than clock. ONNX Runtime uses one thread per core
  by default. Set `PHOONNX_ORT_THREADS` on the TTS container and
  `LINGUONNX_THREADS` on the translation container. The STT plugin has no thread
  setting, so limit that container with the Docker `cpus` or `cpuset` option.
  `OMP_NUM_THREADS`, which the STT and translation images set, does not limit
  ONNX Runtime. Leave headroom so one busy service does not starve the others.

## Persist the Model Cache

None of the images hold voice, speech or translation models. They download on
first use, which means a container without a persistent cache re-downloads tens
of gigabytes on every replacement. The first request for each model after a
replacement then blocks on a real download, several minutes for a large
translation model. Mount the whole cache directory, not one subdirectory of it:

```yaml
volumes:
  - linguonnx-cache:/home/ovos/.cache
```

That covers `~/.cache/huggingface`, where the TTS voices are, and
`~/.cache/linguonnx`, where `linguonnx` copies the translation models.

The STT plugin is different. It keeps its models in
`~/.local/share/ovos_stt_plugin_onnxasr`, outside the cache volume. Set
`XDG_DATA_HOME` on the STT container to a directory in the volume, as the
[compose file](#images-and-compose-file) does. The STT plugin config key
`model_dir` also sets the model directory.

Use a named volume, as above. Docker fills an empty named volume from the image,
with the `ovos` user as owner. A bind mount keeps the owner of the host
directory. The images run as uid 1000, so create the host directory first and
give it to that uid (`chown 1000:1000 <directory>`).

**Prefetch before serving traffic.** A cold cache is slow, not broken, but on a
public endpoint the two are indistinguishable to a user. Download the models you
intend to serve as part of bringing the service up, not as a side effect of the
first request.

- **TTS:** set `PHOONNX_PREFETCH_VOICES` to a comma-separated list of voice ids.
  If a voice fails to download, the container exits and the server does not
  start. With a restart policy, the container then tries again.
- **STT:** set `ONNX_ASR_PREFETCH_MODELS` to a comma-separated list of model ids.
  When the variable is unset, the image fetches the configured model, or
  `nemo-canary-1b-v2` when you configure none. A failed download does not stop
  the start. The download goes to the Hugging Face cache, and the plugin copies
  it into its own model directory at the first load.
- **Translation:** run the prefetch once, with the same volume. This command
  fetches the whole default set. To fetch less, pass only the model ids that you
  serve to `prefetch`.

    ```bash
    docker compose run --rm --entrypoint python translate -c "from linguonnx import load_translator; from linguonnx.model_manager import prefetch; prefetch(*load_translator(precision='int8').models, kind='translate')"
    ```

## Configuration

The three servers differ in where their plugin settings come from. Check each
server's own page before assuming `mycroft.conf` applies:

- The **TTS server** reads the `tts` section of `mycroft.conf`, keyed by plugin
  id. Mount the file read-only:

    ```yaml
    volumes:
      - ./mycroft.conf:/home/ovos/.config/mycroft/mycroft.conf:ro
    ```

- The **STT server** selects its STT plugin via `--engine`; the plugin's own
  settings come from the `stt` section of `mycroft.conf` (keyed by plugin id)
  when no explicit config is passed. Its audio/utterance transformer chains and
  default `lang` also come from `mycroft.conf` ([STT Server](stt-server.md)).
- The **translate server** likewise selects its engines via CLI flags
  (`--tx-engine`/`--detect-engine`), and each plugin's own settings come from
  the `translation.<plugin>` / `language_detection.<plugin>` sections of
  `mycroft.conf` ([Translate Server](translate-server.md)).

A settings block placed in a section a service does not read is ignored
silently. The service starts, answers requests, and runs on defaults while
appearing configured. See [All Configuration Keys](config-all-keys.md) for the
sections that an OVOS device reads. The translate server is different: see
[Translate Server](translate-server.md).

Verify a config applied by observing behaviour, not by reading the file back.
Pick a request whose answer differs between your settings and the defaults, and
watch which one you get. The file being correct and the plugin having read it
are two different claims.

## Operating It

- **Health checks** should hit each server's status endpoint, which answers
  without loading a model. A real request is the wrong health check: it can
  block on a cold download and mark a healthy instance as failed.
- **Upgrades** replace one container at a time. With the cache on a volume, a
  replaced container is warm immediately.
- **Announce what you run.** A public endpoint carries no warranty and no uptime
  guarantee. Say so where the URL is published, and expect people to self-host
  once they depend on it.

## Self-hosting Without the Servers

Running these services is one option, not a requirement. Every capability here
also exists as a plugin that runs directly on the device with no network at all:
`phoonnx` for TTS, `onnx-asr` for STT, and `linguonnx` for translation are the
same code the servers wrap. A server is worth running when several devices
should share one machine's CPU and one copy of the models, not by default.

**Read next:** [Server Compatibility Layers](server-compat-layers.md)

**Related:** [STT Server](stt-server.md) · [TTS Server](tts-server.md) · [TTS Server Deployment](tts-server-deployment.md) · [Translate Server](translate-server.md) · [Translation Plugins](translation-plugins.md) · [Docker Deployment](docker-deployment.md) · [Production Overview](production-overview.md)
