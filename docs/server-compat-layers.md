# Server Compatibility Layers

<!-- agent-hint
covers: vendor-compatible API routes of the STT, TTS, translate and persona servers
source: OpenVoiceOS/ovos-stt-http-server:ovos_stt_http_server/__init__.py, OpenVoiceOS/ovos-stt-http-server:ovos_stt_http_server/audio_utils.py, OpenVoiceOS/ovos-tts-server:ovos_tts_server/__init__.py, OpenVoiceOS/ovos-tts-server:ovos_tts_server/audio_utils.py, OpenVoiceOS/ovos-translate-server:ovos_translate_server/__init__.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: stt-server.md
-->

!!! abstract "In a nutshell"
    The OVOS servers (for speech-to-text, text-to-speech, translation, and chat personas) can *impersonate* popular commercial services such as OpenAI, Google, DeepL, and ElevenLabs. The tables below list which imitations each server offers. The benefit is simple: an app written to talk to one of those services can point at your own OVOS server instead, with no code changes. Think of it as a power adapter that lets the same plug fit a different socket. See the [STT Server](stt-server.md), [TTS Server](tts-server.md), [Translate Server](translate-server.md), and [Persona Server](persona-server.md) pages, or the [Glossary](glossary.md).

Each OVOS service server exposes vendor-prefixed routers. Existing clients and integrations can point at these routes. Each router accepts the vendor's request shape and translates it to the native OVOS plugin call. A router does not support every feature or every audio format of the vendor's API.

