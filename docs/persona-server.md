# OVOS Persona Server

<!-- agent-hint
covers: the HTTP API of ovos-persona-server, its flags, persona file, routes, memory, embeddings, streaming and tools
source: OpenVoiceOS/ovos-persona-server:ovos_persona_server/__init__.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/__main__.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/persona.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/chat.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/server_tools.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/tools.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/config.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/embeddings.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/vector_stores.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/system_prompt.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/deprecated_routers.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/anthropic.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/gemini.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/cohere.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/aws_bedrock.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/ollama.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/huggingface_tgi.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/utcp.py, OpenVoiceOS/ovos-persona-server:pyproject.toml, OpenVoiceOS/ovos-persona:ovos_persona/solvers.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/chat.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: persona-several-on-one-server.md
-->

!!! abstract "In a nutshell"
    A "persona" is an OVOS chat character, a configured AI personality that answers questions. This server puts a persona online and makes it *look and behave like* the well-known AI chat services (such as OpenAI, Ollama, or Anthropic Claude). The practical upshot: any app or tool that already knows how to talk to one of those services can be pointed at your persona instead, with no changes. This is handy for plugging an OVOS persona into other software (like Home Assistant). Note it has no built-in password protection, so keep it on a trusted network. See [OVOS Personas](personas.md) and the [Glossary](glossary.md).

!!! warning "Alpha channel only"
    The stable release serves one persona, given with `--persona`. It has only the OpenAI `/v1`
    chat and completions routes, and the Ollama `/api` chat, generate and tags routes. The other
    features on this page are in the prerelease channel.

The OVOS Persona Server exposes any OVOS [persona](personas.md) over HTTP using the APIs of
major LLM vendors, so an OVOS persona becomes a drop-in replacement for an LLM backend in
third-party tools. The running server mounts **OpenAI-** and **Ollama-compatible** chat
endpoints, a UTCP tool surface, and vendor-compatible routers for **Anthropic**, **Gemini**,
**Cohere**, **AWS Bedrock**, and **HuggingFace TGI**. An MCP endpoint (`--mcp`) and an A2A
endpoint (`--a2a-base-url`) are opt-in.

It is a FastAPI app served by `uvicorn`. The server loads a persona from a JSON file at startup. The persona's `handlers` do the actual work (anything from a local rule-based bot to a remote LLM).

---

## Install

```bash
pip install -U --pre ovos-persona-server
```

