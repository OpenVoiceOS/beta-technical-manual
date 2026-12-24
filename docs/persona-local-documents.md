# Answer From Your Own Documents

<!-- agent-hint
covers: a persona that answers from local documents
source: OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/lexical.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/vector_stores.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/base.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/chat.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/local_rag.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/composite.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/rag_memory.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/persona-local-documents.md
see: persona-memory.md
-->

--8<-- "snippets/alpha-only.md"

This page makes a persona answer from your own notes or manuals. The index stays on your machine, and no vector database is necessary. You have documents, such as a household manual or opening hours, and you want the assistant to answer from them.

## What the setup includes

- The `lexical` memory indexes your documents in a local SQLite full-text index (BM25).
- For each question, the memory adds the matching entries to the prompt. One entry is the whole text of one `store()` call.

The chat model in this example is the public demo server `https://llama.smartgic.io/v1`. The text that matches a question goes to the chat server with the question. With the public demo server, your document text leaves your machine. Do not index private documents for this test. For a fully local setup, set `api_url` to an OpenAI-compatible chat server on your own machine.

--8<-- "snippets/community-servers.md"

## Steps

1. Install the packages:

    ```bash
    pip install -U --pre ovos-persona ovos-memory-plugins ovos-openai-plugin
    ```

2. Save a document as `bakery.md`:

    ```markdown
    # Pixel Bakery opening hours
    The Pixel Bakery on Rua Augusta opens at 07:15 and closes at 14:30 from Monday to Saturday.
    It is closed on Sundays. The house speciality is the cardamom bun.
    ```

3. Save this script as `index_docs.py`:

    ```python
    import sys
    from ovos_memory_plugins.lexical import LexicalMemory

    mem = LexicalMemory(config={"db_path": sys.argv[1]})
    for path in sys.argv[2:]:
        mem.store(open(path).read(), session_id="docs", metadata={"source": path})
    mem.close()
    print(f"indexed {len(sys.argv) - 2} document(s)")
    ```

4. Index the document:

    ```bash
    python index_docs.py ~/docs.db bakery.md
    ```

    The memory does not split a file. A match adds the whole entry to the prompt. For a long manual, store one entry for each paragraph. Replace the `for` loop in `index_docs.py` with this one:

    ```python
    for path in sys.argv[2:]:
        for part in open(path).read().split("\n\n"):
            mem.store(part, session_id="docs", metadata={"source": path})
    ```

    Each run adds entries. It does not replace old entries. After you change a document or the script, delete `~/docs.db` and index all your documents again. This also deletes the exchanges that the memory stored.

5. Save the persona as `~/personas/librarian.json`. Replace `/home/me` with your home directory:

    ```json
    {
      "name": "librarian",
      "handlers": ["ovos-chat-openai-plugin"],
      "ovos-chat-openai-plugin": {
        "api_url": "https://llama.smartgic.io/v1",
        "key": "sk-none",
        "model": "qwen2.5:7b",
        "allow_system_prompts": true,
        "system_prompt": "Answer in at most twenty words."
      },
      "memory_module": "ovos-memory-plugin-lexical",
      "ovos-memory-plugin-lexical": {
        "db_path": "/home/me/docs.db",
        "retrieval": {"max_num_results": 3}
      }
    }
    ```

6. Ask questions:

    ```python
    import os
    from ovos_bus_client.session import Session
    from ovos_persona import PersonaService
    from ovos_utils.fakebus import FakeBus

    svc = PersonaService(bus=FakeBus(), config={"personas_path": os.path.expanduser("~/personas")})
    for q in ("When does the Pixel Bakery close on Saturday?",
              "What is the house speciality at the Pixel Bakery?"):
        print("Q", q)
        print("A", " ".join(svc.query(q, "librarian", Session("kitchen"))))
    ```

Output of a run:

```text
Q When does the Pixel Bakery close on Saturday?
A The Pixel Bakery closes at 14:30 on Saturdays.
Q What is the house speciality at the Pixel Bakery?
A The house specialty at the Pixel Bakery is the cardamom bun.
```

## Use it in the assistant

The script in step 6 runs the persona outside the assistant. To use the persona by voice:

1. Install the packages of step 1 where `ovos-core` runs.
2. Copy `librarian.json` to `~/.config/ovos_persona/`. By default, the assistant reads persona files from this directory, not from `~/personas`.
3. Add this block to `mycroft.conf`:

    ```json
    {
      "intents": {
        "ovos-persona-pipeline-plugin": {
          "default_persona": "librarian",
          "handle_fallback": true
        }
      }
    }
    ```

