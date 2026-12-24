# Persona Memory Plugins
<!-- agent-hint
covers: The persona memory interface and the ovos-memory-plugins backends, with their config keys and limits.
source: OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/base.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/longterm.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/local_rag.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/lexical.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/recency.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/entity.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/composite.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/common.py, OpenVoiceOS/ovos-memory-plugins:pyproject.toml, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-persona:ovos_persona/memory.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/agents.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/chat.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/persona.py, OpenVoiceOS/ovos-chromadb-embeddings-plugin:ovos_chromadb_embeddings/__init__.py, OpenVoiceOS/ovos-qdrant-embeddings-plugin:ovos_qdrant_embeddings/__init__.py, OpenVoiceOS/ovos-gguf-plugin:ovos_gguf_plugin/embeddings.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: personas-and-memory.md
-->

--8<-- "snippets/alpha-only.md"

!!! abstract "In a nutshell"
    This controls what your assistant's persona *remembers* from earlier in a conversation. Rather than always carrying the whole chat along, a memory plugin decides which past messages, or short summaries of them, to bring back into the next reply, like a notepad that keeps the bits worth keeping. It also decides whether those notes survive between separate conversations. See [AI Agents & Personas](personas.md) for the bigger picture and the [Glossary](glossary.md) for unfamiliar terms.

**What this is:** a pluggable way to control what an OVOS persona "remembers". Instead of a fixed conversation buffer, a memory plugin decides which past messages (and any summaries or retrieved snippets) get prepended to the LLM call on each turn. It also decides how that history is persisted across turns and sessions.

