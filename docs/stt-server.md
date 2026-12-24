# OpenVoiceOS [STT](stt-plugins.md) HTTP Server
<!-- agent-hint
covers: The ovos-stt-server command, its HTTP API and server transformers, the ovos-stt-plugin-server client, the listener fallback STT engine and Docker deployment.
source: OpenVoiceOS/ovos-stt-http-server:ovos_stt_http_server/__init__.py, OpenVoiceOS/ovos-stt-http-server:ovos_stt_http_server/__main__.py, OpenVoiceOS/ovos-stt-http-server:ovos_stt_http_server/audio_utils.py, OpenVoiceOS/ovos-stt-server-plugin:ovos_stt_plugin_server/__init__.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/transformer_services.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: stt-plugins.md
-->

!!! abstract "In a nutshell"
    This is a small standalone program that turns any OVOS speech-to-text engine into a web
    service. Speech-to-text is the part that converts spoken audio into written text. Once it's
    running, other devices on your network (or the internet) can send it audio over a simple web
    request and get back the transcribed text. This lets one capable machine do the listening for
    many lightweight devices. It can even pretend to be popular cloud services (like OpenAI
    Whisper or Google), so software written for those works against your own server unchanged.
    See [STT plugins](stt-plugins.md) and the [Glossary](glossary.md).

**Lightweight HTTP microservice for any OVOS speech‑to‑text plugin.**

The OpenVoiceOS STT HTTP Server wraps your chosen OVOS STT plugin inside a FastAPI service, with optional audio language detection. This makes it easy to deploy on your local machine, in Docker, or behind a load balancer.

---

## Usage Guide

**Install the server**

!!! warning "Alpha channel only"
    This page describes the prerelease server. Of the endpoints on this page, the stable
    `ovos-stt-http-server` has only `/status`, `/stt`, `/lang_detect` and `/docs`, and its `/stt`
    endpoint reads an audio file, not raw PCM. It has no compatibility routers, no transformers,
    no `/stt/json`, no `/utcp`, no `--mcp` flag and no `audio` or `mcp` extra. Install the server
    from the prerelease channel:

    ```bash
    pip install -U --pre ovos-stt-http-server
    ```

**Choose your STT plugin**

You name the plugin to serve with the `--engine` flag (below). When no explicit config is
passed, the server reads the plugin's own section from `mycroft.conf` (`stt.<plugin-id>`),
matching `OVOSSTTFactory` behavior, so a mounted config file can select the model, device,
and other plugin settings. With no config file present, the plugin runs with its built-in
defaults.

A normal OVOS install (not this server) selects its STT plugin under the `stt` section instead:

```json
{
 "stt": {
   "module": "ovos-stt-plugin-xxx",
   "ovos-stt-plugin-xxx": {
     "model": "xxx"
   }
 }
}

```

**Launch the server**  

```bash
ovos-stt-server \
 --engine ovos-stt-plugin-xxx \
 --host 0.0.0.0 \
 --port 8080

```

**Verify it's running**  