Install the agent-engine plugin(s) your persona references, e.g.
[ovos-openai-plugin](https://github.com/OpenVoiceOS/ovos-openai-plugin) (see [OpenAI plugin](openai-plugin.md)):

```bash
pip install -U --pre ovos-openai-plugin
```

Optional extras: `rag` (a reranker plugin and the `httpx<1` pin that the vector store needs), `mcp`
(pulls in `fastmcp>=4.1.1` to serve the `/mcp` endpoint below), and `a2a` (Agent-to-Agent endpoint).

!!! warning "Alpha channel only"
    The extras are in the prerelease channel only. Install an extra from that channel:

    ```bash
    pip install -U --pre 'ovos-persona-server[a2a]'
    ```

To create or delete a vector store, to change its files or to search it, the server needs an
embeddings plugin and a vector-store plugin. The `rag`, `mcp` and `a2a` extras do not install them.
For the default plugins, run:

```bash
pip install -U --pre 'ovos-persona-server[rag]' ovos-gguf-plugin ovos-chromadb-embeddings-plugin
```

The Files endpoints need no extra.

!!! note "The `mcp` extra installs `fastmcp`, not the `mcp` SDK"
    The extra is called `mcp`. It resolves the third-party `fastmcp` package (`fastmcp>=4.1.1`),
    not the official `mcp` SDK. The split is deliberate: this server *serves* MCP with `fastmcp`,
    while a client consuming another MCP server (like [`ovos-mcp-toolbox`](tool-plugins.md)) uses
    the official `mcp` SDK instead. MCP SDK 2.0 has no `mcp.server.fastmcp.FastMCP`, so a server
    that imports that symbol fails to start on the 2.x SDK. `fastmcp` is the maintained standalone project.

---

## Run

```bash
ovos-persona-server --persona my_persona.json --host 0.0.0.0 --port 8337
```

| Argument | Default | Description |
|----------|---------|-------------|
| `--persona` | `None` | Path to a persona `.json` file to load. Repeat the flag to load several |
| `--personas-dir` | `None` | Directory whose `*.json` files are all loaded as personas, one process serving all of them |
| `--default-persona` | `None` | Name of the persona that answers requests which do not select one; the first persona loaded when not set |
| `--host` | `0.0.0.0` | Host to bind |
| `--port` | `8337` | TCP port |
| `--mcp` | off | Mount the MCP endpoint at `/mcp` (requires the `mcp` extra; the extra alone does not expose it). See [Use persona tools over MCP and UTCP](ai-agent-persona-tools.md) |
| `--a2a-base-url` | `None` | Mounts an [A2A](https://a2aproject.github.io/A2A/)-compatible endpoint at `/a2a`, using this URL as the public base URL in the Agent Card (e.g. `http://myhost:8337/a2a`). Requires the `a2a` extra (`pip install -U --pre 'ovos-persona-server[a2a]'`). See [Talk to a persona over A2A](ai-agent-a2a-server.md) |

Give at least one persona, with `--persona`, `--personas-dir` or the `PERSONA_PATH` environment
variable (used when no flag is given). Without one, the server builds a persona from environment
variables with the handler `ovos-solver-openai-plugin`, which `ovos-openai-plugin` does not register.
Startup then stops with an `ImportError`, unless `SOLVER_PLUGIN` names an installed handler.

The console script is `ovos-persona-server` (module `ovos_persona_server.__main__:main`).

### Serving multiple personas from one process

```bash
ovos-persona-server --personas-dir /etc/ovos/personas --default-persona assistant --host 0.0.0.0 --port 8337
```

Every `*.json` file in the directory loads as its own persona, keyed by its `name`. A client
selects which one to talk to with the `model` field. An OpenAI or Cohere request that omits it
falls back to `--default-persona` (or the first persona loaded, if that flag is unset). The Ollama
chat and generate routes and the Anthropic route require the field. Serving more than one
persona is what makes `model` authoritative. A name that matches none of them is rejected with a
404, not silently redirected. AWS Bedrock and HuggingFace TGI are exceptions (see
[HTTP API Endpoints](#http-api-endpoints)). For a worked example, see
[Run several personas on one server](persona-several-on-one-server.md).

Both `/openai/v1/models` (OpenAI-compatible) and `/ollama/api/tags`
(Ollama-compatible) enumerate the loaded personas, so a client can discover the available names
before picking one.

The directory must yield at least one persona. Startup fails fast with a `ValueError` rather
than serving nothing: `--personas-dir is not a directory` when the path is missing, `no *.json
persona files found` when it exists but is empty. Worth knowing before mounting a
not-yet-populated volume into a container.

Startup also stops with a `ValueError` when two personas have the same `name`, or when
`--default-persona` names a persona that is not loaded.

---

## The Persona File

A persona is a JSON object whose `handlers` list names the plugins that answer queries. Per-plugin config is keyed by the plugin name. Example pointing at an OpenAI-compatible LLM:

```json
{
  "name": "kb-assistant",
  "handlers": ["ovos-chat-openai-plugin"],
  "ovos-chat-openai-plugin": {
    "api_url": "https://llama.smartgic.io/v1",
    "model": "llama3.1:8b",
    "key": "sk-xxx"
  }
}
```

Solvers are tried in order. The first that returns an answer wins. Some solvers are **not** LLMs and keep no chat history. In that case only the last user message is processed.

One case is different. It applies to `/openai/v1/chat/completions` when the persona has a handler
that takes tools, and an installed toolbox has a tool or the request sends `tools`. The server then
calls only the first such handler. The other handlers do not run. A failure of that handler gives
HTTP 500, or 502 when the backend answered with an HTTP error.

---

## HTTP API Endpoints

[Server compatibility layers](server-compat-layers.md) lists the APIs that each OVOS server imitates.

| Endpoint | Method | Compatible with |
|----------|--------|-----------------|
| `/openai/v1/chat/completions` | POST | OpenAI chat (streaming + tool calls) |
| `/openai/v1/completions` | POST | OpenAI legacy completions |
| `/openai/v1/models` | GET | OpenAI model listing |
| `/openai/v1/embeddings` | POST | OpenAI embeddings |
| `/ollama/api/chat` | POST | Ollama chat |
| `/ollama/api/generate` | POST | Ollama generate |
| `/ollama/api/tags` | GET | Ollama model listing |
| `/ollama/api/show` | GET | Ollama model details (real Ollama uses POST here; this server only accepts GET) |
| `/ollama/api/ps` | GET | Ollama running-model listing (stub) |
| `/ollama/api/pull`, `/ollama/api/push` | POST | Ollama pull/push (stubs; there is nothing to pull or push) |
| `/ollama/api/embed`, `/ollama/api/embeddings` | POST | Ollama embeddings |
| `/anthropic/v1/...` | POST | Anthropic-compatible messages API |
| `/gemini/v1beta/models/...`, `/gemini/v1/models/...` | POST | Gemini-compatible API |
| `/cohere/v1/...` | POST | Cohere-compatible API |
| `/bedrock/model/...` | POST | AWS Bedrock-compatible API |
| `/tgi/...` | POST/GET | HuggingFace TGI-compatible API |
| `/tools/manual` | GET | UTCP tool-discovery manual |
| `/tools/{name}` | POST | UTCP tool invocation |
| `/utcp` | GET | UTCP manual (the same document as `/tools/manual`) |
| `/tgi/info`, `/tgi/health` | GET | TGI model info and health check |
| `/mcp` | * | MCP streamable-HTTP transport (opt-in: start with `--mcp`, requires the `mcp` extra) |
| `/a2a` | * | A2A agent endpoint (mounted when `--a2a-base-url` is set and the `a2a` extra is installed) |
| `/a2a/<persona name>` | * | A2A endpoint of one persona (mounted with `/a2a`) |
| `/openai/v1/files` | POST/GET/DELETE | OpenAI **Files** API (`{id}`, `{id}/content`) |
| `/openai/v1/vector_stores` | POST/GET/DELETE | OpenAI **Vector Stores** API (`{id}`, `{id}/files`, `{id}/search`). Store creation and deletion, file changes and search need the plugins in [Install](#install) |

The legacy unprefixed paths stay mounted as deprecated aliases: `/v1/...` for the OpenAI chat,
completions, models and embeddings routes, and `/api/...` for all Ollama routes. The Files and Vector
Stores routes have no `/v1` alias, so use `/openai/v1` for them. Responses on the legacy paths carry
`Deprecation` and `Link` headers that point at the canonical path.

There is no authentication. Put the server behind a reverse proxy if it is exposed.

Every vendor router accepts the usual auth header for that vendor, but silently ignores it. The server does not reject an invalid or missing key with a 401. It simply does not check it.

With a **single** loaded persona, a router that takes a `model` value does not use it to choose the persona. The OpenAI chat route and the Ollama chat and generate routes report the persona's `name` in the response. The Anthropic route, `/openai/v1/completions` and the Bedrock `anthropic.claude` response return the value that the client sent.

With **several** personas loaded (`--personas-dir` or repeated `--persona` flags), `model` is authoritative instead. It selects the persona. On each router except AWS Bedrock and HuggingFace TGI, a chat or completion request with an unknown name is rejected with a 404 (see [Serving multiple personas](#serving-multiple-personas-from-one-process)). The embeddings endpoints do not use `model` to select a persona, so an unknown name is not an error there. HuggingFace TGI has no model field, so it always uses the default persona.

Bedrock is the exception even in multi-persona mode. A real vendor `model_id` (like `anthropic.claude...`) must not be an error there, so an unknown name silently falls back to the default persona instead of a 404.

| Vendor | Auth header accepted (and ignored) | `model` field quirk | What to do |
|---|---|---|---|
| OpenAI, Ollama, Anthropic, Gemini, Cohere | `Authorization`, `x-api-key`, or `?key=` query param | Single persona: ignored. Multiple personas: on a chat or completion request, selects the persona, unknown name → 404 | Single persona: send any non-empty value. The OpenAI and Cohere routes also accept a request with no `model`. Multiple personas: send a loaded persona's `name` |
| HuggingFace TGI | `Authorization`, `x-api-key`, or `?key=` query param | No model field: the default persona always answers | Use another router to reach the other personas |
| AWS Bedrock | `Authorization`, `x-api-key`, or `?key=` query param | On `/invoke`, the `model_id` (`anthropic.claude`, `meta.llama`, `amazon.titan`, `cohere.command`) selects the response shape. The body keys (`messages`, `prompt`, `inputText`, `message`) select how the server reads the request. `/converse` and the stream route each use one fixed response shape. Multiple personas: a `model_id` matching a persona name selects it, but an unknown name falls back to the default persona, never a 404 | Set `model_id` to match the response format your client expects; name a loaded persona in it only if you want a non-default persona to answer |

### Memory, RAG & embeddings

By default the server is a **stateless passthrough**. The client owns conversation
state. Two modes are selected by the `CHAT_MEMORY` environment variable:

- `off` (default): *backend* mode, stateless. The client drives the Files /
  Vector-Stores endpoints itself. Use this for drop-in-OpenAI
  deployments and untrusted clients (a shared server memory would leak across callers).
- `transparent`: *hosted agent* mode for one user or several trusted users. The server keys history by
  session (the OpenAI `user` field, else a default session) and folds the persona's
  `memory_module` into every turn. The server trusts the `user` field and does not
  check it, so keep this mode off for untrusted clients.

Only the OpenAI `/chat/completions` and `/completions` routes (the `user` field) and A2A
(`contextId`) identify the caller. Requests on all other routes use the one default session, so they
share one history for each persona. The caller identity also selects the conversation of a stateful solver when
`CHAT_MEMORY` is `off`.

The embeddings endpoints and vector-store search share one embeddings backend,
configured via environment variables:

| Env var | Default | Purpose |
|---|---|---|
| `TEXT_EMBEDDINGS_PLUGIN` | `ovos-gguf-embeddings-plugin` | Text-embeddings plugin |
| `EMBEDDINGS_DB_PLUGIN` | `ovos-chromadb-embeddings-plugin` | Vector store backend |
| `EMBEDDINGS_MODEL` | `all-MiniLM-L6-v2` with the gguf plugin, else `OPENAI_MODEL` (`llama3.1:8b`) | Embeddings model |
| `EMBEDDINGS_URL` / `EMBEDDINGS_KEY` | `OPENAI_URL` / `OPENAI_KEY` (`https://llama.smartgic.io/v1` / `sk-xxx`) | Endpoint and key for a plugin other than gguf. Set `EMBEDDINGS_URL` or `OPENAI_URL`, or the text goes to that public host |
| `FILE_STORAGE_PATH` | `~/.cache/ovos-persona-server/files` | Where uploaded files are stored |
| `FILE_STORAGE_STRATEGY` | `disk` | `disk`, `database`, or `both` |

| Endpoint | Vendor | Detection | If no handler supports it |
|---|---|---|---|
| `/openai/v1/embeddings` | OpenAI | The configured text-embeddings plugin (`TEXT_EMBEDDINGS_PLUGIN`) is tried first; a persona solver exposing `get_embeddings()` is only the fallback when the plugin is absent or fails to load | Returns `501` with a detail starting "No embeddings backend available: configure TEXT_EMBEDDINGS_PLUGIN..." |
| `/ollama/api/embed`, `/ollama/api/embeddings` | Ollama | Same detection mechanism | Same `501` response |
| `/cohere/v1/embed` | Cohere | Same detection mechanism | Same `501` response |
| `/gemini/v1beta/models/{model}:embedContent`, `:batchEmbedContents` (also under `/gemini/v1/models`) | Gemini | Same detection mechanism | Same `501` response |
| `/tgi/embed` | HuggingFace Text Embeddings Inference | Same detection mechanism | Same `501` response |
| `/bedrock/model/{model_id}/invoke` with `embed` in the model id | AWS Bedrock | Same detection mechanism | Same `501` response |

---

## Streaming

Set `stream=true` (where the vendor API supports it) to get incremental output. Each router speaks the wire format its vendor expects:

| Vendor | Format |
|---|---|
| OpenAI | SSE, terminated by `data: [DONE]` |
| Ollama | newline-delimited JSON (NDJSON) |
| Anthropic | SSE with named events (`message_start`, `content_block_delta`, ...) |
| Gemini | SSE of full-response objects |
| Cohere | NDJSON; `/chat` lines have an `event_type` field, `/generate` lines have `text` and `is_finished` |
| HuggingFace TGI | SSE token events |
| AWS Bedrock | AWS binary event stream (`application/vnd.amazon.eventstream`), chunks with `outputText` |

Tool calling is an OpenAI-route feature (`/openai/v1/chat/completions`) and works there with
streaming too, though not natively: the server resolves the tool round through its
non-streaming loop first (the streaming seam itself cannot report `tool_calls`), then emits
the result as SSE deltas: the final answer one delta for each line (the newline characters are
not sent), or a single `tool_calls` delta for a client-side call. The other vendor routers never forward `tools` from the
request at all, streaming or not; Ollama accepts the field but never uses it.

---

## Function Calling: Who Executes What

A chat request can carry two independent kinds of tools, and they are executed by different
sides of the connection:

- **Client-side tools** arrive in the request's OpenAI-shaped `tools` field. The server never
  runs these. It relays the model's `tool_calls` back with `finish_reason: "tool_calls"`. The
  caller is expected to execute the call itself and reply with a `role: "tool"` message on the
  next turn. This is the normal OpenAI function-calling contract.
- **Server-side tools** come from every installed [`ToolBox` plugin](tool-plugins.md), not only
  from plugins that the persona file names. The server gives each toolbox the section with its plugin
  name, from the top level of the default persona. The server executes these tools itself, in a
  bounded agentic loop. When the model calls one, the server runs it,
  appends the result as a `role: "tool"` message, and re-invokes the engine, up to
  `MAX_TOOL_ITERS` (5) rounds before it gives up and returns whatever the last response was.
  `tool_calls` for a server-side tool do not reach the client, with two exceptions: the model returns
  server and client calls in one response, or the fifth response still calls a server tool. In both
  cases the whole assistant message goes to the client.

Both kinds can appear in the same request. The server merges client-supplied specs with the
specs of the installed toolboxes before offering them to the model.

!!! danger "Each client can use each installed toolbox"
    A client that can reach the port can run the tools of every installed toolbox. It can use
    `POST /tools/{name}`, and `/mcp` when that is on. It can also use the chat route, when the persona
    has a handler that takes tools. Install only the toolboxes that you want to expose. See
    [Use persona tools over MCP and UTCP](ai-agent-persona-tools.md).

!!! warning "A name collision is decided in favor of the server tool"
    The server drops a client tool whose name matches a server tool, and logs a warning. Take a client that sends a tool whose name
    matches one of the installed `ToolBox` tools. A generic name like `search` is enough. The
    server tool wins. Only one copy of that name is offered to the model, and a call to it
    is a call to the server tool, even though the client believes it owns that tool. The model
    never sees a duplicate name, and the client does not get the call, except in the two cases
    above. Give tools specific names to avoid this.

---

## OpenAI-Compatible Example

Point the `openai` SDK at the `/openai/v1` path:

```python
from openai import OpenAI

client = OpenAI(
    api_key="not-needed",                       # no key required for local use
    base_url="http://localhost:8337/openai/v1",
)

resp = client.chat.completions.create(
    model="",                                    # empty selects the default persona
    messages=[{"role": "user", "content": "tell me a joke"}],
)
print(resp.choices[0].message.content)
```

An empty (or any) `model` maps to the default persona on a single-persona server. On a
**multi-persona** server a non-empty `model` must name a loaded persona — a guessed name
like `"default"` gets an OpenAI-shaped "model does not exist" error. List the real names
first with `GET /openai/v1/models`, exactly as you would discover models on any
OpenAI-compatible endpoint.

!!! tip "Verify it worked"
    A working call prints the answer of the persona as one string.

    If instead you get a connection error, double-check the server is actually running on that
    host/port (`ovos-persona-server --persona ... --port 8337`) and that the URL includes the
    `/openai/v1` prefix. If the persona's `handlers` fail to answer, the call raises an HTTP error
    (see [Error responses](#error-responses)). Check the server logs and the handler's own config
    (API key, model name).

---

## Ollama-Compatible Use

The Ollama surface (`/ollama/api/chat`, `/ollama/api/generate`, `/ollama/api/tags`) lets Ollama
clients treat the persona as a local model. For example, the
[Home Assistant Ollama integration](https://www.home-assistant.io/integrations/ollama/) can
connect directly and use the persona as its LLM backend. `/ollama/api/tags` lists one model for
each loaded persona, and its name is the persona's `name`. The models in the handler config show only
in `details.parent_model`.

---

## Client system messages

Only `/openai/v1/chat/completions` (and its `/v1` alias) applies `system_prompt_strategy`. On this
route the default `ignore` drops each `system` message that the client sends. The
`system_prompt_strategy` persona-config key, or the `PERSONA_SYSTEM_PROMPT_STRATEGY` env var,
selects one of these values:

- `ignore` (default): the persona prompt only.
- `replace`: the client's system message takes the place of the persona prompt.
- `append`: the persona prompt first, the client instructions after it.

The other routes that accept a system message pass it to the handlers. With `CHAT_MEMORY=transparent`
and a memory module, the server builds each new user turn from the memory and the last user message.
A client `system` message then does not reach the handlers.

The handler applies its own rules after the server. `ovos-chat-openai-plugin` removes each system
message unless its section sets `"allow_system_prompts": true`. With the default, `replace` and
`append` thus have no effect. With `true` and a `system_prompt` in the plugin section, the plugin
puts that prompt before the message that the server sends, so `replace` does not remove it. See
[OpenAI plugin](openai-plugin.md).

## Choosing tools with `tool_choice`

The OpenAI route honors `tool_choice` by shaping which tools it offers the engine:

| Value | Effect |
|---|---|
| absent or `"auto"` | every available tool is offered, the engine decides |
| `"none"` | no tools are offered, so no tool call can come back |
| `{"type": "function", "function": {"name": "..."}}` | only that one tool is offered |
| `"tool"` / `"required"` (force *some* tool) | rejected with HTTP **422** when the persona's engine takes tools and a tool is offered; otherwise ignored. A named function that is not offered also gives 422 |

A request that sends `tools` to a persona with no handler that takes tools gets HTTP **501**, for
each `tool_choice` value.

## Error responses

When every handler in the persona's chain declines to answer, the server returns
HTTP **422** rather than a 500 or an empty 200. Each vendor router gives this status on a request
without streaming.

On a streaming request the status is already 200, so the error arrives in the stream, in the format
of the vendor:

- OpenAI, Gemini and HuggingFace TGI: an SSE data line with an `error` field.
- Anthropic: an SSE `error` event.
- Ollama and Cohere: an NDJSON line.
- AWS Bedrock: an error chunk.

The tool path of the OpenAI chat route (see [The Persona File](#the-persona-file)) is different. It
gets the whole answer before the stream starts, so an error keeps its HTTP status. An empty answer
from the handler does not give 422 on this path: the server returns HTTP 200 with an empty `content`.

## Tips

- **Mind the prefix.** OpenAI clients must use `/openai/v1`: an OpenAI client that points at
  `http://localhost:8337` alone gets 404. Ollama clients add `/api/...` themselves, so the bare host
  root works for them through the deprecated `/api` alias. The `/v1` alias also works but is
  deprecated.

- Make sure your persona file's `handlers` and their config are complete. A handler plugin that is not installed stops the server at startup with an `ImportError`. A handler cannot answer when its backend rejects the model.

- Capabilities (chat history, tool use, embeddings) depend entirely on the chosen solver plugins, so behavior varies by persona.

- For production, secure the endpoint (reverse proxy, rate limits). The server itself is unauthenticated.

!!! tip "Why remote MCP works here but not under the official SDK"
    The official `mcp` SDK's `FastMCP` (1.x) enforces DNS-rebinding protection by default. It
    only accepts a `Host` header of `127.0.0.1` or `localhost`, so a mounted MCP endpoint answers
    normally on the loopback address and returns **421 Misdirected Request** through any other domain
    name. A reverse proxy that forwards the public host name gets the same error, because the
    check reads the `Host` header of each request. `fastmcp`, the package this server actually
    serves MCP with, does not impose that restriction, which is why proxying `/mcp` to a real
    hostname works here.

---

*Source code: [OpenVoiceOS/ovos-persona-server](https://github.com/OpenVoiceOS/ovos-persona-server).*

---
**Read next:** [Agent Engine Types](agent-plugins.md)
**Related:** [Personas & PersonaService](personas.md) · [Persona Memory](persona-memory.md) · [Run several personas on one server](persona-several-on-one-server.md) · [Use persona tools over MCP and UTCP](ai-agent-persona-tools.md) (also the stdio server `ovos-persona-tools-mcp`) · [Talk to a persona over A2A](ai-agent-a2a-server.md) · [OpenAI plugin](openai-plugin.md) · [Remote Agents with HiveMind](hivemind-agents.md) · [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/)
