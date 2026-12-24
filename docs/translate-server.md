
# `ovos-translate-server` — HTTP Translation Server
<!-- agent-hint
covers: The ovos-translate-server command line, Python API, HTTP routes, vendor routers, UTCP, MCP, plugin loading and Docker image.
source: OpenVoiceOS/ovos-translate-server:ovos_translate_server/__init__.py, OpenVoiceOS/ovos-translate-server:ovos_translate_server/__main__.py, OpenVoiceOS/ovos-translate-server:ovos_translate_server/mcp_server.py, OpenVoiceOS/ovos-translate-server:ovos_translate_server/utcp.py, OpenVoiceOS/ovos-translate-server:ovos_translate_server/routers/libretranslate.py, OpenVoiceOS/ovos-translate-server:pyproject.toml, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/language.py, OpenVoiceOS/ovos-translate-plugin-nllb:ovos_translate_plugin_nllb/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: server-compat-layers.md
-->

!!! abstract "In a nutshell"
    This is a small standalone program. It puts OVOS's language tools online as a web service:
    translating text between languages, and guessing what language a piece of text is in. Other
    devices send it text over a simple web request and get back the translation (or the detected
    language), so one machine can do this work for many. It can also imitate popular translation
    services (like DeepL, Google Translate, or LibreTranslate), so software written for those
    can use your own server instead. See [Translation Plugins](translation-plugins.md)
    and the [Glossary](glossary.md).

## What it Does

`ovos-translate-server` wraps any OVOS translation plugin and language-detection plugin. It exposes them as a FastAPI HTTP service (served by `uvicorn`). It is the standard way to make OVOS language plugins available to remote clients, or to use them as a microservice in a Docker-based deployment.