Visit [http://localhost:8080/status](http://localhost:8080/status) in your browser or run:  

```bash
curl http://localhost:8080/status

```

---

## Command‑Line Options

```bash
$ ovos-stt-server --help
usage: ovos-stt-server [-h] --engine ENGINE [--lang-engine LANG_ENGINE] [--port PORT] [--host HOST] [--multi] [--mcp]

options:
  -h, --help            show this help message and exit
  --engine ENGINE       stt plugin to be used
  --lang-engine LANG_ENGINE
                        audio language detection plugin to be used
  --port PORT           port number
  --host HOST           host
  --multi               Load a plugin instance per language (force lang support)
  --mcp                 mount MCP server at /mcp (requires ovos-stt-http-server[mcp])

```

The short help text leaves out the defaults: the port defaults to `8080` and the host to
`0.0.0.0`, and `--engine` is the one required flag.

---

## Technical Explanation

- **FastAPI core**  
  The server is a FastAPI app served by `uvicorn`, exposing REST endpoints.

- **Plugin wrapping**  
  `--engine` names any `opm.stt` plugin entry point (Whisper, Deepgram, and so on). It is loaded dynamically via the OVOS Plugin Manager. When no explicit config is passed, the server reads the plugin's own section from `mycroft.conf` (`stt.<plugin-id>`), matching `OVOSSTTFactory` behavior, so a mounted config file can select model, device, and other plugin settings.

- **Language detection**  
  `--lang-engine` names an `opm.transformer.audio` plugin implementing `AudioLanguageDetector`. When a `/stt` request passes `lang=auto`, audio is routed through it before transcription.

- **Multi-model mode**  
  `--multi` loads one engine instance per language on demand (one model per `lang`), instead of a single shared model.

- **Compatibility routers**  
  Beyond the native endpoints, the app mounts drop-in compatible routers so existing cloud-STT clients work unchanged. Examples are Wit.ai (`POST /wit/speech`, override the SDK host with the `WIT_URL` env var) and Chromium speech-api (`POST /speech-api/v2/recognize`). The app also routes for OpenAI Whisper, Whisper.cpp server, Deepgram, Google, AssemblyAI, Azure, IBM Watson, AWS Transcribe, Vosk, Speechmatics, Gladia, ElevenLabs Scribe, Groq, and Kaldi GStreamer. See `/docs` for the authoritative set. A `GET /utcp` manual advertises the endpoints to UTCP agents. An MCP endpoint mounts at `/mcp` on the same port when the server is started with `--mcp` (requires `pip install -U --pre 'ovos-stt-http-server[mcp]'`). The extra alone does not mount it.

    !!! note "The `mcp` extra depends on `fastmcp`"
        The extra is called `mcp` and it requires `fastmcp>=4.1.1`. `fastmcp` installs the
        official `mcp` SDK 2.x as a dependency. MCP SDK 2.0 has no `mcp.server.fastmcp.FastMCP`,
        so a server that imports that symbol fails to start on the 2.x SDK. This server *serves* MCP with
        `fastmcp`; a client consuming a different MCP server (like `ovos-mcp-toolbox`, see
        [Agent Tool Plugins](tool-plugins.md)) uses the official `mcp` SDK instead.

- **Scalability**  
  The `/stt`, `/stt/json` and `/lang_detect` endpoints keep no state between requests, so you can run several instances behind a load balancer or in Kubernetes. The AssemblyAI, Gladia, Speechmatics and AWS Transcribe routers keep uploads or jobs in memory. For those routers, send all requests of one client to the same instance.

---

## HTTP API Endpoints

Native endpoints:

| Endpoint       | Method | Description                                                |
| -------------- | ------ | ---------------------------------------------------------- |
| `/status`      | GET    | Returns `{status, plugin, lang_plugin}`.                  |
| `/stt`         | POST   | Raw audio bytes in the body (query: `lang`, `sample_rate` default `16000`, `sample_width` default `2`) → plain‑text transcript. With `lang=auto`, language is detected first. |
| `/stt/json`    | POST   | JSON body `{audio_b64, lang, sample_rate, sample_width}` → JSON `{text, lang}`. HTTP 400 for empty or bad base64. UTCP clients call this endpoint. |
| `/lang_detect` | POST   | Raw audio bytes (query: `valid_langs`) → JSON `{ "lang": "en", "conf": 0.83 }`. |
| `/utcp`        | GET    | UTCP tool-discovery manual (JSON).                        |
| `/docs`        | GET    | Interactive FastAPI OpenAPI docs.                         |

If a request to `/stt` or `/stt/json` has no `lang`, the server uses the `lang` value of its
`mycroft.conf` (default `en-US`). Send `lang=auto` to detect the language. If detection is not
available, the server uses the configured language. The server answers HTTP 400 in these cases:

- It cannot resolve a language.
- The engine refuses a language that is not in the list of languages that it advertises.
- The audio ends inside a sample.

Compatibility routers (selection): `POST /wit/speech` (Wit.ai), `POST /speech-api/v2/recognize` (Chromium), plus OpenAI/Deepgram/Google/etc. See `/docs` for the full list.

### OpenAI-Compatible Translation Endpoint

`POST /openai/v1/audio/translations` mirrors OpenAI's Whisper translations endpoint. OpenAI's
contract for this endpoint always returns **English**, regardless of the spoken language. So
after transcribing, the request runs an extra translate step with an OVOS translate plugin.
`language.translation_module` names the plugin, and the default configuration selects
`ovos-translate-plugin-server`. Install it on the server host:

```bash
pip install -U --pre ovos-translate-server-plugin
```

If this plugin does not load, the default configuration tries `ovos-google-translate-plugin`.
If no translate plugin loads, or the translation fails, the endpoint returns the untranslated
transcript.

`ovos-translate-plugin-server` sends the transcript to public translation servers unless you
set its `host`. This example points it at your own [Translate Server](translate-server.md):

```json
{
  "language": {
    "translation_module": "ovos-translate-plugin-server",
    "ovos-translate-plugin-server": {
      "host": "http://localhost:9686"
    }
  }
}
```

---

## Transformer Pipelines

The server can run OVOS transformer plugins around transcription. Both hooks live in the
model containers, so **every** surface gets them: the native `/stt` endpoint, all
vendor-compat routers, the websocket streaming routes, MCP, and even UTCP.

- **[Audio transformers](audio-transformers.md)** run *before* the STT stage. When the chain includes an
  `AudioLanguageDetector` (like the `--lang-engine` mentioned above), its detected language
  resolves `lang=auto` (an explicitly requested language always wins).
- **Utterance transformers** rewrite the *transcript* after ASR, before it is returned.

Each chain loads the plugins that its `mycroft.conf` section names. The default
configuration of `ovos-config` names no audio transformer. It names three utterance
transformers: `ovos-utterance-normalizer`, `ovos-utterance-cancel-plugin` and
`ovos-utterance-corrections-plugin`. The server runs each of these that is installed. To stop
one, set `"active": false` in its entry:

```json
{
  "utterance_transformers": {
    "ovos-utterance-normalizer": {"active": false}
  }
}
```

To add a plugin, name it in the section:

```json
{
  "audio_transformers": {
    "ovos-audio-transformer-plugin-speechbrain-langdetect": {}
  },
  "utterance_transformers": {
    "ovos-utterance-corrections-plugin": {}
  }
}

```

Chains run in ascending priority order. An explicit `"order"` list in a section wins over
priorities. In multi-model mode (`--multi`) one set of transformer instances is shared
across the per-language engines. See the
[transformer plugins reference](transformer-plugins.md) for the full contract.

!!! tip "Server-side transforms are a client-invisible change"
    An utterance transformer on the server means clients receive a **different transcript**
    than what the STT engine actually heard. Use it deliberately: for fleet-wide vocabulary
    corrections, language routing via an `AudioLanguageDetector`, or server-side audio
    cleanup for thin clients. Never enable the same plugin on both the server and a
    downstream OVOS stack that also runs transformers, or it will run twice.

---

## Companion Plugin

To point a OpenVoiceOS (or compatible project) to a STT server you can use the companion plugin.

!!! note "Package name vs. repository name"
    The PyPI package is `ovos-stt-plugin-server`, but its source repository is named
    `OpenVoiceOS/ovos-stt-server-plugin` (the words are swapped). Both names refer to the same
    plugin. Use the pip name to install, the repo name to find the source.

**Install**  

```bash
pip install -U --pre ovos-stt-plugin-server

```

!!! note "Key name: `urls`, not `host`"
    This STT companion plugin reads the **`urls`** key (a list of strings). The
    [TTS companion plugin](tts-server-deployment.md#companion-plugin) reads a different key,
    **`host`**. The two are not interchangeable. If you set the wrong key, the
    plugin does not error. It silently ignores the value and falls back to the
    public servers described below.

**Configure**

Point it at your own server (localhost, or wherever you run the container above):

```jsonc
{
  "stt": {
    "module": "ovos-stt-plugin-server",
    "ovos-stt-plugin-server": {
      "urls": ["http://localhost:8080/stt"],
      "verify_ssl": true,
      "user_agent": "my-ovos-client",
      "timeout": 5
    }
  }
}

```

**Restart and verify**

After editing the config, restart the client so it picks up the change, then confirm it
is actually talking to your server:

```bash
# raspOVOS
ovos-restart

# ovos-installer, virtualenv method on Linux
systemctl --user restart ovos.service

# ovos-installer, virtualenv method with Raspberry Pi tuning (system units)
sudo systemctl restart ovos.service
```

Set `"log_level": "DEBUG"` in `mycroft.conf`, restart the client, and say a command. Then read
the voice log:

- `chosen url http://localhost:8080/stt` shows the server that the plugin tries. If
  `STT request to http://localhost:8080/stt failed` follows, that server gave no transcript.
- `Using public servers` shows that the plugin did not read your `urls`.

The access log of your STT server also shows each request.

**Audio language detection**

The `/lang_detect` endpoint needs a language detector on the server. Install one on the server
host and name it with `--lang-engine`:

```bash
pip install -U --pre ovos-audio-transformer-plugin-speechbrain-langdetect
ovos-stt-server --engine ovos-stt-plugin-xxx \
 --lang-engine ovos-audio-transformer-plugin-speechbrain-langdetect
```

Without `--lang-engine`, `/lang_detect` answers HTTP 501 in `--multi` mode, or when the STT
plugin cannot detect language. A request with exactly one language in `valid_langs` gets that
language back, and the server runs no detection.

On the client, configure the detector plugin:

```jsonc
{
  "audio_transformers": {
    "ovos-audio-lang-server-plugin": {
      "urls": ["http://localhost:8080/lang_detect"],
      "verify_ssl": true
    }
  }
}

```

!!! danger "`audio_transformers` goes at the top level, not under `listener`"
    A stable `ovos-dinkum-listener` constructs the plugin with no config, so the plugin falls
    back to `AudioTransformer._read_mycroft_conf()`, which reads the **top-level**
    `audio_transformers` block only. A `listener.audio_transformers` block never reaches this
    plugin.

    With a stable `ovos-dinkum-listener`, put the block only under `listener` and `urls` is
    silently empty. The plugin then falls back to its built-in default. If you configure more
    than one language, it posts your audio to a public server on the internet. There is no error
    to notice.

!!! warning "Alpha channel only"
    A prerelease `ovos-dinkum-listener` reads only the top-level block to select the
    detectors that it loads, and it passes each detector its entry from that block. It ignores a
    `listener.audio_transformers` block and logs no warning. With the block only under
    `listener`, the prerelease listener does not load the plugin, so the plugin detects no
    language. A stable `ovos-dinkum-listener` selects its detectors from
    `listener.audio_transformers`, so a stable install needs the plugin name there too.

The STT client also accepts the singular `url` key (a single string or a list) as an alias
for `urls`. It takes precedence over `urls` when both are set. The lang-detect classifier
reads `urls` only. The optional `user_agent` (STT client and
lang-detect classifier alike) overrides the request `User-Agent` sent to servers. The default
is the `requests` library string, `python-requests/<version>`.

!!! warning "No `urls` configured → public servers, not local failure"
    If you omit `urls` entirely, the plugin does **not** fail. It silently falls back to a
    small built-in list of **public** OVOS STT servers (shuffled, tried in order) run by
    community members. That's convenient for a quick test, but it means your audio leaves your
    network by default unless you set `urls` yourself. Always set `urls` explicitly for any
    real deployment.

--8<-- "snippets/community-servers.md"

See [STT plugins](stt-plugins.md) for fully offline engines if you'd rather not depend on any server.

`urls` semantics:

- **List, tried in order until one succeeds**: if you list more than one server, the plugin
  tries each in turn (each attempt bounded by `timeout`, default 5 seconds) and returns the
  first successful transcription. It does not race them in parallel.
- **`timeout`** is per-attempt, in seconds, not a total budget across the whole list.
- A request that exhausts every URL without success raises no exception from the plugin call
  itself. The caller (the listener, below) just gets no transcript back.

### Listener-side fallback: a second STT engine, separate from the URL retry

Independent of this plugin's own multi-URL retry,
[`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener) (see
[Speech service](speech-service.md)) supports a completely separate **fallback STT engine**.
This is a second plugin. Configure it under the `stt` section:

```jsonc
{
  "stt": {
    // primary engine, offline
    "module": "ovos-stt-plugin-fasterwhisper",
    // fallback engine
    "fallback_module": "ovos-stt-plugin-server",
    "ovos-stt-plugin-server": {
      "urls": ["http://localhost:8080/stt"]
    }
  }
}

```

The listener calls the fallback engine only when the primary engine raises an error or returns
an empty list. The base `STT` class returns a one-item list even when the transcript is empty.
With a plugin that keeps this behavior, such as `ovos-stt-plugin-fasterwhisper` or
`ovos-stt-plugin-server`, an empty transcript does not start the fallback engine. If every server
URL of `ovos-stt-plugin-server` fails, the fallback engine also does not run. A plugin with its
own `transcribe` method, such as `ovos-stt-plugin-chromium`, can return an empty list, and then
the fallback engine runs.

---

## Docker Deployment

**Create a Dockerfile**

```dockerfile
FROM python:3.11-slim
RUN pip install -U --pre ovos-stt-http-server
RUN pip install -U --pre {YOUR_STT_PLUGIN}
ENTRYPOINT ["ovos-stt-server", "--engine", "{YOUR_STT_PLUGIN}"]

```

The console script is `ovos-stt-server` (not `ovos-stt-http-server`, which is the PyPI package name).

**Build & Run**

```bash
docker build -t my-ovos-stt .
docker run -p 8080:8080 my-ovos-stt

```

Pre-built containers are also available via the [ovos-docker-stt](https://github.com/OpenVoiceOS/ovos-docker-stt) repository.

---

## Tips & Caveats

- **`/stt` takes raw audio bytes, not a multipart upload.** Send the PCM bytes as the request body (`curl --data-binary @audio.raw http://localhost:8080/stt`). Pass `sample_rate`/`sample_width` as query params if they differ from the 16000/2 defaults. Those defaults are assumed when reading the raw body.

- **Audio Formats**: the native `/stt` endpoint reads the body as raw PCM. It does not read a
  WAV header, so set `sample_rate` and `sample_width` to match the audio, and send mono audio.
  The other routes differ:
    - `/stt/json` reads a WAV header.
    - The OpenAI, ElevenLabs and Groq routers read WAV. They also read FLAC, MP3, OGG, M4A and
      WebM when the server has the `audio` extra
      (`pip install -U --pre 'ovos-stt-http-server[audio]'`) and the `ffmpeg` program. Without the
      extra or `ffmpeg`, they answer HTTP **501**.
    - The Whisper.cpp routes need the same extra and program for formats other than WAV.
    - The Deepgram `POST /deepgram/v1/listen` route and the Gladia and Speechmatics upload routes
      read the bytes as 16 kHz 16-bit mono PCM.
    - The Azure REST route (`POST /azure-stt/cognitiveservices/v1`) accepts only WAV.
    - The Chromium `POST /speech-api/v2/recognize` route reads FLAC unless the `Content-Type`
      names another format. For FLAC it needs the `audio` extra and `ffmpeg`. Without `pydub`, it
      reads FLAC and other containers as raw 16 kHz 16-bit PCM.


- **Securing Endpoints**: Consider putting a reverse proxy (NGINX, Traefik) in front for SSL or API keys. Minimal NGINX server block, proxying plain HTTP to the server on port 8080:

  ```nginx
  server {
      listen 80;
      server_name stt.example.lan;

      location / {
          proxy_pass http://127.0.0.1:8080;
          proxy_set_header Host $host;
      }
  }
  ```

  Add TLS yourself, for example with `certbot --nginx` (see the
  [Certbot documentation](https://certbot.eff.org/)). See also
  [tts-server: reverse proxy](tts-server.md#tips-caveats) for the TTS side.


- **Plugin Dependencies**: Some STT engines require heavy native libraries. Bake them into your Docker image.

---

## Links & References

- OVOS STT HTTP Server GitHub: [OpenVoiceOS/ovos-stt-http-server](https://github.com/OpenVoiceOS/ovos-stt-http-server)


- Companion Plugin: [OpenVoiceOS/ovos-stt-server-plugin](https://github.com/OpenVoiceOS/ovos-stt-server-plugin)


- Docker Images: [OpenVoiceOS/ovos-docker-stt](https://github.com/OpenVoiceOS/ovos-docker-stt)


- OVOS Plugin Manager: [OpenVoiceOS/ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager)

---
**Read next:** [TTS Server](tts-server.md)
**Related:** [Translate Server](translate-server.md) · [Server Compatibility Layers](server-compat-layers.md) · [STT Plugins](stt-plugins.md) · [Privacy & Security](privacy-security.md)