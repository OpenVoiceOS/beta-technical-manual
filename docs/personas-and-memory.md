# Personas and Memory

<!-- agent-hint
covers: the index of the persona and memory task pages, the memory plugin table and the allow_system_prompts setting
source: OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-persona:ovos_persona/memory.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/base.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/entity.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/longterm.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/recency.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/local_rag.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/chat.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/rag_memory.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/persona.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/config.py, OpenVoiceOS/ovos-chromadb-embeddings-plugin:ovos_chromadb_embeddings/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: persona-memory.md
-->

--8<-- "snippets/alpha-only.md"

!!! abstract "In a nutshell"
    A persona is a named assistant with its own chat engine and its own memory. Each page in this section is one task that you can do with personas and memory, with the exact steps and the output of a real run.

## What you can do

| What you can do | Page | Component | Component docs |
|---|---|---|---|
| Make a persona remember what you said, also after a restart | [Make a persona remember](persona-remember.md) | `ovos-persona`, `ovos-memory-plugins` | [Memory](https://github.com/OpenVoiceOS/ovos-persona/blob/dev/docs/memory.md) |
| Give each person in a family their own memory | [Give each person their own memory](persona-family-memory.md) | `ovos-memory-plugins`, `ovos-persona-server` | [Recall scope](https://github.com/OpenVoiceOS/ovos-memory-plugins/blob/dev/docs/overview.md) |
| Answer from your own documents with a local index. For no cloud service, run your own chat server | [Answer from your own documents](persona-local-documents.md) | `ovos-memory-plugins` | [Lexical memory](https://github.com/OpenVoiceOS/ovos-memory-plugins/blob/dev/docs/lexical.md) |
| Use a different persona on each device | [Use a persona per device](persona-per-device.md) | `ovos-persona` | [Persona service](https://github.com/OpenVoiceOS/ovos-persona/blob/dev/docs/persona-service.md) |
| Serve several personas from one HTTP server | [Run several personas on one server](persona-several-on-one-server.md) | `ovos-persona-server` | [Several personas](https://github.com/OpenVoiceOS/ovos-persona-server/blob/dev/docs/multi-persona.md) |
| Port a solver plugin to the agent engine classes | [Move from solver plugins](persona-solver-migration.md) | `ovos-plugin-manager` | [Agents](https://github.com/OpenVoiceOS/ovos-plugin-manager/blob/dev/docs/api/agents.md) |

## How memory works

A persona sends a list of messages to its chat engine for each answer. The memory plugin builds that list. Most plugins add the history of the session. A plugin can also add recalled facts, a summary or passages from your documents. The `entity` memory adds facts and no history.

Each conversation has a session id. The memory plugin stores the history or the facts of each session under that id. A device has its own session.

The OpenAI routes of the persona server use the `user` field as the session. A request with no `user` field uses one shared session named `default`. The Anthropic, Ollama, Gemini, Cohere, Bedrock and Text Generation Inference routes always use that shared session. The A2A (Agent2Agent) endpoint uses the A2A context id. The persona server trusts the `user` value and does not check it, so it fits trusted clients only.

The persona server applies the memory plugin only when it starts with `CHAT_MEMORY=transparent`. The default is `off`: the client sends the full message list, and the server applies no memory plugin. See [Memory, RAG & embeddings](persona-server.md#memory-rag-embeddings).

Recall is not limited to one session. By default, the `lexical` and `local-rag` memories recall exchanges from every session, alone or in a composite. When several people share a persona, set `scope` to `session`. See [Give each person their own memory](persona-family-memory.md).

```mermaid
flowchart LR
    U[Utterance and session id] --> M[Memory plugin]
    M -->|history, facts, passages| C[Chat engine]
    C --> A[Answer]
    A -->|records the exchange| M
```

*Diagram:* the memory plugin builds the prompt from the utterance and the session history. The chat engine answers. The memory plugin records the exchange for the next turn.

## Memory plugins

| Plugin entry point | What it keeps | Survives a restart |
|---|---|---|
| `ovos-agents-short-term-memory-plugin` | The last messages of each session, in RAM. This is the default. | No |
| `ovos-memory-plugin-recency` | The last messages of each session | Only with `db_path` set |
| `ovos-memory-plugin-entity` | Facts about the user, which a model extracts. The plugin calls its own `api_url` | Yes |
| `ovos-memory-plugin-longterm` | A rolling summary of each session, which a model writes. The plugin calls its own `api_url` | Yes |
| `ovos-memory-plugin-lexical` | Exchanges and documents in a local SQLite full-text index | Yes |
| `ovos-memory-plugin-local-rag` | Exchanges and documents in a local vector index | Yes, with the limit below |
| `ovos-memory-plugin-composite` | Several of the above, merged | Depends on the members |
| `ovos-openai-rag-memory-plugin` | The last messages of each session, in RAM. It reads passages from a vector store on `ovos-persona-server` and writes nothing to that store | The documents on the server do. The history does not |

For `entity` and `longterm`, set `api_url` in the block of the memory plugin. The plugin does not read the `api_url` of the chat engine. The default is `http://localhost:8000/v1`.

!!! danger "`local-rag` overwrites stored text after a restart"
    After a restart, the memory numbers the entries of each session from 0 again. The default vector store, `ovos-chromadb-embeddings-plugin`, replaces an entry that has the same id. New text then overwrites older text of the same session.

    Also set `embeddings_db_config.path` to a full path. Without it, the default store is `./chromadb_storage` in the working directory.

To select a plugin, set `memory_module` in the persona file to its entry point. Put its settings in a block with the same name. The plugins come from these packages:

- [`ovos-persona`](https://github.com/OpenVoiceOS/ovos-persona) provides the short-term memory.
- [`ovos-openai-plugin`](https://github.com/OpenVoiceOS/ovos-openai-plugin) provides `ovos-openai-rag-memory-plugin`.
- [`ovos-memory-plugins`](https://github.com/OpenVoiceOS/ovos-memory-plugins) provides the others: `pip install -U --pre ovos-memory-plugins`. The `local-rag` memory needs `pip install -U --pre 'ovos-memory-plugins[local-rag]'`.

## A setting for facts, summaries and recalled passages

`ovos-chat-openai-plugin` removes system messages unless `allow_system_prompts` is `true`. By default, these memories add their facts, summary or passages as a system message: `entity`, `longterm`, `lexical`, `local-rag`, composite and RAG. Without the setting, the persona loses that context. The history of the session still arrives, except with `entity`, which sends no history.

The short-term and `recency` memories send their history as normal messages, so it arrives without the setting. A `system_prompt` in a memory block is a system message too. When the engine first drops a system message, the log says:

```text
dropped 1 system message(s) before the request: 'allow_system_prompts' is off.
```

Set `"allow_system_prompts": true` in the `ovos-chat-openai-plugin` block of the persona. A retrieval memory (`lexical`, `local-rag`, the passages of a composite, or RAG) has a second choice. Set its `inject_mode` to `"user"`, which adds the passages to the user message. Then move its `system_prompt` to the chat engine block.

## Related pages

- [Personas](personas.md): the persona file format and the persona service.
- [Persona Pipeline](persona-pipeline.md): how the assistant sends utterances to a persona.
- [Persona Memory](persona-memory.md): the memory plugin interface and the `ovos-memory-plugins` backends.
- [OpenAI Plugin](openai-plugin.md): the chat engine, `allow_system_prompts` and the RAG memory plugin.
- [Persona Server](persona-server.md): the HTTP server for personas.
