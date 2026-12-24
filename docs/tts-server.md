# OpenVoiceOS [TTS](tts-plugins.md) Server

<!-- agent-hint
covers: ovos-tts-server install, CLI flags, HTTP endpoints, audio cache, transformers and ElevenLabs stream-input
source: OpenVoiceOS/ovos-tts-server:ovos_tts_server/__main__.py, OpenVoiceOS/ovos-tts-server:ovos_tts_server/__init__.py, OpenVoiceOS/ovos-tts-server:ovos_tts_server/routers/elevenlabs.py, OpenVoiceOS/ovos-tts-server:ovos_tts_server/audio_utils.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/tts.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/tts_cache.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/transformer_services.py, OpenVoiceOS/ovos-tts-server-plugin:ovos_tts_plugin_server/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: tts-server-deployment.md
-->

!!! abstract "In a nutshell"
    This is a small standalone program that turns any OVOS text-to-speech voice into a web
    service. Text-to-speech is the part that reads written text aloud. You send it some text
    over a simple web request, and it sends back the spoken audio. This lets one capable machine
    do the talking for many lightweight devices. It can also imitate popular cloud voice services
    (like ElevenLabs or OpenAI), letting software built for those use your own server instead.
    See [TTS plugins](tts-plugins.md) and the [Glossary](glossary.md).

**Lightweight HTTP microservice for any OVOS text‑to‑speech plugin, with an audio cache.**

Wrap your favorite OVOS TTS engine in a FastAPI service. It is ready to deploy locally, in Docker, or behind a load balancer.

The OpenVoiceOS TTS HTTP Server exposes any OVOS TTS plugin over a simple HTTP API. Send text, receive audio. No extra
glue code is required.

---

## Usage Guide

**Install the server**

```bash
pip install -U --pre ovos-tts-server

```

**Configure your TTS plugin**

In your `mycroft.conf` (or equivalent) under the `tts` section:

```json
{
 "tts": {
   "module": "ovos-tts-plugin-xxx",
   "ovos-tts-plugin-xxx": {
     "voice": "xxx"
   }
 }
}

```

`--engine` is mandatory, because the server does not read `tts.module`. In the `tts` section, it reads only the block
that has the name of the engine. Install the TTS plugin in the same environment as the server. For example, the package `phoonnx` provides
the engine `ovos-tts-plugin-phoonnx`: `pip install -U --pre phoonnx`.

**Launch the server**  

```bash
ovos-tts-server \
 --engine ovos-tts-plugin-xxx \
 --host 0.0.0.0 \
 --port 9666

```

**Verify it's running**  

Visit http://localhost:9666/status in your browser or run:

```bash
curl http://localhost:9666/status

```

---

## Command‑Line Options

```bash
$ ovos-tts-server --help
usage: ovos-tts-server [-h] [--engine ENGINE] [--port PORT] [--host HOST] [--cache] [--lang LANG] [--mcp]

options:
  -h, --help            show this help message and exit
  --engine ENGINE       tts plugin to be used
  --port PORT           port number
  --host HOST           host
  --cache               save every synth to disk
  --lang LANG           language the plugin serves; selects its default voice when no
                        voice is configured. Overrides the plugin's configured
                        language.
  --mcp                 mount MCP server at /mcp (requires ovos-tts-server[mcp])

```

