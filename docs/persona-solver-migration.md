# Move From Solver Plugins to Agent Engines

<!-- agent-hint
covers: moving from solver plugins to agent engines
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/agents.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/solvers.py, OpenVoiceOS/ovos-persona:ovos_persona/solvers.py, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/chat.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/persona-solver-migration.md
see: agent-plugins.md
-->

--8<-- "snippets/alpha-only.md"

This page ports a solver plugin to the agent engine classes, and updates a [persona file](personas.md) that lists solver plugins. You maintain a solver plugin, or a persona file that names solver plugins. Solver plugins still load and answer, and each solver class logs a deprecation warning. A `ChatEngine` gets the full message list and the session id, so it can use the [persona memory](persona-memory.md). A `QuestionSolver` gets only the last question.

A persona gives a `ChatMessageSolver` a list of `AgentMessage` objects, not a list of dicts. A solver that reads `message["content"]` raises an error there.

## Class mapping

| Solver base class | Agent base class | Method to implement |
|---|---|---|
| `QuestionSolver` | `ChatEngine` | `continue_chat(messages, session_id, lang, units, tools)` |
| `ChatMessageSolver` | `ChatEngine` | `continue_chat(messages, session_id, lang, units, tools)` |
| `CorpusSolver` | `DocumentIndexerEngine` | `ingest_corpus(corpus)` (a list of texts), `query(query, lang, k)` |
| `QACorpusSolver` | `QAIndexerEngine` | `ingest_corpus(corpus)` (a dict of question to answer), `query(query, lang, k)` |