The companion client plugin [`ovos-translate-server-plugin`](https://github.com/OpenVoiceOS/ovos-translate-server-plugin) can point an OVOS device at this server so that translation and language detection are offloaded from the device. Left unconfigured, that client plugin falls back to a built-in list of public community-run servers rather than failing (see [Translation Plugins](translation-plugins.md)). Set it to your own server, deployed as taught below, for anything beyond a quick test.

--8<-- "snippets/community-servers.md"

---

## Installation

!!! warning "Alpha channel only"
    Install the server from the prerelease channel:

    ```bash
    pip install -U --pre "ovos-translate-server>=0.11.4a1"
    ```

Install the translation plugin(s) you intend to serve:

```bash
pip install -U --pre ovos-translate-plugin-nllb
pip install -U --pre ovos-lang-detector-classics-plugin pycld2 langdetect fastlang
```

Source: [ovos-translate-plugin-nllb](https://github.com/OpenVoiceOS/ovos-translate-plugin-nllb), [ovos-lang-detector-classics-plugin](https://github.com/OpenVoiceOS/ovos-lang-detector-classics-plugin).

---

## Running the Server

### Command Line

```bash
ovos-translate-server \
  --tx-engine ovos-translate-plugin-nllb \
  --detect-engine ovos-lang-detector-plugin-voter \
  --host 0.0.0.0 \
  --port 9686
```

CLI arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `--tx-engine` | required | OPM translation plugin (`opm.lang.translate`) entry-point name |
| `--detect-engine` | `None` | OPM language detection plugin (`opm.lang.detect`) entry-point name (optional) |
| `--host` | `0.0.0.0` | Host to bind |
| `--port` | `9686` | TCP port |
| `--mcp` | off | Mount the MCP server at `/mcp`. It needs the `mcp` extra (see [MCP Server](#mcp-server)) |

If `--detect-engine` is omitted, no detection plugin is loaded. `/detect` and `/classify` then call `detect()` / `detect_probs()` on the translation plugin. The `LanguageTranslator` base class does not define these methods, and `ovos-translate-plugin-nllb` does not have them. With NLLB, both routes return HTTP 500, and `/translate/{tgt_lang}/{utterance}` returns HTTP 400. Pass `--detect-engine` unless your translation plugin detects languages itself.

### Python API

```python
import uvicorn
from ovos_translate_server import start_translate_server

app, engine = start_translate_server(
    tx_engine="ovos-translate-plugin-nllb",
    detect_engine="ovos-lang-detector-plugin-voter",
)
uvicorn.run(app, host="0.0.0.0", port=9686)
```

`start_translate_server()` loads the plugins and returns `(app, engine)` where `app` is a FastAPI application. You run it with `uvicorn` (the `ovos-translate-server` CLI does exactly this). The translate and detect plugins receive their own section from `mycroft.conf` — `translation.<plugin>` and `language_detection.<plugin>` respectively. Without that section, the server reads a top-level `<plugin>` section. It passes `{}` when neither exists. Model paths and other plugin settings in `mycroft.conf` are therefore honored. Pass `enable_mcp=True` to mount the MCP server at `/mcp`.

---

## HTTP API Endpoints

The native endpoints and `/utcp` accept `GET` requests. The vendor-compatible routers use `POST` for translation and detection, except Lingva, which uses `GET`. Their language-list routes use `GET`. The Amazon router also answers the `ListLanguages` action on `POST /amazon`. `/mcp` uses the MCP streamable-HTTP transport. There is no authentication.

### `GET /status`

Health check. Returns the translation plugin name and its supported languages.

Response (JSON):
```json
{
  "plugin": "ovos-translate-plugin-nllb",
  "langs": ["en", "pt", "fr"]
}
```

---

### `GET /detect/{utterance}`

Detect the language of the given text.

| Path parameter | Description |
|----------------|-------------|
| `utterance` | The text string to classify |

Response: plain text (`text/plain`), not JSON. The body is the language code from `LanguageDetector.detect()`, for example `pt`.

Example:
```text
GET /detect/o meu nome é Casimiro
→ pt
```

---

### `GET /classify/{utterance}`

Return per-language confidence scores for the given text.

| Path parameter | Description |
|----------------|-------------|
| `utterance` | The text string to classify |

Response: a JSON object mapping language codes to confidence floats, returned from `LanguageDetector.detect_probs()`.

Example:
```text
GET /classify/hello world
→ {"en": 0.95, "de": 0.03, ...}
```

---

### `GET /translate/{tgt_lang}/{utterance}`

Translate text to the target language, auto-detecting the source language.

| Path parameter | Description |
|----------------|-------------|
| `tgt_lang` | Target language code (e.g. `"en"`, `"pt"`) |
| `utterance` | Text to translate |

Response: the translated string as plain text (`text/plain`), not JSON, from `LanguageTranslator.translate(utterance, target=lang)`. When a detector is set, the server first detects the source language and passes it as `source`. Without a detector, or when detection fails, the translator gets no source language.

Example:
```text
GET /translate/en/o meu nome é Casimiro
→ my name is Casimiro
```

---

### `GET /translate/{src_lang}/{tgt_lang}/{utterance}`

Translate text with an explicit source language.

The source language `auto` makes the server detect the source: `GET /translate/auto/{tgt_lang}/{utterance}`. Use this route for text that contains `/`. On `/translate/{tgt_lang}/{utterance}`, a `/` in the text changes the route, also when it is written `%2F`. The server reads `/translate/en/km/h` as source `en`, target `km`, text `h`.

| Path parameter | Description |
|----------------|-------------|
| `src_lang` | Source language code (e.g. `"pt"`) |
| `tgt_lang` | Target language code (e.g. `"en"`) |
| `utterance` | Text to translate |

Response: the translated string as plain text (`text/plain`), not JSON, from `LanguageTranslator.translate(utterance, target=lang, source=src)`.

Example:
```text
GET /translate/pt/en/o meu nome é Casimiro
→ my name is Casimiro
```

---

### `GET /utcp`

Returns the UTCP (Universal Tool Calling Protocol) manual describing the native HTTP endpoints. UTCP-compatible agents can use it to discover and invoke the translation tools. No extra dependency is required.

### Error responses

A `ValueError` or `RuntimeError` gives a JSON reply `{"error": "<ExceptionType>", "detail": "<message>"}`:

| Status | Meaning |
|---|---|
| **400** | The request itself is wrong: an unsupported or unknown language pair (`ValueError`). Fix the request. |
| **503** | The translation engine or model is unavailable (`RuntimeError`). Transient, but retrying the same request immediately will not help. |
| **500** | Any other unexpected failure. The reply is plain text `Internal Server Error`, not JSON. |

---

## Vendor-Compatible Routers

The server has compatible routers for DeepL (`/deepl`), DeepLX (`/deeplx`), LibreTranslate (`/libretranslate`), Lingva (`/lingva`), Amazon Translate (`/amazon`), Google Translate (`/google`) and Azure Translator (`/azure`). Set the base URL of the client to the server address plus the prefix. See [Server Compatibility Layers](server-compat-layers.md) and the server's `/docs` (OpenAPI) for the paths.

!!! warning "Name the source language"
    When a vendor request omits the source language, the router gives the translation plugin no
    source. The DeepLX, LibreTranslate, Lingva and Amazon routers do the same for the value
    `auto`. A detection plugin does not change this. `ovos-translate-plugin-nllb` needs a source
    language, so the request fails with HTTP 500. With NLLB, set the source language in the client.

---

## MCP Server

A Model Context Protocol endpoint exposes the translate/detect tools to MCP clients, served with
the third-party `fastmcp` package (`fastmcp>=4.1.1`). It requires the `mcp` extra:

```bash
pip install -U --pre 'ovos-translate-server[mcp]>=0.11.4a1'
```

!!! note "The server uses `fastmcp`"
    The extra is called `mcp`. It installs `fastmcp`, and `fastmcp` installs the official `mcp`
    SDK 2.x as a dependency. The server imports `fastmcp`, not the SDK's
    `mcp.server.fastmcp.FastMCP`, which MCP SDK 2.0 does not have. The client plugin
    `ovos-mcp-toolbox` (see [Agent Tool Plugins](tool-plugins.md)) uses the official `mcp` SDK.
    It can connect to this server or to another MCP server.

With the extra installed **and** the `--mcp` flag passed at startup, the HTTP server mounts
MCP at `/mcp` on its own port (`0.0.0.0:9686` by default). The flag is required — installing
the extra alone does not mount the endpoint; `--mcp` without the extra logs a warning
and runs without it. A standalone MCP-only process is also available, useful for running
MCP on its own host/port without exposing the HTTP API:

```bash
python -m ovos_translate_server.mcp_server \
  --tx-engine ovos-translate-plugin-nllb \
  --detect-engine ovos-lang-detector-plugin-voter \
  --host 127.0.0.1 \
  --port 9687
```

The standalone process defaults to host `127.0.0.1` and port `9687`, distinct from the HTTP
server's `0.0.0.0:9686`. It serves MCP at the root path, so the client URL is
`http://127.0.0.1:9687/`, not `/mcp`. The `FastMCP` instance can also be embedded into an existing FastAPI app.

Either way it exposes two tools: `translate(text, target_lang, source_lang=None)` returns the
translated string (omit `source_lang` and the server detects the source language with the detection plugin), and `detect_language(text)` returns a
BCP-47 tag. With NLLB and no detection plugin, a call without `source_lang` fails, and so does `detect_language`. A minimal MCP client call to `translate` looks like:

```json
{
  "name": "translate",
  "arguments": {
    "text": "Hello, how are you?",
    "target_lang": "pt"
  }
}
```

which returns a plain-string result such as `"Olá, como você está?"`.

---

## How It Wraps OVOS Translation Plugins

`start_translate_server()` uses two `ovos-plugin-manager` loader functions:

```python
from ovos_plugin_manager.language import load_lang_detect_plugin, load_tx_plugin
```

- `load_tx_plugin(name)`: looks up the `opm.lang.translate` entry-point group for the named plugin
- `load_lang_detect_plugin(name)`: looks up the `opm.lang.detect` entry-point group

Both return the plugin class. Each class is instantiated with its own config section read
from `mycroft.conf` via `Configuration()`, empty when unset:

```python
self.tx = tx_cls(config=self._plugin_config("translation", tx_plugin))
self.detect = detect_cls(config=self._plugin_config("language_detection", detect_plugin))
```

The translator (`engine.tx`) and optional detector (`engine.detect`) are held on a `TranslateEngineWrapper`. All FastAPI route handlers use them. When no detection plugin is configured, `/detect` and `/classify` call `detect()` / `detect_probs()` on the translator. These routes work only if the translation plugin defines those methods.

---

## Plugin Interface

Translation plugins must implement `LanguageTranslator` from `ovos_plugin_manager.templates.language`:

```python
class LanguageTranslator:
    def translate(self, text, target=None, source=None) -> str: ...

    @classproperty
    def available_languages(cls) -> set: ...

    @classmethod
    def supported_translations(cls, source_lang) -> set: ...
```

`/status` and the vendor language-list routes read the translator's `available_languages`.

Detection plugins must implement `LanguageDetector`:

```python
class LanguageDetector:
    def detect(self, text) -> str: ...          # returns language code
    def detect_probs(self, text) -> dict: ...   # returns {lang: confidence}

    @classproperty
    def available_languages(cls) -> set: ...
```

`classproperty` comes from `ovos_utils`.

---

## Docker

A minimal Dockerfile for serving one translation plugin and one detection plugin:

```dockerfile
FROM python:3.11

RUN pip install -U --pre "ovos-translate-server>=0.11.4a1"
RUN pip install -U --pre <plugin-package>
RUN pip install -U --pre <detector-package>

ENTRYPOINT ovos-translate-server --tx-engine <plugin-name> --detect-engine <detector-name>
```

Build and run:

```bash
docker build . -t my-translate-server
docker run -p 9686:9686 my-translate-server
```

---

## Gotchas

- **The native endpoints are `GET` with the text in the URL path.** Long or special-character utterances must be URL-encoded by the client. Encoding does not protect a `/` on `/translate/{tgt_lang}/{utterance}`; use `/translate/auto/{tgt_lang}/{utterance}`. They take no request body, and no endpoint has authentication. Don't expose this server directly to untrusted networks. Front it with a reverse proxy.
- MCP mounts at `/mcp` on the same HTTP server and port (`9686`) only when the server starts
  with the `--mcp` flag and the `mcp` extra is installed. The extra alone does not
  auto-mount the endpoint. The standalone MCP-only process (`python -m
  ovos_translate_server.mcp_server`, default `127.0.0.1:9687`) is a separate, optional way to run
  MCP without the HTTP API; running one does not start the other.

---

*Source code: [OpenVoiceOS/ovos-translate-server](https://github.com/OpenVoiceOS/ovos-translate-server).*

---
**Read next:** [Server Compatibility Layers](server-compat-layers.md)
**Related:** [Translate Text From an AI Agent](ai-agent-translate.md) · [Public Server Stack](public-server-stack.md) · [STT Server](stt-server.md) · [TTS Server](tts-server.md) · [Translation Plugins](translation-plugins.md) · [Bidirectional Translation](bidirectional-translation.md)