Persona memory is managed through the `AgentContextManager` interface (entry-point group `opm.agents.memory` of the [OVOS Plugin Manager](https://github.com/OpenVoiceOS/ovos-plugin-manager), OPM). [`ovos-persona`](https://github.com/OpenVoiceOS/ovos-persona) loads it for each persona. The persona owns the chat engine and tools. The memory plugin owns **conversation state and context assembly**, composing with any chat backend instead of generating answers itself.

[`ovos-memory-plugins`](https://github.com/OpenVoiceOS/ovos-memory-plugins) is **local-first**: most backends need no external service at all. Only `longterm` and `entity` call an OpenAI-compatible chat endpoint. They send no API key and have no key setting. The endpoint must therefore accept requests without authentication, for example your own local LLM server.

```bash
pip install -U --pre ovos-memory-plugins
```

---

## Interface

```python
from typing import List

from ovos_plugin_manager.templates.agents import AgentContextManager, AgentMessage

class MyMemory(AgentContextManager):  # all three methods are abstract
    def get_history(self, session_id: str) -> List[AgentMessage]:
        """Return the stored history for a session (plugins may trim/summarize here)."""
        ...

    def update_history(self, new_messages: List[AgentMessage], session_id: str) -> None:
        """Append new turns after each interaction. Takes a list of messages,
        not a single exchange tuple."""
        ...

    def build_conversation_context(self, utterance: str, session_id: str) -> List[AgentMessage]:
        """Messages to prepend before the current utterance (system prompt,
        summaries, retrieved history, tool definitions)."""
        ...
```

`AgentMessage` (`role`, `content`, optional `tool_calls` / `tool_call_id` / `name`) is the canonical message type, from `ovos_plugin_manager.templates.agents`. The persona calls `build_conversation_context` before each turn and `update_history` after each exchange.

```mermaid
flowchart TD
    U["Utterance"] --> BCC["build_conversation_<br/>context"]
    H["get_history:<br/>stored session history"] --> BCC
    M["Memory plugin:<br/>summaries / snippets"] --> BCC
    BCC --> ML["Message list<br/>(system? + history +<br/>USER utterance)"]
    ML --> CE["Chat engine:<br/>continue_chat"]
    CE --> UH["update_history:<br/>append new turns"]
```

*Diagram:* The flow starts at the utterance plus stored history and memory, builds a message list via build_conversation_context, and ends at update_history appending the new turns after the chat engine replies.

Two rules hold for every backend in this package:

- The **first** message MAY be a `system` message. It carries the `system_prompt` of the memory config block, the recalled text (a summary, facts or retrieved context), or both. A `system_prompt` at the top level of the persona file does not reach the memory backend.
- The **last** message is ALWAYS the current user utterance.

Short-term memory is a plugin under this interface like any other strategy, so all of them are composable.

The `longterm` backend normalizes what `update_history` gives it: it drops a previous user message that has no reply, and merges consecutive assistant messages. The `recency` backend stores the messages as given. `local-rag` and `lexical` also keep them as given, and index each answer with its question as one document. They keep the recent messages in RAM, so a restart clears them. `entity` stores no message, only the facts that it extracts.

---

## Per-Session Persona Tracking

The persona choice belongs to the session:

- Each `Session` can activate a different persona, for example one persona for each [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellite. See [Use a persona per device](persona-per-device.md).
- Each backend keys its data by session id. The `local-rag` and `lexical` backends recall from all sessions by default. Set `scope` to `session` when several people or devices share the persona. See [Recall scope](#recall-scope).

The active persona travels in the session field `persona_id` (OVOS-PERSONA-1 §3, see [Persona Pipeline](persona-pipeline.md)).
The `persona:summon` and `persona:release` matches of the pipeline set and clear it.
A client can also set it in the session that it sends.
There is no `ovos.persona.set` message.

Independently, `ovos.persona.query` lets any caller ask a **named** persona a one-off question.
The query does not change `session.persona_id`.
The persona answers with the memory of the caller's session, and it does not record the exchange.

---

## Plugin Wiring

In a persona JSON file, set `memory_module` to the plugin entry point, and give that entry point its own config block:

```json
{
  "name": "MyAssistant",
  "handlers": ["ovos-chat-openai-plugin"],
  "ovos-chat-openai-plugin": {
    "api_url": "http://localhost:8000/v1",
    "model": "qwen2.5:7b",
    "allow_system_prompts": true,
    "system_prompt": "You are a helpful assistant."
  },
  "memory_module": "ovos-memory-plugin-longterm",
  "ovos-memory-plugin-longterm": {
    "api_url": "http://localhost:8000/v1",
    "summarize_every": 8,
    "recent_window": 4
  }
}
```

Set `api_url` and `model` to your own server. The chat engine needs `allow_system_prompts: true`, or it removes the summary (see [Inject modes](#inject-modes)). Install the persona service and the chat engine too:

```bash
pip install -U --pre ovos-persona ovos-openai-plugin
```

The default storage paths and the default collection are the same for each persona. `ovos-persona` keys the memory by session id only. Give each persona its own `db_path` (`longterm`, `entity`, `lexical`) or `collection` (`local-rag`). Without this, the personas share facts, summaries and recalled exchanges.

[Persona Server](persona-server.md) applies `memory_module` only when the environment variable `CHAT_MEMORY` is `transparent`. The default is `off`. The OpenAI `user` field then selects the session.

A persona selects exactly **one** backend, but that one may be `ovos-memory-plugin-composite`, which loads and consolidates several of the others.

If a persona sets no `memory_module` at all, `ovos-persona` falls back to its own bundled backend, `ovos-agents-short-term-memory-plugin` (class `BasicShortTermMemory`). It keeps a plain verbatim window, defaulting to `max_history: 5` and `system_prompt: ""`.

---

## Choosing a backend

| | longterm | local-rag | lexical | recency | entity | composite |
|---|---|---|---|---|---|---|
| Recall style | rolling **summary** | **semantic** top-k | **keyword** (BM25) | recent window | durable **facts** | **ensemble** of members |
| Best for | gist of long chats | exact semantic recall | exact-term recall | plain short-term | user preferences | hybrid / combine all |

Full details for each (external service, extra dependencies, offline behavior, persistence, config
keys) are in the [per-backend sections](#backends) below.

Rules of thumb:

- Private/offline assistant needing specifics → **local-rag** (semantic) and/or **lexical** (keywords). Combine them with **composite** for hybrid recall.
- Remember *who the user is* after a restart → **entity**.
- Just the last few turns → **recency**.
- A running gist of very long chats and you have an LLM endpoint → **longterm**.

---

## Shared retrieval mechanics

The retrieval backends (`local-rag`, `lexical`) and the `composite` share a `BaseRetrievalMemory` that folds recalled context into the conversation via a configurable `inject_mode`.

### Inject modes

| `inject_mode` | What it does | When to use |
|---|---|---|
| `system` (default) | Retrieved context goes in a **separate** `system` message; the `system_prompt` of the memory block stays its own message | Keeps the base prompt stable and cacheable, but see the warning below before relying on it |
| `developer` | Same, but a `developer`-role message | Providers that distinguish developer from system instructions |
| `system_prompt` | Context folded into the `system_prompt` of the memory block (one combined `system` message) | Backends that only honour a single system message |
| `user` | Context prepended to the final user message | Backends that ignore system/developer roles |
| `tool` | A synthetic assistant `tool_calls` turn + its `tool` result carry the context, just before the user turn | Tool-calling brains; presents recall as a search-tool result. Needs the `ovos-plugin-manager` TOOL contract |

!!! warning "The default mode loses the context on an OpenAI chat engine"

    [`ovos-openai-plugin`](https://github.com/OpenVoiceOS/ovos-openai-plugin) removes every `system` message from a request unless
    `allow_system_prompts` is set, and that setting is off by default. The
    `entity` and `longterm` backends always hand their recalled text over as a
    `system` message. The retrieval backends `local-rag`, `lexical` and
    `composite` do the same in their default `inject_mode`. The engine discards
    the message before the request is sent. The modes `system` and
    `system_prompt` both lose the text this way.

    The engine logs one warning for each engine instance, the first time it
    drops a `system` message:

    ```text
    dropped 1 system message(s) before the request: 'allow_system_prompts' is off. Context a memory plugin injects as a system message is discarded with it; set 'allow_system_prompts', or, for a retrieval memory (lexical, local-rag, the passages of a composite, or ovos-openai-rag-memory-plugin), set its 'inject_mode' to 'user' and move its 'system_prompt' to this engine's 'system_prompt'.
    ```

    The reply still comes back fluent, and the persona answers as though it
    recalled nothing. Read the log to tell this case from a memory plugin that
    found nothing.

    Set `allow_system_prompts` to `true`. This works for every backend. The
    `entity` and `longterm` backends do not read `inject_mode`, so this is the
    only fix for them. For `local-rag`, `lexical` and `composite`, you can
    instead set `inject_mode` to `user`. Then move the `system_prompt` of the
    memory block to the `system_prompt` of the chat engine.
    In a `composite`, this moves only the retrieved passages. The blocks of
    `entity` and `longterm` members stay `system` messages and still need
    `allow_system_prompts`. The `user` mode needs no change to the
    system-message policy: it adds the text to the user message, and the engine
    keeps that message. The `allow_system_prompts` setting also keeps a system
    message that the caller sends to the engine. The default blocks such
    messages.

    The engine keeps `developer` and `tool` messages, so no warning appears for
    them. A model can still ignore them. On the public demo server with the
    `qwen2.5:7b` model, the `developer` mode delivered no context, and the
    model answered as if the documents did not exist. Test these modes with
    your own model before you rely on them.

### Retrieval knobs

Set under the backend's `retrieval` block:

- `max_num_results` (default `5`): top-k documents per query.
- `min_score` (default `null`): drop hits below this score. `null` keeps all. Scale is backend specific: `local-rag` is `1 - cosine_distance` (~0..1), `lexical` is `-bm25`.
- `query_mode` (default `utterance`): `utterance` searches on the current turn. `history` folds the last `query_history_turns` (default `3`) user turns into the search query for follow-up questions.

In a `composite`, set `min_score` in the `config` of each member. The composite ignores its own `min_score`. A `max_num_results` at the top level of its block sets the size of the final list.

The `context` block sets how recalled chunks look:

| `context` key | Default |
|---|---|
| `header` | a sentence that tells the model to use the recalled context |
| `chunk_prefix` | `- ` |
| `chunk_separator` | a blank line |
| `include_sources` | `false`; `true` adds the document id to each chunk |
| `tool_name` | `search_memory`, the tool name of the `tool` mode |

`system_prompt_template` sets the text of the `system_prompt` mode, with `{system}`, `{header}` and `{context}`. `user_template` sets the text of the `user` mode, with `{header}`, `{context}` and `{utterance}`.

### Recall scope

The `local-rag` and `lexical` backends store the exchanges of all sessions in one index. The `scope` key decides what a search returns.

| `scope` | A search returns | Use it when |
|---|---|---|
| `global` (default) | documents from every session | one user, or documents that all users share |
| `session` | only the documents of the caller's session | several users or satellites share the memory |

With `global`, one user can receive the past exchanges of another user. With `session`, the backend searches all sessions for four times the number of results that it needs. It then keeps the results of the caller's session. It can therefore return fewer results than `max_num_results`. A `composite` passes its `scope` to each member that sets none.

---

## Backends

### ovos-memory-plugin-longterm

Class `LongTermMemory`. Keeps a compact **rolling summary** of a long conversation with a verbatim recent window. Every `summarize_every` exchanges it sends the oldest turns to an OpenAI-compatible chat endpoint, replaces them with the returned summary, and keeps only `recent_window` exchanges verbatim. The summary plus the recent window are persisted per session (JSON or SQLite).

**Use it when** a *gist* of the conversation is enough and you already have an LLM endpoint. It trades exact recall for a bounded, cheap-to-carry context.

| Key | Default | Description |
|-----|---------|-------------|
| `api_url` | `http://localhost:8000/v1` | OpenAI-compatible chat endpoint for summarization |
| `model` | auto-detected (`""`) | Model name; resolved from the server when empty |
| `summarize_every` | `6` | Exchanges before triggering summarization |
| `max_summary_tokens` | `256` | `max_tokens` for the summarization request |
| `recent_window` | `4` | Verbatim exchanges kept after summarization |
| `backend` | `"json"` | `"json"` or `"sqlite"` |
| `db_path` | `$XDG_DATA_HOME/ovos/longterm_memory.{json,db}` (`~/.local/share` when unset) | Persistence path |
| `system_prompt` | `""` | Persona system prompt prepended to every context |
| `request_timeout` | `30` | HTTP timeout in seconds |

### ovos-memory-plugin-local-rag

Class `LocalRAGMemory`. Runs Retrieval-Augmented Generation **entirely in-process**. It loads an OVOS text-embeddings plugin (`opm.embeddings.text`) and an `EmbeddingsDB` plugin directly, with no embeddings server and no cloud key. It embeds every exchange and retrieves the top-k **semantically** similar past turns at query time. This is the local-first replacement for any server- or OpenAI-coupled RAG. Server-coupled RAG lives in [`ovos-openai-plugin`](openai-plugin.md) instead.

**Use it when** a private/offline assistant needs exact semantic recall of past detail.

Install the known-good local stack with the extra:

```bash
pip install -U --pre 'ovos-memory-plugins[local-rag]'
```

which pulls `ovos-gguf-plugin` (whose `ovos-gguf-embeddings-plugin` entry point provides labse
gguf embeddings) + `ovos-chromadb-embeddings-plugin` (persistent local vector store). Any
embeddings + `EmbeddingsDB` pair works (e.g. point `embeddings_db_plugin` at
`ovos-qdrant-embeddings-plugin`).

| Key | Default | Notes |
|---|---|---|
| `embeddings_plugin` | `ovos-gguf-embeddings-plugin` | any `opm.embeddings.text` entry point |
| `embeddings_config` | `{}` | forwarded to the embeddings plugin constructor |
| `embeddings_db_plugin` | `ovos-chromadb-embeddings-plugin` | any `opm.embeddings` (`EmbeddingsDB`) entry point |
| `embeddings_db_config` | `{}` | forwarded to the DB constructor. chromadb takes `path`, default `./chromadb_storage` in the working directory |
| `collection` | `ovos_local_rag` | collection name (chromadb: 3-512 chars from `[a-zA-Z0-9._-]`) |
| `retrieval.max_num_results` | `5` | top-k |
| `retrieval.min_score` | `null` | similarity threshold in `[0, 1]` (`score = 1 - distance`); `null` keeps all |
| `retrieval.query_mode` / `query_history_turns` | `utterance` / `3` | fold recent user turns into the query |
| `scope` | `global` | `global` or `session`, see [Recall scope](#recall-scope) |
| `context.*` | — | rendering of the retrieved chunk block |
| `inject_mode` | `system` | see the inject-modes table above |
| `system_prompt` | `""` | persona base prompt |
| `max_history` | `10` | recent verbatim messages retained per session |

For chromadb, set `path` to an absolute directory, for example `"embeddings_db_config": {"path": "/home/me/.local/share/ovos/local_rag_db"}`. The chromadb plugin does not expand `~` in this path. The default embeddings plugin downloads the `labse` model from Hugging Face on first use. It also asks Hugging Face for the file list each time it loads the model, so it needs a network connection at each start. To run with no network, set a model file on disk: `"embeddings_config": {"model": "/path/to/model.gguf"}`.

The Qdrant plugin also needs `vector_size` in `embeddings_db_config`, the length of the embedding vectors. The `score = 1 - distance` formula assumes that the store returns a distance, as chromadb does. Check what your store returns before you set `min_score`.

Document ids are stable and deterministic (`"<session_id>_<n>"`), so storage and tests are reproducible.

!!! warning "A restart overwrites stored exchanges"
    `local-rag` numbers the documents of a session from 0 after each restart.
    The vector store replaces the entry that has the same id. Later exchanges
    therefore overwrite stored exchanges of that session, from id 0 upward. A
    `local-rag` member of a `composite` does the same. `lexical` adds a row for
    each exchange and keeps the old rows.

### ovos-memory-plugin-lexical

Class `LexicalMemory`. Recalls prior exchanges by **keyword** match using SQLite's built-in FTS5 full-text index and its `bm25()` ranking. It needs **no extra dependencies** (`sqlite3` is stdlib, FTS5 ships with CPython's bundled SQLite), runs fully offline, and persists to a single `.db` file. It is a retriever (exposes `search()`), so it works standalone *and* as a composite member.

**Use it when** you need exact-term recall (names, codes, IDs, rare words) that dense embeddings blur. Pair it with `local-rag` through the composite for hybrid recall.

| Key | Default | Description |
|---|---|---|
| `db_path` | `$XDG_DATA_HOME/ovos/lexical_memory.db` | SQLite file. Use `":memory:"` for an ephemeral store |
| `table` | `lexical_memory` | FTS5 virtual-table name |
| `retrieval.max_num_results` | `5` | Max documents per query |
| `retrieval.min_score` | `null` | Drop hits below this BM25-derived score (`score = -bm25`) |
| `retrieval.query_mode` / `query_history_turns` | `utterance` / `3` | Fold recent user turns into the query |
| `scope` | `global` | `global` or `session`, see [Recall scope](#recall-scope) |
| `context.*` | — | Chunk rendering (shared with the other retrievers) |
| `inject_mode` | `system` | `system` \| `developer` \| `system_prompt` \| `user` \| `tool` |
| `system_prompt` | `""` | Persona system prompt |
| `max_history` | `10` | Recent verbatim messages kept per session |

!!! note "Score scale"
    Lexical `score = -bm25` is **not** on the 0..1 cosine scale of `local-rag`. Set `min_score` accordingly, and when combining retrievers prefer the composite's rank-based `rrf` fusion rather than comparing raw scores.

### ovos-memory-plugin-recency

Class `RecencyMemory`. Keeps a sliding window of the most **recent** turns, bounded by a message count and optionally by age (time decay). It is the lightest possible memory: no LLM, no embeddings, **no extra dependencies**, fully local.

**Use it when** plain short-term context is all you need, or as the `primary` (history-providing) member inside a composite alongside heavier recall backends.

| Key | Default | Description |
|---|---|---|
| `max_history` | `10` | Messages kept verbatim. `0` = unbounded |
| `max_age` | `null` | If set, drop messages older than this many seconds (decay) |
| `system_prompt` | `""` | Persona system prompt |
| `db_path` | `null` | Optional JSON file; when set, the window persists across restarts |

`build_conversation_context` returns `[system?] + recent window + [USER utterance]`. JSON persistence stores message role and content; tool-call structure (`tool_calls`, `tool_call_id`) is not persisted across restarts.

### ovos-memory-plugin-entity

Class `EntityMemory`. Distills **durable facts** about the user (name, preferences, relationships, constraints, goals) and re-injects them into every turn. After each exchange it asks an OpenAI-compatible endpoint for the facts as a JSON array of short strings. It then merges them (deduplicated) into a per-session fact store. Local-first, same kind of endpoint `longterm` uses. If the endpoint is unreachable, extraction simply no-ops and the turn proceeds.

`entity` keeps facts only, not conversation turns. A persona that uses it alone does not see the previous question or answer. To keep both, use a [composite](#ovos-memory-plugin-composite) with `recency` as `primary` and `entity` as a member.

**Use it when** you want the assistant to remember *who the user is* after a restart, no matter how long ago a fact was said, without embeddings or a vector store. The facts belong to one session id. Another session id does not see them.

| Key | Default | Description |
|---|---|---|
| `api_url` | `http://localhost:8000/v1` | OpenAI-compatible endpoint |
| `model` | auto-detected (`""`) | Model name; pulled from the server when empty |
| `max_facts` | `50` | Cap per session (oldest dropped past the cap) |
| `max_extract_tokens` | `128` | `max_tokens` for the extraction call |
| `request_timeout` | `10` | HTTP timeout in seconds |
| `backend` | `"json"` | `"json"` (persisted) or `"memory"` (ephemeral) |
| `db_path` | `$XDG_DATA_HOME/ovos/entity_memory.json` | JSON store path |
| `extraction_prompt` | built-in | Override the extraction template. It must contain `{exchange}` and must ask for a JSON array of strings. A reply with no JSON array stores nothing |
| `facts_header` | `Known facts about the user:` | Heading for the injected block |
| `system_prompt` | `""` | Persona system prompt |

### ovos-memory-plugin-composite

Class `CompositeMemory`. A **pure ensemble orchestrator**: it loads several member memory plugins by name (via `ovos-plugin-manager`) and consolidates them, so a persona's single `memory_module` slot can combine many memories. It stores and retrieves nothing itself. Every contribution comes from a member.

How it consolidates:

- **Retriever members** (anything exposing `search() -> List[MemoryHit]`, e.g. `local-rag`, `lexical`) have their hits **fused** into one ranked, deduplicated list (RRF by default), rendered once and injected per the composite's own `inject_mode`.
- **Plain members** (`longterm`, `entity`, `recency`, …) contribute their leading `system`/`developer` block(s), such as a rolling summary or known facts. Their own history and user turn are ignored.
- **History** comes from the designated `primary` member (default: the first).
- **`update_history` is written through to every member**, so each advances its own state.
- **Fault tolerance:** members that fail to load, or raise at runtime, are skipped. The composite keeps working with whatever remains. With zero members it is a harmless passthrough.

**Use it when** you want hybrid recall (e.g. semantic + lexical) or to layer durable facts on top of recall, combining several backends behind one slot.

| Key | Default | Description |
|---|---|---|
| `members` | `[]` | Ordered list of `{module, config, weight}`. Each member gets its own `config` block. A `scope` set on the composite also reaches each member that sets none |
| `primary` | first member | Member whose `get_history` provides the verbatim history |
| `fusion` | `rrf` | `rrf` \| `weighted` \| `merge` \| `priority` \| `interleave` |
| `rrf_k` | `60` | RRF constant |
| `max_num_results` | `5` | Size of the final fused list |
| `member_fetch_k` | `2×max_num_results` | Candidates pulled from each member before fusing |
| `dedup` | `true` | Deduplicate by content (for `merge` / `interleave`) |
| `scope` | unset | `global` or `session`, passed to the members, see [Recall scope](#recall-scope) |
| `inject_mode` | `system` | How the fused context is injected (same modes as the retrievers) |
| `system_prompt` | `""` | Persona system prompt |

```jsonc
{
  "memory_module": "ovos-memory-plugin-composite",
  "ovos-memory-plugin-composite": {
    "members": [
      {"module": "ovos-memory-plugin-local-rag", "weight": 1.0, "config": { /* its block */ }},
      {"module": "ovos-memory-plugin-lexical",   "weight": 1.0, "config": { /* its block */ }},
      {"module": "ovos-memory-plugin-entity",    "config": { /* its block */ }}
    ],
    "primary": "ovos-memory-plugin-local-rag",
    "fusion": "rrf",
    "max_num_results": 5,
    "inject_mode": "system"
  }
}
```

**Why RRF is the default.** Different retrievers score on incompatible scales: semantic cosine similarity is ~0..1, lexical BM25 is unbounded. Summing raw scores would let the larger-magnitude scale dominate. RRF (`score(d) = Σ weight · 1/(k + rank)`) throws magnitudes away and fuses on **rank position** only, so a semantic top-1 and a lexical top-1 count equally. This is the standard hybrid-search fusion. Give each retriever member a **distinct** storage path/collection so they don't collide, and leave `system_prompt` to the composite.

---

## Plugin Entry Points

All six backends are registered under the `opm.agents.memory` group.

| Entry point | Class |
|---|---|
| `ovos-memory-plugin-longterm` | `LongTermMemory` |
| `ovos-memory-plugin-local-rag` | `LocalRAGMemory` |
| `ovos-memory-plugin-lexical` | `LexicalMemory` |
| `ovos-memory-plugin-recency` | `RecencyMemory` |
| `ovos-memory-plugin-entity` | `EntityMemory` |
| `ovos-memory-plugin-composite` | `CompositeMemory` |

---

## Writing your own backend

A memory backend is an `AgentContextManager`. There are two starting points:

- **A retrieval backend** (stores items, recalls them by search): subclass `BaseRetrievalMemory` and implement `_store_document` and `_query_backend` (returning ranked `MemoryHit`s). You inherit history handling, the five inject modes, the context renderer, and a `search()` that lets the composite fuse you with other retrievers.
- **Anything else** (a summary, a fact store, a custom rule): subclass `AgentContextManager` and implement the three contract methods directly. Add a `search(query, session_id=None, top_k=None)` method that returns `MemoryHit`s to also be fusable as a composite retriever.

Import `BaseRetrievalMemory` from `ovos_memory_plugins.base` and `MemoryHit` from `ovos_memory_plugins.common`. The two hooks of a retrieval backend are:

- `_store_document(self, doc_id, text, session_id, metadata)`
- `_query_backend(self, query, top_k)`, which returns a list of `MemoryHit`

See [Writing a backend](https://github.com/OpenVoiceOS/ovos-memory-plugins/blob/dev/docs/writing-a-backend.md) for a full example.

Register the class under the `opm.agents.memory` entry-point group in your package's `pyproject.toml`, then select it from a persona with `memory_module`.

---

*Source code: [OpenVoiceOS/ovos-memory-plugins](https://github.com/OpenVoiceOS/ovos-memory-plugins).*

---
**Read next:** [Persona Server](persona-server.md)
**Related:** [Personas & PersonaService](personas.md) · [Agent Engine Types](agent-plugins.md) · [Agent Tool Plugins](tool-plugins.md) · [AI Agents](ai-agents.md) · [Personas and Memory](personas-and-memory.md) · [Make a persona remember](persona-remember.md) · [Give each person their own memory](persona-family-memory.md) · [Answer from your own documents](persona-local-documents.md)
