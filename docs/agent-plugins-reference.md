# Agent Plugins Reference

<!-- agent-hint
covers: Per-plugin reference of the agent plugins, with install commands, entry points and config keys.
source: OpenVoiceOS/ovos-qdrant-embeddings-plugin:ovos_qdrant_embeddings/__init__.py, OpenVoiceOS/ovos-chromadb-embeddings-plugin:ovos_chromadb_embeddings/__init__.py, OpenVoiceOS/ovos-solver-plugin-aiml:ovos_solver_aiml_plugin/__init__.py, OpenVoiceOS/ovos-solver-plugin-rivescript:ovos_solver_rivescript_plugin/__init__.py, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-persona:ovos_persona/solvers.py, OpenVoiceOS/ovos-openai-plugin:pyproject.toml, OpenVoiceOS/ovos-messagebus-chat-plugin:ovos_messagebus_chat_plugin/__init__.py, OpenVoiceOS/ovos-wikipedia-plugin:ovos_wikipedia/__init__.py, OpenVoiceOS/ovos-wolfram-alpha-plugin:ovos_wolfram_alpha_plugin/__init__.py, OpenVoiceOS/ovos-ddg-plugin:ovos_ddg_plugin/__init__.py, OpenVoiceOS/ovos-wordnet-plugin:ovos_wordnet_plugin/__init__.py, OpenVoiceOS/ovos-YesNo-plugin:pyproject.toml, OpenVoiceOS/ovos-solver-failure-plugin:pyproject.toml, OpenVoiceOS/ovos-persona-server:ovos_persona_server/__main__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: agent-plugins.md
-->

!!! abstract "In a nutshell"
    The full technical entry for each agent plugin in the catalog: repository
    link, description, entry-point group where it differs from the obvious one, and config keys.
    Start at [Agent Plugins](agent-plugins.md) to pick a plugin, come here for the exact settings.

!!! warning "Alpha channel only"
    The agent engines and toolboxes on this page need the prerelease of `ovos-plugin-manager`.
    A persona also needs the prerelease of `ovos-persona`:
    `pip install -U --pre ovos-plugin-manager ovos-persona`.
    The stable `ovos-persona` takes the engines of a persona only from the `solvers` key.
    It never calls an engine that a persona names in `handlers`. It raises `ImportError` for an
    engine in `solvers` that registers only under `opm.agents.*`. See [Agent Plugins](agent-plugins.md).

## ovos-qdrant-embeddings-plugin