4. Add the persona stages to `intents.pipeline`. The `ovos-persona-pipeline-plugin-low` stage sends an utterance that no earlier stage matched to `librarian`. [Persona Pipeline](persona-pipeline.md) shows a complete `mycroft.conf`.
5. Restart `ovos-core`.

## Search by meaning

`ovos-memory-plugin-local-rag` searches by meaning. It has its own vector index and does not read the SQLite file, so you must store the documents in it too.

1. Install the extra:

    ```bash
    pip install -U --pre 'ovos-memory-plugins[local-rag]'
    ```

2. Save this script as `index_vectors.py`:

    ```python
    import sys
    from ovos_memory_plugins.local_rag import LocalRAGMemory

    mem = LocalRAGMemory(config={"embeddings_db_config": {"path": sys.argv[1]}})
    for path in sys.argv[2:]:
        for part in open(path).read().split("\n\n"):
            mem.store(part, session_id="docs", metadata={"source": path})
    ```

3. Index all your documents in one run:

    ```bash
    python index_vectors.py /home/me/docs-vectors bakery.md
    ```

    The first run downloads the `labse` embeddings model. The script prints no result. When an entry fails, the log says `failed to store document`. Each run numbers the entries from zero, so a second run replaces the entries that have the same numbers. After you change a document, delete the directory and index all your documents again.

4. In the persona file, replace the `memory_module` key and the `ovos-memory-plugin-lexical` block with these keys. Use a full path, not `~`:

    ```json
    {
      "memory_module": "ovos-memory-plugin-composite",
      "ovos-memory-plugin-composite": {
        "members": [
          {"module": "ovos-memory-plugin-lexical", "config": {"db_path": "/home/me/docs.db"}},
          {"module": "ovos-memory-plugin-local-rag", "config": {"embeddings_db_config": {"path": "/home/me/docs-vectors"}}}
        ],
        "max_num_results": 3
      }
    }
    ```

The composite memory merges the results of the two members. See [local-rag](persona-memory.md#ovos-memory-plugin-local-rag).

## Documents shared by several users

In the assistant, the `lexical` memory also stores every exchange in the same index. Stored exchanges compete with your documents for the `max_num_results` places, and the memory can recall an old or wrong answer again. The `query()` call in step 6 stores nothing.

With several users, set `scope` to `session` for the conversation, and keep shared documents in a vector store on `ovos-persona-server`. The `ovos-openai-rag-memory-plugin` reads that store and writes nothing to it. See [Persona Server](persona-server.md).

A persona has one `memory_module`. To use the two memories together, load them through the composite memory:

```json
{
  "memory_module": "ovos-memory-plugin-composite",
  "ovos-memory-plugin-composite": {
    "scope": "session",
    "members": [
      {"module": "ovos-memory-plugin-lexical", "config": {"db_path": "/home/me/chat.db"}},
      {"module": "ovos-openai-rag-memory-plugin", "config": {"api_url": "http://localhost:8337/openai/v1", "vector_store_id": "vs_..."}}
    ]
  }
}
```

The RAG plugin requires `api_url` and `vector_store_id`. See [RAG Memory](openai-plugin.md#rag-memory-opmagentsmemory) for its main keys.

## Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| The answer ignores the document, and the log says `dropped 1 system message(s)` | `allow_system_prompts` is off | Set `"allow_system_prompts": true` |
| No passage is found | BM25 matches words, not meaning | Use the words of the document. For search by meaning, see [Search by meaning](#search-by-meaning) |
| One user sees another user's exchanges | `scope` is `global` | Set `"scope": "session"` in the `ovos-memory-plugin-lexical` block, not in `retrieval`. The search takes the best entries of all sessions, 4 x `max_num_results` of them. Then it keeps the entries of the caller's session id. A document stored under another id, such as `docs` in step 3, is hidden. A copy for each user is not reliable with many users. Use a shared vector store (see [Documents shared by several users](#documents-shared-by-several-users)) |

## Related pages

- [Personas and Memory](personas-and-memory.md)
- [Persona Memory](persona-memory.md)
- [Give each person their own memory](persona-family-memory.md)
- [Persona Pipeline](persona-pipeline.md)
- [RAG Memory](openai-plugin.md#rag-memory-opmagentsmemory)

Source code: [ovos-persona](https://github.com/OpenVoiceOS/ovos-persona), [ovos-memory-plugins](https://github.com/OpenVoiceOS/ovos-memory-plugins), [ovos-openai-plugin](https://github.com/OpenVoiceOS/ovos-openai-plugin), [ovos-persona-server](https://github.com/OpenVoiceOS/ovos-persona-server).