`query` returns a list of `(text, score)` tuples. A `QuestionSolver` that only looks up knowledge can port to `RetrievalEngine`, which has the `query(query, lang, k)` method. For `TldrSolver`, `EvidenceSolver`, `MultipleChoiceSolver` and `EntailmentSolver`, read [Deprecated Solver Types](agent-plugins.md#deprecated-solver-types).

The solver classes are in `ovos_plugin_manager.templates.solvers`. The agent classes are in `ovos_plugin_manager.templates.agents`. Both modules are part of [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager).

## Port a solver

These things change in a port:

- An agent engine does not translate. With `enable_tx`, the `spoken_answer` method of a `QuestionSolver` translates the question and the answer when the solver does not support the language. The default `stream_utterances`, which a persona uses for a spoken reply, does not translate. A `CorpusSolver` is an exception, because its `get_spoken_answer` translates. The engine must translate the question and the answer itself, or fail for a language that it does not support.

- `continue_chat` of a `ChatEngine` receives `AgentMessage` objects and returns an `AgentMessage`. A `ChatMessageSolver` declares a list of dicts and returns a string. Read `message.content`, not `message["content"]`.

- A `QuestionSolver` streams its answer one sentence at a time. The default `stream_sentences` of a `ChatEngine` splits the answer only at line breaks. Override it to give one sentence at a time.

To try a port, do these steps:

1. Install the packages:

    ```bash
    pip install -U --pre ovos-persona ovos-openai-plugin
    ```

2. Run this script. It runs a solver and its port side by side:

    ```python
    from typing import List, Optional

    from ovos_plugin_manager.templates.agents import AgentMessage, ChatEngine, MessageRole
    from ovos_plugin_manager.templates.solvers import QuestionSolver


    class EchoSolver(QuestionSolver):
        def get_spoken_answer(self, query, lang=None, units=None):
            return f"you said {query}"


    class EchoEngine(ChatEngine):
        def continue_chat(self, messages: List[AgentMessage], session_id: str = "default",
                          lang: Optional[str] = None, units: Optional[str] = None,
                          tools=None) -> AgentMessage:
            return AgentMessage(MessageRole.ASSISTANT, f"you said {messages[-1].content}")


    print("solver:", EchoSolver().spoken_answer("hello", lang="en-US"))
    reply = EchoEngine().continue_chat([AgentMessage(MessageRole.USER, "hello")], session_id="kitchen")
    print("engine:", reply.content)
    ```

Output of a run, with the log lines shortened:

```text
WARNING - Deprecation version=4.0.0. ... ovos_plugin_manager.templates.solvers has been deprecated and will be removed in the next major release.
WARNING - Deprecation version=4.0.0. ... QuestionSolver has been deprecated and will be removed in the next major release. Please migrate your code to use ChatEngine / RetrievalEngine
solver: you said hello
engine: you said hello
```

The `version` in the warning is the next major version of the installed `ovos-plugin-manager`. It does not state when the class goes away.

Register the engine class under an agent entry point group in `pyproject.toml`. A chat engine uses `opm.agents.chat`. A retrieval engine uses `opm.agents.retrieval`. A document indexer uses `opm.agents.retrieval.documents`. A question and answer indexer uses `opm.agents.retrieval.qa`.

## Update a persona file

A persona file names plugins by their entry point names. [`ovos-persona`](https://github.com/OpenVoiceOS/ovos-persona) reads the names from `handlers`, and `solvers` is an alias. Replace each name in the first column with the name in the second column. The agent plugins in the second column do not register the old names.

| Old name | Entry point name | Package to install |
|---|---|---|
| `ovos-solver-openai-plugin` | `ovos-chat-openai-plugin` | [`ovos-openai-plugin`](https://github.com/OpenVoiceOS/ovos-openai-plugin) |
| `ovos-solver-plugin-wikipedia`, `ovos-solver-wikipedia-plugin` | `ovos-wikipedia-plugin` | [`ovos-wikipedia-plugin`](https://github.com/OpenVoiceOS/ovos-wikipedia-plugin) |
| `ovos-solver-plugin-ddg`, `ovos-solver-ddg-plugin` | `ovos-ddg-plugin` | [`ovos-ddg-plugin`](https://github.com/OpenVoiceOS/ovos-ddg-plugin) |
| `ovos-solver-plugin-wolfram-alpha` | `ovos-wolfram-alpha-plugin` | [`ovos-wolfram-alpha-plugin`](https://github.com/OpenVoiceOS/ovos-wolfram-alpha-plugin) |
| `ovos-solver-wordnet-plugin` | `ovos-wordnet-plugin` | [`ovos-wordnet-plugin`](https://github.com/OpenVoiceOS/ovos-wordnet-plugin) |

Install the package for each name that the persona lists. This command installs all five:

```bash
pip install -U --pre ovos-openai-plugin ovos-wikipedia-plugin ovos-ddg-plugin ovos-wolfram-alpha-plugin ovos-wordnet-plugin
```

A persona with one unknown or uninstalled name does not load. The log says:

```text
Failed to load '<persona>': '<name>' not installed
```

The configuration block of a handler has the entry point name as its key. When you rename a handler, rename its block too. If you do not, the engine starts with its default configuration, and the persona still loads. The log does not name the unused block. `ovos-wolfram-alpha-plugin` has no default `appid`, so it logs an error when it starts and answers no question. This persona uses a local server with the [OpenAI agent plugin](openai-plugin.md):

```json
{
  "name": "Helper",
  "handlers": ["ovos-chat-openai-plugin"],
  "ovos-chat-openai-plugin": {
    "api_url": "http://localhost:11434/v1",
    "key": "sk-xxxx",
    "model": "llama3",
    "system_prompt": "You are a helpful assistant."
  }
}
```

`ovos-chat-openai-plugin` does not read `initial_prompt`, `enable_memory` or `memory_size`. Use `system_prompt`, and let the persona memory keep the history.

## Related pages

- [Personas and Memory](personas-and-memory.md)
- [Personas](personas.md)
- [Agent Engine Types](agent-plugins.md)
- [Agent Plugin Reference](agent-plugins-reference.md)
- [Building Agent Plugins](building-agent-plugins.md)
- [OpenAI Agent Plugin](openai-plugin.md)