!!! warning "A compatible wire format does not guarantee identical capabilities"
    Matching a vendor's request and response shape does not always mean the *behavior*
    underneath matches, especially around streaming. For example, the TTS server's
    ElevenLabs `stream-input` WebSocket router accepts text incrementally. It sends audio
    back in frames, exactly like the real ElevenLabs protocol. Underneath, though, each
    buffered chunk of text is still synthesized with one ordinary, blocking call to the
    configured OVOS TTS plugin. Only the resulting complete audio is sliced into
    fixed-size frames afterward. Most OVOS TTS plugins do not support true incremental,
    word-by-word synthesis. The first audio frame is not available until that chunk has
    finished generating in full. Clients built around the real API's low first-byte
    latency may not see the same latency here. Check the specific router and the
    underlying plugin's capabilities before assuming parity beyond the wire format.

    The server synthesizes the buffered text only when the client sends `{"flush": true}` or the end-of-input message `{"text": ""}`.
    It does not apply the `chunk_length_schedule` of `generation_config`.
    See [ElevenLabs streaming](tts-server.md#elevenlabs-streaming-stream-input).

!!! danger "No authentication"
    The servers accept the vendor's API key or token and do not check it.
    They listen on all network interfaces by default.
    If other people can reach a server, put a reverse proxy with authentication in front of it.
    See [Privacy & Security](privacy-security.md).

---

## Pattern

Each compat router is a self-contained FastAPI `APIRouter` mounted under a fixed vendor prefix. The router:

1. Accepts the vendor's HTTP contract (paths, query params, request/response bodies).
2. Translates the request into a call to the server's engine: the STT plugin, the TTS plugin, the translation plugin or the persona.
3. Returns the vendor's expected response format.

All compat routers load with no feature flag, with two exceptions. `/vosk-webrtc` in the STT server needs `aiortc` installed. The TTS server does not mount the WebSocket router for the Azure Speech SDK (`ovos_tts_server.routers.azure_ws`). Only the HTTP route of `/azure-tts` is available, unless you include that router in your own app.

The base URL of a client starts with `http://<host>:<port><prefix>`, or with `ws://<host>:<port><prefix>` for a WebSocket route. `/vosk` and `/client` have WebSocket routes only.
The default ports are:

- STT server: `8080`
- TTS server: `9666`
- Translate server: `9686`
- Persona server: `8337`

---

## STT Server Compat Routes

!!! warning "Alpha channel only"
    The stable `ovos-stt-http-server` has none of these routes and no `audio` extra. Install the server from the prerelease channel: `pip install -U --pre 'ovos-stt-http-server[audio]'`.

Routers are implemented in `ovos_stt_http_server.routers`.

The `audio` extra installs `pydub`, which needs the `ffmpeg` program on the server host.

The routes do not all accept the same audio formats:

- The OpenAI, Groq, ElevenLabs and whisper.cpp upload routes read WAV. With the extra and `ffmpeg`, they also read compressed audio. Without `pydub`, they answer HTTP 501 to compressed audio.
- The Chromium `speech-api` route takes FLAC by default, so it also needs the extra and `ffmpeg`. Without `pydub`, it reads the bytes as raw PCM.
- The Deepgram HTTP route (`POST /deepgram/v1/listen`), the Gladia upload and the Speechmatics batch job read raw 16 kHz 16-bit mono PCM only.
- The Google, IBM Watson, Wit.ai and AssemblyAI HTTP routes read WAV or raw PCM.
- The Azure HTTP route reads WAV only.
- The AWS batch job reads a WAV file in a `data:` URI only. It does not fetch S3 URIs.
- The WebSocket routes read raw PCM. They need a WebSocket library, which the package does not install: `pip install websockets`. Without it, the server refuses WebSocket connections.

See [STT Server](stt-server.md#tips-caveats).

| Prefix | Vendor |
|--------|--------|
| `/openai` | OpenAI Whisper (`/openai/v1/audio/transcriptions`, plus `/openai/v1/audio/translations` — transcribes then translates to English via the configured OVOS translate plugin) |
| `/deepgram` | Deepgram |
| `/google` | Google Cloud Speech |
| `/assemblyai` | AssemblyAI |
| `/speechmatics` | Speechmatics |
| `/azure-stt` | Microsoft Azure Speech |
| `/aws` | AWS Transcribe |
| `/watson/speech-to-text` | IBM Watson STT |
| `/wit` | Wit.ai |
| `/vosk` | Vosk-server WebSocket |
| `/vosk-webrtc` | Vosk WebRTC variant |
| `/whisper-cpp` | whisper.cpp HTTP server |
| `/gladia` | Gladia |
| `/groq` | Groq Whisper |
| `/elevenlabs` | ElevenLabs Scribe |
| `/speech-api` | Chromium/Google `speech-api` |
| `/client` | Kaldi GStreamer Server |

---

## TTS Server Compat Routes

`pip install -U --pre 'ovos-tts-server[audio]'`. Routers are implemented in `ovos_tts_server.routers`.

The `audio` extra installs `pydub`, which needs the `ffmpeg` program on the server host.
Without the extra, the server cannot encode MP3, Ogg or FLAC, and it returns WAV audio.
The OpenAI and ElevenLabs clients ask for MP3 by default.
See [TTS Server](tts-server.md#tips-caveats) and [TTS Server Deployment](tts-server-deployment.md).

| Prefix | Vendor |
|--------|--------|
| `/elevenlabs` | ElevenLabs (HTTP `/v1/text-to-speech/{voice_id}` plus the `stream-input` WebSocket streaming protocol) |
| `/openai` | OpenAI TTS (`/openai/v1/audio/speech`). The route ignores `voice` and `speed`: the plugin uses its configured voice. |
| `/coqui` | Coqui TTS |
| `/google-tts` | Google Cloud TTS |
| `/amazon-polly` | Amazon Polly |
| `/azure-tts` | Microsoft Azure TTS |
| `/cartesia` | Cartesia |
| `/deepgram` | Deepgram Aura |
| `/playht` | PlayHT |
| `/marytts` | MaryTTS (`/marytts/process`, `/marytts/voices`, `/marytts/locales`). The same routes are also at the root (`/process`, `/voices`, `/locales`). |

---

## Translate Server Compat Routes

!!! warning "Alpha channel only"
    The stable `ovos-translate-server` has none of these routes. Install the server from the prerelease channel: `pip install -U --pre "ovos-translate-server>=0.11.4a1"`.

Routers are implemented in `ovos_translate_server.routers`.

| Prefix | Vendor |
|--------|--------|
| `/libretranslate` | LibreTranslate |
| `/deepl` | DeepL v2 |
| `/deeplx` | DeepLX |
| `/google` | Google Translate v2 |
| `/azure` | Azure Translator v3 |
| `/amazon` | Amazon Translate |
| `/lingva` | Lingva Translate |

The compat routers call the `translate()` method of the translation plugin.
When a vendor request gives no source language, the plugin gets none, also when a detection plugin is set.
The DeepLX, LibreTranslate, Lingva and Amazon routers do the same for the value `auto`.
`ovos-translate-plugin-nllb` needs a source language, so such a request fails with HTTP 500.
With NLLB, set the source language in the client.
See [Translate Server](translate-server.md).

---

## Persona Server Compat Routes

!!! warning "Alpha channel only"
    Install the persona server from the prerelease channel: `pip install -U --pre ovos-persona-server`.

`create_persona_app()` mounts the routes below, the Anthropic, Gemini, Cohere, HuggingFace TGI and AWS Bedrock routers included.
It mounts a chat router at prefix `/openai/v1` (`POST /openai/v1/chat/completions`,
OpenAI-compatible), an Ollama router at prefix `/ollama/api`, and a UTCP router (`GET /utcp`, `GET /tools/manual`, `POST /tools/{name}`).
It also mounts `/mcp` when started with the `--mcp` flag (which requires the `mcp` extra — the extra alone does not expose the endpoint).

| Prefix | Vendor |
|--------|--------|
| `/openai/v1` | OpenAI-compatible chat, completions, models, embeddings, files and vector stores |
| `/ollama/api` | Ollama |
| `/cohere/v1` | Cohere |
| `/tgi` | HuggingFace TGI |
| `/bedrock/model` | AWS Bedrock |
| `/gemini/v1beta/models`, `/gemini/v1/models` | Google Gemini |
| `/anthropic/v1` | Anthropic |
| `/utcp`, `/tools` | UTCP tool manifest (`GET /utcp` or `GET /tools/manual`) and invocation (`POST /tools/{name}`) |
| `/mcp` | MCP server (requires the `mcp` extra) |

The unprefixed paths `/v1/...` and `/api/...` are deprecated aliases.
`/v1` covers the chat, completions, models and embeddings routes, and `/api` covers the Ollama routes.
See [Persona Server](persona-server.md) for the routes of each vendor.

### OpenAI-compatible example

```python
import openai

# The server does not check the key, but the client needs a non-empty value
client = openai.OpenAI(api_key="unused", base_url="http://localhost:8337/openai/v1")
response = client.chat.completions.create(
    model="",
    messages=[{"role": "user", "content": "tell me a joke"}]
)
print(response.choices[0].message.content)
```

---

*Source code: [ovos-stt-http-server](https://github.com/OpenVoiceOS/ovos-stt-http-server), [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server), [ovos-translate-server](https://github.com/OpenVoiceOS/ovos-translate-server), [ovos-persona-server](https://github.com/OpenVoiceOS/ovos-persona-server).*

---
**Read next:** [HiveMind](hivemind-agents.md)
**Related:** [STT Server](stt-server.md) · [TTS Server](tts-server.md) · [Translate Server](translate-server.md) · [Persona Server](persona-server.md) · [Public Server Stack](public-server-stack.md)