Flag details the short help text leaves out: the port defaults to `9666` and the host to
`0.0.0.0`. The [companion plugin](tts-server-deployment.md#companion-plugin) has no default host or port.
Set `"host": "http://<server>:9666"` in its config. Without `host`, it sends the text to public servers.
It calls `/v2/synthesize` by default. To use the legacy `/synthesize/{utterance}` path, set `"v2": false` in its
config.
When `--lang` is omitted, the plugin uses its own configured `lang`, then the top-level
`lang` of `mycroft.conf`. The default of that key is `en-US`.

!!! example "A worked multi-flag invocation"
    Serve a specific engine, override its language to European Portuguese, and cache every
    synthesis to disk for later inspection:

    ```bash
    ovos-tts-server --engine ovos-tts-plugin-phoonnx --cache --lang pt-pt
    ```

    The name of the cache directory holds the voice and the language. That language is the `lang` of the request, or
    else the top-level `lang` of `mycroft.conf`. `--lang` does not change it. Delete the cache directory when you
    change `--lang`. If you do not, a cached sentence can keep the audio of the earlier language.

---

## Technical Explanation

- **FastAPI Core**  
  Spins up a FastAPI application exposing RESTful endpoints for synthesis and status checks.

- **Plugin Loading**  
  `--engine` names any `opm.tts` plugin entry point. It is loaded dynamically via the OVOS Plugin Manager, so you add a voice with no code changes. Plugin config is read from the `tts` section of your `mycroft.conf`.

- **Caching**  
  The server keeps synthesized audio in a temporary cache. With `--cache`, the cache stays after a restart. See
  [Tips & Caveats](#tips-caveats).

- **Compatibility routers**  
  The app also mounts drop-in compatible routers so existing cloud-TTS clients work unchanged: ElevenLabs, OpenAI, Coqui, Google, Amazon Polly, Azure, MaryTTS, Cartesia, Deepgram Aura, and PlayHT. A `GET /utcp` manual advertises the endpoints to UTCP agents. `--mcp` mounts an MCP server at `/mcp` (requires the `mcp` extra).

- **Scalability**  
  Stateless by design — run multiple instances behind NGINX, Traefik, or Kubernetes with round‑robin or load‑based
  routing.

---

## HTTP API Endpoints

| Endpoint                  | Method | Description                                                          |
|---------------------------|--------|---------------------------------------------------------------------|
| `/status`                 | GET    | Returns loaded plugin name, supported `langs`, and `default_lang` / `default_model` / `default_voice`. |
| `/synthesize/{utterance}` | GET    | Legacy: URL‑encoded text in the path → synthesized audio file.      |
| `/v2/synthesize`          | GET    | `utterance` (required) plus optional query params → synthesized audio file. |
| `/v2/synthesize/json`     | GET    | Same query params; returns JSON. HTTP 400 when `utterance` is missing. |
| `/utcp`                   | GET    | UTCP tool-discovery manual (JSON).                                  |
| `/docs`                   | GET    | Interactive OpenAPI (Swagger) docs.                                 |

> `/synthesize/{utterance}` and `/v2/synthesize` return the audio file that the plugin wrote (usually WAV).
> `/v2/synthesize/json` returns `{"mime_type", "data", "phonemes"}`, where `data` is the audio in base64.
> A query parameter on a native synthesis endpoint (other than `utterance`) reaches the plugin only when the `get_tts` method of the plugin declares a parameter with that name. The server drops the other parameters without an error.
> 💡 This allows `"voice"` and `"lang"` to be set per-request at runtime rather than only by plugin config at load time (for plugins that support it). A missing `utterance` returns HTTP 400.
> By default, the audio cache key holds only the plugin, voice, language and text. A different value of another parameter then does not make new audio. A plugin can add its own parameters to the key.

!!! warning "Alpha channel only"
    The `/v2/synthesize/json` endpoint needs a prerelease of `ovos-tts-server`. The stable release does not have it.

    The prerelease of `phoonnx` adds the speaker, the voice reference and the speech scales to the audio cache key.

---

## Transformer Pipelines

!!! warning "Alpha channel only"
    The transformer chains need a prerelease of `ovos-tts-server`. The stable release does not run them.

The server can run OVOS [dialog transformer](dialog-transformers.md) and [TTS transformer](tts-transformers.md) plugins around
synthesis, on every synthesis surface (native endpoints and vendor-compat routers alike):

- **Dialog transformers** rewrite the *text* before it reaches the TTS plugin (e.g. text
  normalization, profanity filtering, per-locale rewrites).
- **TTS transformers** post-process the *synthesized audio* (e.g. loudness normalization,
  effects).

Loading is config-gated and opt-in via the standard `mycroft.conf` sections. With no config,
the server runs no transformers:

```json
{
  "dialog_transformers": {
    "ovos-dialog-transformer-openai-plugin": {
      "key": "sk-...",
      "rewrite_prompt": "Explain like I'm five"
    }
  }
}

```

The package [ovos-openai-plugin](https://github.com/OpenVoiceOS/ovos-openai-plugin) provides this plugin
(`pip install -U --pre ovos-openai-plugin`). Without `rewrite_prompt`, the plugin does not change the text.

TTS transformers go in the `tts_transformers` section. Do not load `ovos-tts-transformer-sox-plugin` in this server.
With SoX installed and no `default_effects` in the block of the plugin, the plugin returns no audio file, and every
synthesis request fails. With `default_effects` set, the plugin raises an error, and the server returns the audio
without the effect.

---

## ElevenLabs Streaming (`stream-input`)

Every ElevenLabs-compatible route sits behind the `/elevenlabs` prefix. Point an ElevenLabs
SDK at `http://<host>:9666/elevenlabs`, not at the server root. See [Server Compatibility
Layers](server-compat-layers.md).

The plain HTTP routes are `/elevenlabs/v1/voices`, `/elevenlabs/v1/models` and
`/elevenlabs/v1/text-to-speech/{voice_id}`. The server also implements ElevenLabs' WebSocket
streaming protocol, at `/elevenlabs/v1/text-to-speech/{voice_id}/stream-input`. This lets clients written
against the real ElevenLabs streaming SDK work unmodified.

The client connects with the voice in the path, then sends JSON text frames. The server reads two query parameters,
`output_format` (default `mp3_44100_128`) and `language_code`. It accepts and ignores `model_id`, `sync_alignment`,
`voice_settings` and `generation_config`, and it sends no alignment data. Synthesis starts only on a `flush` frame or
on the EOS frame. There is no automatic chunk schedule. The frames are:

1. **BOS**: `{"text": " ", "voice_settings": {...}, "generation_config": {...}}` opens the
   stream (its text payload is a single space and carries no content).
2. **Content**: `{"text": "Hello there "}`, repeated. Text accumulates until a generation
   is triggered.
3. `{"flush": true}` (optionally with more text) forces the buffered text to synthesize
   immediately.
4. **EOS**: `{"text": ""}` closes the stream. Whatever is buffered is generated, then the
   connection terminates.

The server answers with JSON frames carrying base64-encoded audio
(`{"audio": "<base64>", "isFinal": null, ...}`) and a final frame with no audio and
`isFinal: true`. The `xi-api-key` header (or `xi_api_key` in the BOS message) is accepted
but ignored. A self-hosted server has no keys to check.

---

!!! tip "Deploying this server"
    Pointing an OVOS instance at this server with the companion client plugin, or running
    the server itself in Docker? See [TTS Server Deployment](tts-server-deployment.md).

## Tips & Caveats

- **Audio formats**: the native endpoints return the file that the plugin writes, usually WAV. The compatibility
  routes can convert it to mp3, OGG or FLAC. For this, install the `audio` extra
  (`pip install -U --pre "ovos-tts-server[audio]"`) and `ffmpeg`. Without the extra, the routes return WAV data, also
  when the client asks for mp3. mp3 is the default of the OpenAI and ElevenLabs routes. The Amazon Polly route labels
  this WAV data with the requested type. The Coqui and MaryTTS routes do no conversion. The ElevenLabs `pcm_*` and
  `ulaw_*` formats need no extra.

- **Audio cache and disk use**: the server reuses the audio for the same text, voice and language, with or without
  `--cache`. Without `--cache`, the files go to `tts/<plugin>/<voice>/<lang>` under the system temporary directory.
  With `--cache`, they go to `mycroft/<plugin>/<voice>/<lang>` under the XDG cache directory (`~/.cache` by default).
  `<voice>` is `default` when no voice is set. The server reuses the files in the XDG cache after a restart, also
  without `--cache`. If the plugin block sets `preloaded_cache`, that directory replaces the XDG one. The server
  deletes no cache file, so these directories grow without limit. `--cache` overrides `persist_cache` from
  `mycroft.conf`. To stop the reuse of audio, set `"enable_cache": false` in the block of the plugin. The server still
  writes the audio files. With a TTS transformer loaded, each request also leaves a copy of the audio in the temporary
  directory.


- **Security**: the server has no authentication. It accepts and ignores API keys and tokens, allows all CORS origins,
  and listens on `0.0.0.0` by default. Put a reverse proxy (NGINX, Traefik) in front for authentication, TLS and rate
  limits. See [stt-server: a minimal NGINX server block](stt-server.md#tips-caveats) for a worked example.
  The same shape applies here, just point `proxy_pass` at port 9666 instead of 8080.

- **Plugin Dependencies**: Some voices require native libraries (e.g., TensorFlow). Bake them into your Docker image to
  avoid runtime surprises.

---

## Links & References

- **TTS Server GitHub**: https://github.com/OpenVoiceOS/ovos-tts-server


- **Companion Plugin**: https://github.com/OpenVoiceOS/ovos-tts-server-plugin


- **Docker Images**: https://github.com/OpenVoiceOS/ovos-docker-tts


- **OVOS Plugin Manager**: https://github.com/OpenVoiceOS/ovos-plugin-manager

---
**Read next:** [Translate Server](translate-server.md)
**Related:** [TTS Server Deployment](tts-server-deployment.md) · [STT Server](stt-server.md) · [Server Compatibility Layers](server-compat-layers.md) · [TTS Plugins](tts-plugins.md) · [Privacy & Security](privacy-security.md)