- **GitHub**: [OpenVoiceOS/ovos-qdrant-embeddings-plugin](https://github.com/OpenVoiceOS/ovos-qdrant-embeddings-plugin)


- **Install**: `pip install -U --pre ovos-qdrant-embeddings-plugin`. The plugin has only
  prereleases.

- **Description**: The `QdrantEmbeddingsDB` plugin integrates with the [qdrant](https://qdrant.tech/) database to store, retrieve, and query embeddings. This plugin extends the abstract `EmbeddingsDB` class, using qdrant's capabilities.

- **Entry point group**: `opm.embeddings` (the `EmbeddingsDB` backends register here, not under `opm.agents.*`).

- **Config keys**:

| Key | Default | Notes |
|---|---|---|
| `vector_size` | none | **Required.** Dimension of the stored embedding vectors. |
| `distance_metric` | `cosine` | One of `cosine`, `euclidean`, `dot`. |
| `host` | none | When set, connects to a remote Qdrant server. Otherwise `path` gives a persistent local store, and with neither key the store is in memory and is lost on exit. |
| `port` | `6333` | HTTP port for the remote client. |
| `grpc_port` | `6334` | gRPC port for the remote client. |
| `api_key` | none | API key of the remote server. Used only when `host` is set. |
| `path` | none | Folder of the persistent local store. Not used when `host` is set. |
| `default_collection_name` | `embeddings` | Collection that the plugin creates at start and uses when a call names none. |

---

## ovos-solver-plugin-aiml

- **GitHub**: [OpenVoiceOS/ovos-solver-plugin-aiml](https://github.com/OpenVoiceOS/ovos-solver-plugin-aiml)

- **Install**: `pip install -U --pre ovos-solver-aiml-plugin`. The package and handler name put the words in a different order from the repo name. The stable release has no `opm.agents.chat` engine.


- **Entry point**: `ovos-solver-aiml-plugin` (group `opm.agents.chat`).

- **Description**: A rule-based chatbot answer engine for OVOS, using AIML pattern matching.

- **Config keys**:

| Key | Default | Notes |
|---|---|---|
| `enable_tx` | `false` | Translate a non-English question to English, and translate the answer back. |
| `translate_plugin` | `language.translation_module`, or `ovos-translate-plugin-server` | Translation plugin to use. |
| `save_loop_threshold` | `4` | Number of replies between two saves of the brain file. |
| `bot_name` | `A.L.I.C.E.` | Name of the bot. Other identity values use the same `bot_` prefix, for example `bot_master` and `bot_location`. |
| `bot_birth_year` | `1995` | Year from which the plugin calculates the age of the bot. |

The bundled brain is English. When `enable_tx` is `false`, the brain gets the original question
and answers in English. When a translation fails, the plugin keeps the untranslated text.

To use your own AIML files, put them in `~/.local/share/aiml/en-us/`. They replace the bundled
brain. The plugin loads the saved file `bot_brain.brn` from that folder when the file exists.
After you add or change AIML files, stop the program and delete `bot_brain.brn`.

---

## ovos-persona

- **GitHub**: [OpenVoiceOS/ovos-persona](https://github.com/OpenVoiceOS/ovos-persona)


- **Install**: `pip install -U --pre ovos-persona`.

- **Entry point**: `ovos-persona-pipeline-plugin` (group `opm.pipeline`).

- **Description**: The persona pipeline (the **`PersonaService`** class) brings multi-persona management to OpenVoiceOS (OVOS), enabling interactive conversations with virtual assistants. With personas, you can customize how queries are handled by assigning specific solvers to each persona.

- **Config**: a persona is a JSON file with a `name` and a `handlers` list. Without `name`, the
  persona takes the file name. See [Personas & PersonaService](personas.md) and
  [Persona pipeline](persona-pipeline.md).

---

## ovos-openai-plugin

- **GitHub**: [OpenVoiceOS/ovos-openai-plugin](https://github.com/OpenVoiceOS/ovos-openai-plugin)


- **Install**: `pip install -U --pre ovos-openai-plugin`. The chat engine, the translator, the
  language detector and the RAG memory are only in the prerelease.


- **Description**: A plugin family for any OpenAI-compatible endpoint: chat, dialog rewriting, summarization, translation and language detection. It also has a RAG memory that searches a vector store of [`ovos-persona-server`](persona-server.md). See [OpenAI Plugin](openai-plugin.md) for the full entry-point table, config keys, and examples.

---

## ovos-messagebus-chat-plugin

- **GitHub**: [OpenVoiceOS/ovos-messagebus-chat-plugin](https://github.com/OpenVoiceOS/ovos-messagebus-chat-plugin)

- **Install**: `pip install -U --pre ovos-messagebus-chat-plugin`.

- **Entry point**: `ovos-messagebus` → `OVOSMessagebusChatAgent` (group `opm.agents.chat`).

- **Description**: A `ChatEngine` that proxies each turn through a connected OVOS messagebus pipeline, letting a persona answer via the full skills/intent stack rather than an LLM.

- **Config keys**:

| Key | Default | Notes |
|---|---|---|
| `autoconnect` | `false` | Set it to `true` in a persona file. Without it, the engine has no messagebus connection and each turn raises `RuntimeError`. |
| `host` | `127.0.0.1` | Messagebus host. |
| `port` | `8181` | Messagebus port. |
| `timeout` | `30` | Seconds to wait for a reply. A `speak` message in that time adds another wait of the same length. |
| `source_name` | `messagebus_chat_agent` | Value of `context.source` on each utterance that the engine sends. |
| `max_sessions` | `256` | Number of chat sessions that the engine keeps. |

For a persona example, see [ovos-core as a Chat Engine](personas.md#ovos-core-as-a-chat-engine).

---

## ovos-wikipedia-plugin

- **GitHub**: [OpenVoiceOS/ovos-wikipedia-plugin](https://github.com/OpenVoiceOS/ovos-wikipedia-plugin)


- **Entry points**: `ovos-wikipedia-plugin` (group `opm.agents.retrieval`) and
  `ovos-wikipedia-tools` (group `opm.agents.toolbox`).

- **Description**: Answers factual questions by querying Wikipedia.

- **Config**: all keys are optional and have no default.
    - `"extractive_qa"`: module name of the `ExtractiveQAEngine` plugin used to pull the exact answering passage out of a Wikipedia summary.
    - `"reranker"`: module name of a reranker plugin that scores the pages again.
    - `"keyword_extractor"`: module name of a keyword extractor. When a search finds no page, the engine searches again with the longest keyword.

---

## ovos-chromadb-embeddings-plugin

- **GitHub**: [OpenVoiceOS/ovos-chromadb-embeddings-plugin](https://github.com/OpenVoiceOS/ovos-chromadb-embeddings-plugin)


- **Install**: `pip install -U --pre ovos-chromadb-embeddings-plugin`. The stable release does not
  read the config keys below.

- **Description**: The `ChromaEmbeddingsDB` plugin integrates with the [ChromaDB](https://www.trychroma.com/) database to store, retrieve, and query embeddings. This plugin extends the abstract `EmbeddingsDB` class, using ChromaDB's capabilities.

- **Entry point group**: `opm.embeddings` (the `EmbeddingsDB` backends register here, not under `opm.agents.*`).

- **Config keys**:

| Key | Default | Notes |
|---|---|---|
| `path` | `./chromadb_storage` | Storage path for the persistent local client. |
| `host` | none | When set, connects to a remote ChromaDB HTTP server instead of the local persistent client. |
| `port` | `8000` | Port for the remote HTTP client. |
| `default_collection_name` | `embeddings` | Collection that the plugin creates at start and uses when a call names none. |

Per-collection metadata defaults `hnsw:space` to `cosine` when not specified.

---

## ovos-wolfram-alpha-plugin

- **GitHub**: [OpenVoiceOS/ovos-wolfram-alpha-plugin](https://github.com/OpenVoiceOS/ovos-wolfram-alpha-plugin)


- **Entry points**: `ovos-wolfram-alpha-plugin` (group `opm.agents.retrieval`) and
  `ovos-wolfram-alpha-tools` (group `opm.agents.toolbox`).

- **Description**: Answers computational and factual questions via the Wolfram Alpha API.

- **Config**: `"appid"`: your own Wolfram Alpha AppID. It is required: the plugin has no
  built-in key, and without one it logs an error and returns no answer. This solver is a
  call to a third-party cloud service. It has no offline mode.

- **Other config keys** of the retrieval engine:

| Key | Default | Notes |
|---|---|---|
| `enable_tx` | `true` | Wolfram Alpha is English only. The engine translates a non-English question and its answer. |
| `translate_plugin` | `language.translation_module`, or `ovos-translate-plugin-server` | Translation plugin to use. |
| `units` | `system_unit` of `mycroft.conf`, or `metric` | Unit system of the answer. |

A non-English question gets no answer when translation is off or fails.

---

## ovos-ddg-plugin

- **GitHub**: [OpenVoiceOS/ovos-ddg-plugin](https://github.com/OpenVoiceOS/ovos-ddg-plugin)


- **Entry points**: `ovos-ddg-plugin` (group `opm.agents.retrieval`) and `ovos-ddg-tools`
  (group `opm.agents.toolbox`).

- **Description**: Answers questions using DuckDuckGo instant-answer results.

- **Config**: `"keyword_extractor"`: module name of the keyword-extraction plugin used to pull search terms out of the question (defaults to `ovos-rake-keyword-extractor`).

---

## ovos-wordnet-plugin

- **GitHub**: [OpenVoiceOS/ovos-wordnet-plugin](https://github.com/OpenVoiceOS/ovos-wordnet-plugin)


!!! warning "Alpha channel only"
    Install the plugin from the prerelease channel: `pip install -U --pre ovos-wordnet-plugin`.
    The stable release registers the toolbox as `ovos-wordnet-tool`.

- **Description**: Answers word-knowledge questions from the local WordNet corpus. Registers a `RetrievalEngine` (`opm.agents.retrieval`, entry point `ovos-wordnet-plugin`) that matches locale intent patterns such as "what are the antonyms of dog?" and falls back to multi-sense definition passages for bare word lookups, plus the `ovos-wordnet-tools` toolbox (`define_word`, `word_relations`) documented on [Tool Plugins](tool-plugins.md#available-toolboxes).

- **Config**: `"translate_plugin"` (default `language.translation_module`, or
  `ovos-translate-plugin-server`). The engine uses it to translate an English definition when the
  language has none. If the translation fails, the definition stays in English. The first lookup
  in a language downloads its lexicon, so it needs network access.

---

## ovos-solver-YesNo-plugin

- **GitHub**: [OpenVoiceOS/ovos-solver-YesNo-plugin](https://github.com/OpenVoiceOS/ovos-solver-YesNo-plugin)


- **Description**: A simple tool to indicate whether a user answered "yes" or "no" to a yes/no prompt.

- **Config**: no config keys. It works out of the box with no settings to tune.

!!! note "Deprecated"
    Use [ovos-YesNo-plugin](https://github.com/OpenVoiceOS/ovos-YesNo-plugin) instead:
    `pip install -U --pre ovos-yes-no-plugin`, entry point `ovos-yes-no-plugin`
    (group `opm.agents.yesno`). The stable release requires `ovos-plugin-manager` below 3.0.
    See [Deprecated Repos](deprecated-repos.md).

---

## ovos-solver-failure-plugin

- **GitHub**: [OpenVoiceOS/ovos-solver-failure-plugin](https://github.com/OpenVoiceOS/ovos-solver-failure-plugin)


- **Install**: `pip install -U --pre ovos-solver-failure-plugin`. The stable release has no
  `opm.agents.chat` engine.

- **Entry point**: `ovos-solver-failure-plugin` (group `opm.agents.chat`).

- **Description**: Extreme fallback, just complains it does not have a brain

- **Config**: no config keys. It works out of the box with no settings to tune.

---

## ovos-gguf-plugin

- **GitHub**: [OpenVoiceOS/ovos-gguf-plugin](https://github.com/OpenVoiceOS/ovos-gguf-plugin)


- **Install**: `pip install -U --pre ovos-gguf-plugin`. The plugin has only prereleases.

- **Description**: A unified GGUF wrapper providing chat, summarization, dialog rewriting, translation, language detection, and text-embedding engines, all backed by quantized GGUF models loaded through `llama-cpp-python`. See [GGUF Plugin](gguf-plugin.md) for the full entry-point table.

---

## ovos-persona-server

- **GitHub**: [OpenVoiceOS/ovos-persona-server](https://github.com/OpenVoiceOS/ovos-persona-server)

- **Install**: see [Persona server](persona-server.md).

    !!! warning "Alpha channel only"
        Install the server from the prerelease channel: `pip install -U --pre ovos-persona-server`.


- **Description**: Standalone server that exposes an OVOS persona over an HTTP API.

- **Example**: install the [RiveScript plugin](#ovos-solver-plugin-rivescript). Save this
  persona as `rivescript_bot.json`:

    ```json
    {"name": "rivescript-bot", "handlers": ["ovos-solver-rivescript-plugin"]}
    ```

    Then run `ovos-persona-server --persona rivescript_bot.json`.

---

## ovos-solver-plugin-rivescript

- **GitHub**: [OpenVoiceOS/ovos-solver-plugin-rivescript](https://github.com/OpenVoiceOS/ovos-solver-plugin-rivescript)

- **Install**: `pip install -U --pre ovos-solver-rivescript-plugin`. The package and handler name put the words in a different order from the repo name. The stable release has no `opm.agents.chat` engine.


- **Entry point**: `ovos-solver-rivescript-plugin` (group `opm.agents.chat`).

- **Description**: A rule-based chatbot answer engine for OVOS, using RiveScript pattern matching.

- **Config**: `"lang"`: language code of the RiveScript brain (defaults to `en-us`). The package
  has only an `en-us` brain. A folder `~/.local/share/rivescript/<lang>/` holds your own brain
  for that language and replaces the bundled one. For another language without such a folder, the
  plugin uses `en-us`.

    The chat engine does not translate. The keys `name`, `master`, `age` and `birth_year` set the
    identity of the bot.

---

More `opm.agents.toolbox` ToolBoxes and `opm.agents.chat` engines are on
[Tool Plugins: Available ToolBoxes](tool-plugins.md#available-toolboxes) and
[Tool Plugins: Available Chat Engines](tool-plugins.md#available-chat-engines).
The AIML, RiveScript and failure plugins on this page register under `opm.agents.chat`.

---
**Read next:** [Agent Plugins](agent-plugins.md)
**Related:** [Building Agent Plugins](building-agent-plugins.md) · [Personas & PersonaService](personas.md) · [Agent Tool Plugins](tool-plugins.md)
