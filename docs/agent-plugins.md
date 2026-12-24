# Agent Plugins

<!-- agent-hint
covers: The opm.agents.* engine types, their method contracts and consumers, the deprecated solver types, and the agent plugin catalog.
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/agents.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/agents.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/__init__.py, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-persona:ovos_persona/solvers.py, OpenVoiceOS/ovos-persona:ovos_persona/memory.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-common-query-pipeline-plugin:ovos_commonqa/opm.py, OpenVoiceOS/ovos-option-matcher-fuzzy-plugin:ovos_option_matcher_fuzzy/__init__.py, OpenVoiceOS/ovos-YesNo-plugin:ovos_yes_no/__init__.py, OpenVoiceOS/ovos-wikipedia-plugin:ovos_wikipedia/__init__.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/longterm.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/summarizer.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: building-agent-plugins.md
-->

!!! abstract "In a nutshell"
    Agent plugins are the swappable "brains" your assistant can use to do thinking work: holding a conversation, answering a factual question, summarizing a document, picking the best of several answers, remembering what was said earlier, or figuring out who "she" refers to. You don't run them yourself. OVOS loads them when a config names them. For example, a [persona](personas.md) names the chat engines and the memory plugin that it uses. Think of it like choosing which browser extensions to install, except each "extension" is a different reasoning skill. See [Agents & Personas](personas.md) or the [Glossary](glossary.md) for related terms.

!!! warning "Alpha channel only"
    The agent engine classes and most of the `opm.agents.*` groups need the prerelease of the
    [plugin manager](plugin-manager.md)
    ([`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager)):

    ```bash
    pip install -U --pre ovos-plugin-manager
    ```

    The stable `ovos-plugin-manager` has two of these groups: `opm.agents.memory` and
    `opm.agents.multimodal_adapter`. The import of a base class of any other group raises an
    `ImportError` there. The stable release has the [deprecated solver
    types](#deprecated-solver-types) instead.

    Some agent plugins, for example `ovos-yes-no-plugin`, name a prerelease of the plugin manager
    in their requirements. A plain `pip install` of such a plugin also installs that prerelease.
    Read [Release Channels](release-channels.md) before you mix channels.

**For beginners:** agent plugins are the installable building blocks that let an assistant think,
answer, rank, summarize, remember, or resolve pronouns. The `handlers` list of a
[persona](personas.md) takes chat and retrieval engines. Its `memory_module` key takes one memory
plugin. The [PersonaService](personas.md#personaservice-pipeline-plugin) loads those. A persona
that names another agent type in `handlers` fails to load with `'<name>' not installed`.

The component that uses another type loads it from its own config. A skill loads the yes/no and
option matcher engines. The [Wikipedia plugin](agent-plugins-reference.md#ovos-wikipedia-plugin)
loads the extractive QA and reranker engines. Each plugin advertises itself to OVOS through an OPM
entry-point group.

!!! warning "Alpha channel only"
    The `handlers` and `memory_module` keys need the prerelease of `ovos-persona`
    (`pip install -U --pre ovos-persona`). The stable release reads only the `solvers` key and
    loads only the deprecated solver plugins. A skill loads the yes/no and option matcher engines
    only with the prerelease of `ovos-workshop` (`pip install -U --pre ovos-workshop`).
    `ovos-wikipedia-plugin` has only prereleases (`pip install -U --pre ovos-wikipedia-plugin`).

**For advanced users:** every agent engine subclasses an abstract base in
`ovos_plugin_manager.templates.agents` and registers under one `opm.agents.*` group (each with a
parallel `*.config` group for config metadata). The discovery helpers live in
`ovos_plugin_manager.agents`. The authoritative group/base-class mapping:

| Entry-point group | Base class | Purpose |
|---|---|---|
| `opm.agents.chat` | `ChatEngine` | Multi-turn conversational LLM |
| `opm.agents.chat.multimodal` | `MultimodalChatEngine` | Chat with image/audio/file input |
| `opm.agents.multimodal_adapter` | `MultimodalAdapter` | Render non-text content as text |
| `opm.agents.summarizer` | `SummarizerEngine` | Condense a document |
| `opm.agents.summarizer.chat` | `ChatSummarizerEngine` | Compress a chat history |
| `opm.agents.reranker` | `ReRankerEngine` | Score/rank candidate answers |
| `opm.agents.option_matcher` | `OptionMatcherEngine` | Match an utterance to a fixed option set |
| `opm.agents.extractive_qa` | `ExtractiveQAEngine` | Extract the answering passage from evidence |
| `opm.agents.nli` | `NaturalLanguageInferenceEngine` | Premise → hypothesis entailment |
| `opm.agents.yesno` | `YesNoEngine` | Classify a response as yes / no / unknown |
| `opm.agents.coref` | `CoreferenceEngine` | Pronoun / coreference resolution |
| `opm.agents.memory` | `AgentContextManager` | Per-session conversation history |
| `opm.agents.retrieval` | `RetrievalEngine` | Query a knowledge base and return scored passages |
| `opm.agents.retrieval.documents` | `DocumentIndexerEngine` | Index + retrieve over a document corpus |
| `opm.agents.retrieval.qa` | `QAIndexerEngine` | Index + retrieve over a Q/A corpus |
| `opm.agents.toolbox` | `ToolBox` (in `ovos_plugin_manager.templates.agent_tools`; finder `find_toolbox_plugins` in `ovos_plugin_manager.persona`) | Tool / function-calling registry |

[Plugin Types Reference](plugin-types-reference.md) lists the entry-point groups of every plugin
type.

To write your own engine, see [Building Agent Plugins](building-agent-plugins.md) for
the base-class decision guide and the method contracts.
[Agent Plugin Walkthroughs](agent-plugin-walkthroughs.md) has worked examples and the solver
migration path.

The legacy `opm.solver.*` groups (and the `QuestionSolver` family in
`ovos_plugin_manager.templates.solvers`) are deprecated. See [Deprecated Solver
Types](#deprecated-solver-types) below for the migration map. For per-engine method contracts and
config examples, see [Agent Engine Types](#agent-engine-types) below and [Agents &
Personas](personas.md).

---

## Agent Engine Types

OVOS provides a full suite of specialized agent engine types beyond simple chat. Each type solves
a specific NLP sub-problem and registers under its own OPM entry point group. This makes it
discoverable, configurable, and usable together with other engine types on its own.

All base classes live in `ovos_plugin_manager.templates.agents`. The deprecated solver API
(`opm.solver.*`) is covered in [Deprecated Solver Types](#deprecated-solver-types) below. Use
`opm.agents.*` for every plugin you write.

### Chat, retrieval, and adapter types

| Base class | Methods that a plugin implements |
|---|---|
| `ChatEngine` | `continue_chat(messages, session_id="default", lang=None, units=None, tools=None) -> AgentMessage` |
| `RetrievalEngine` | `query(query, lang=None, k=3) -> List[Tuple[str, float]]` |
| `DocumentIndexerEngine` | `ingest_corpus(corpus: List[str])` and `query(query, lang=None, k=3)` |
| `QAIndexerEngine` | `ingest_corpus(corpus: Dict[str, str])` and `query(query, lang=None, k=3)` |
| `MultimodalAdapter` | `convert(message: MultimodalAgentMessage) -> AgentMessage` |

The [agentic loop](agentic-loop.md) plugins of
[`ovos-agentic-loop`](https://github.com/OpenVoiceOS/ovos-agentic-loop) are `ChatEngine` plugins
that reason in several steps. For `ToolBox`, see [Agent Tool Plugins](tool-plugins.md).

---

### ReRanker: `opm.agents.reranker`

**Base class:** `ReRankerEngine`

Scores a list of candidate answers by relevance to a query and returns them ranked highest-first.
The [Wikipedia plugin](agent-plugins-reference.md#ovos-wikipedia-plugin) loads the engine that its
`reranker` config key names. The [Common Query pipeline](cq-pipeline.md) does not load this type.
See the note below.

```python
from ovos_plugin_manager.templates.agents import ReRankerEngine

candidates = ["Bohemian Rhapsody by Queen", "Bohemian Groove Mix"]

# Returns: List[Tuple[float, str]] sorted descending
ranked = engine.rerank("play bohemian rhapsody", candidates)
best = engine.select_answer("play bohemian rhapsody", candidates)

```

!!! note "Score semantics"
    `ReRankerEngine.rerank()` returns `(score, option)` pairs, but the base class does
    **not** fix the score's scale. It is whatever the underlying model produces. No
    OpenVoiceOS-org repository ships a `ReRankerEngine` implementation. The reranker in
    use, [`ovos-flashrank-reranker-plugin`](https://github.com/OpenVoiceOS/ovos-flashrank-reranker-plugin), registers three legacy groups
    (`opm.solver.multiple_choice`, `opm.solver.reading_comprehension` and
    `opm.solver.summarization`) and no `opm.agents.*` group. The Common Query pipeline loads
    its `opm.solver.multiple_choice` plugin, a `MultipleChoiceSolver`. Its scores land in **`[0, 1]`** because
    the underlying FlashRank library normalizes cross-encoder outputs, so
    `min_reranker_score` reads as a probability-like threshold there. A reranker backed
    by a raw-logit model would need its own calibration. Check the plugin's docs before
    reusing the same threshold.

#### Common Query pipeline config

```json
{
  "intents": {
    "ovos-common-query-pipeline-plugin": {
      "min_self_confidence": 0.5,
      "min_reranker_score": 0.2,
      "reranker": "<your-reranker-plugin>",
      "<your-reranker-plugin>": {}
    }
  }
}

```

The `reranker` key names an installed legacy `opm.solver.multiple_choice` plugin (see the
note above). The default is `ovos-flashrank-reranker-plugin`, which loads only when it is
installed. See [Common Query pipeline](cq-pipeline.md) for the other keys.

---

### Extractive QA: `opm.agents.extractive_qa`

**Base class:** `ExtractiveQAEngine`

Given a paragraph of evidence text and a question, returns the exact sentence(s) that answer
the question. The [Wikipedia plugin](agent-plugins-reference.md#ovos-wikipedia-plugin) uses this
type when its `extractive_qa` config key names an installed plugin. Without the key, it does not
load one.

```python
evidence = (
    "The Eiffel Tower stands 330 metres tall. "
    "It was constructed from 1887 to 1889 as the centrepiece of the 1889 World's Fair."
)
answer = engine.get_best_passage(evidence, "How tall is the Eiffel Tower?")

# "The Eiffel Tower stands 330 metres tall."

```

No OVOS org plugin implements this type. The base class and entry-point group exist so a plugin can provide one — see [Building Agent Plugins](building-agent-plugins.md).

---

### Summarizer: `opm.agents.summarizer`

**Base class:** `SummarizerEngine`

Condenses a plain-text document into a shorter summary. The base class sets no length: the plugin
and its prompt decide it. A skill can use it to shorten a long text before [TTS](tts-plugins.md)
speaks it. No OpenVoiceOS skill or pipeline loads this type. Your code gets the plugin class with
`load_summarizer_plugin()` from `ovos_plugin_manager.agents`.

```python
summary = engine.summarize(long_article_text)

```

Implementations: `OpenAISummarizer` from the [OpenAI plugin](openai-plugin.md) (entry point `ovos-summarizer-openai-plugin`), and `GGUFSummarizer` from the [GGUF plugin](gguf-plugin.md) (entry point `ovos-summarizer-gguf-plugin`).

!!! warning "Alpha channel only"
    `OpenAISummarizer` implements this type only in the prerelease of `ovos-openai-plugin`
    (`pip install -U --pre ovos-openai-plugin`). The stable release registers it in the deprecated
    `opm.solver.summarization` group. `ovos-gguf-plugin` has only prereleases
    (`pip install -U --pre ovos-gguf-plugin`).

---

### Chat Summarizer: `opm.agents.summarizer.chat`

Converts a structured `List[AgentMessage]` chat history into a concise narrative summary. A memory plugin can use one to compress history
when it exceeds `max_history` messages, keeping the context window manageable.

```python
from ovos_plugin_manager.templates.agents import AgentMessage, MessageRole

messages = [
    AgentMessage(MessageRole.USER, "What's the weather?"),
    AgentMessage(MessageRole.ASSISTANT, "It's sunny and 22°C."),
]
summary_text = engine.summarize(messages)

```

No OVOS org plugin implements this type. The base class and entry-point group exist so a plugin can provide one — see [Building Agent Plugins](building-agent-plugins.md).

---

### NLI: `opm.agents.nli`

**Base class:** `NaturalLanguageInferenceEngine`

Predicts whether a *premise* logically entails a *hypothesis*. A skill can use it for reasoning
chains, intent conflict detection, and condition evaluation. No OpenVoiceOS component loads this
type.

```python
print(engine.predict_entailment("It is raining heavily.", "The weather is wet."))  # True
print(engine.predict_entailment("It is sunny.", "You need an umbrella."))           # False

```

No OVOS org plugin implements this type. The base class and entry-point group exist so a plugin can provide one — see [Building Agent Plugins](building-agent-plugins.md).

---

### Yes/No Classifier: `opm.agents.yesno`

Classifies a user's ambiguous confirmation as `True` (yes), `False` (no), or `None` (unclear).

```python
print(engine.yes_or_no("Do you want me to set a timer?", "sure, go ahead"))  # True
print(engine.yes_or_no("Shall I call John?", "no, not now"))                  # False
print(engine.yes_or_no("Ready?", "what do you mean?"))                        # None

```

`OVOSSkill.ask_yesno()` returns `"yes"` or `"no"`. When the reply is neither, it returns the user's
reply unchanged, so a skill must handle that case.

!!! warning "Alpha channel only"
    `ask_yesno()` loads an engine of this type only in the prerelease of `ovos-workshop`
    (`pip install -U --pre ovos-workshop`). It loads the engine that the `ask_yesno_plugin` key of
    the skill's `settings.json` names, then `skills.ask_yesno_plugin` in `mycroft.conf`. It uses
    `ovos-yes-no-plugin` when neither is set. The stable release calls `YesNoSolver` from
    `ovos-solver-YesNo-plugin`, and the `ask_yesno_plugin` key has no effect there.

[`ovos-YesNo-plugin`](https://github.com/OpenVoiceOS/ovos-YesNo-plugin) (PyPI `ovos-yes-no-plugin`) implements this type with `HeuristicYesNoEngine`. To write another one, see [Building Agent Plugins](building-agent-plugins.md).

---

### Option Matcher: `opm.agents.option_matcher`

**Base class:** `OptionMatcherEngine`

Resolves a free-form user reply to one entry in a fixed list of options. This is the engine behind a
skill's `ask_selection()`.

The reference implementation,
[`ovos-option-matcher-fuzzy-plugin`](https://github.com/OpenVoiceOS/ovos-option-matcher-fuzzy-plugin)
(`FuzzyOptionMatcherPlugin`), resolves in this order: fuzzy match via ovos-utils `match_one` (difflib `SequenceMatcher` ratio) when the score
reaches `min_conf` (default `0.65`), then locale-aware "last option" vocab, then a spoken position from 1 to
the number of options.
It returns `None` if nothing matches.

!!! warning "Alpha channel only"
    `OVOSSkill.ask_selection()` loads an engine of this type only in the prerelease of
    `ovos-workshop` (`pip install -U --pre ovos-workshop`). It loads the engine named by the
    top-level `ask_selection_plugin` key of the skill's `settings.json`, then by
    `skills.ask_selection_plugin` in `mycroft.conf`, defaulting to
    `ovos-option-matcher-fuzzy-plugin` when neither is set. It passes its own `min_conf` argument to
    the engine on each call. A skill sets `min_conf` in code, and a `min_conf` value in settings has
    no effect. The stable release matches the reply in its own code, and the `ask_selection_plugin`
    key has no effect there.

    The prerelease of `ovos-option-matcher-fuzzy-plugin`
    (`pip install -U --pre ovos-option-matcher-fuzzy-plugin`) reads the position with `numtag`: the
    first ordinal or cardinal number from 1 to the number of options, in reading order. The stable
    release of the plugin does not use `numtag`.

---

### Coreference Resolution: `opm.agents.coref`

**Base class:** `CoreferenceEngine`

Resolves pronouns and ambiguous references in voice commands against recent conversation context.
The base class owns the *state* (a per-language context vault). The plugin subclass provides the
*intelligence* (the NLP that rewrites the text). `resolve()` calls `contains_corefs()` before
`solve_corefs()`, to skip expensive work when no pronouns are present.

```python

# Stateless one-shot resolution:
result = engine.resolve("Turn it off", lang="en")

# With memory: register context, then resolve future turns against it
engine.set_context("it", "Bohemian Rhapsody", lang="en")
result = engine.resolve("Turn it off", lang="en", use_memory=True)

# "Turn Bohemian Rhapsody off"

```

`use_memory` (default `False`) gates the learn/apply-context steps. Pass `use_memory=True` to
have `resolve()` apply previously registered context and learn new mappings from each turn.
`context_ttl` (config key, default `120` s) controls how long a tracked context entry remains
valid before it is pruned.

No OVOS org plugin implements this type. The base class and entry-point group exist so a plugin can provide one — see [Building Agent Plugins](building-agent-plugins.md).

---

### Memory / Context Manager: `opm.agents.memory`

**Base class:** `AgentContextManager`

Manages per-session conversation history. The default implementation (`BasicShortTermMemory`
from [`ovos-persona`](https://github.com/OpenVoiceOS/ovos-persona)) stores history in RAM with
`max_history` truncation.

!!! warning "Alpha channel only"
    Only the prerelease of `ovos-persona` includes `BasicShortTermMemory` and reads `memory_module`
    (`pip install -U --pre ovos-persona`). The stable release does neither. `ovos-memory-plugins`
    has only prereleases.

```python
from ovos_plugin_manager.templates.agents import AgentContextManager, AgentMessage

# Abstract interface: a plugin implements all three methods
history = manager.get_history(session_id)  # List[AgentMessage]
ctx = manager.build_conversation_context(utterance, session_id)  # List[AgentMessage]
manager.update_history([user_msg, assistant_msg], session_id)

```

`ovos-memory-plugin-longterm` also folds older turns into a rolling summary. It comes from
[`ovos-memory-plugins`](https://github.com/OpenVoiceOS/ovos-memory-plugins):

```bash
pip install -U --pre ovos-memory-plugins
```

A persona selects it with these keys:

```json
{
  "memory_module": "ovos-memory-plugin-longterm",
  "ovos-memory-plugin-longterm": {
    "api_url": "http://localhost:8000/v1",
    "summarize_every": 6,
    "recent_window": 4
  }
}

```

The plugin sends no API key, so the endpoint must accept requests without one. The summary reaches
the chat engine as a `system` message. The
[`ovos-openai-plugin`](https://github.com/OpenVoiceOS/ovos-openai-plugin) chat engine drops that
message unless its config sets `allow_system_prompts` to `true`. See
[Persona Memory](persona-memory.md) for all memory plugins and their keys.

The default no-LLM memory plugin `ovos-agents-short-term-memory-plugin` (`BasicShortTermMemory`)
needs no API key.

---

### Multimodal Chat: `opm.agents.chat.multimodal`

Extends `ChatEngine` with image input. Images are passed as base64-encoded strings in
`MultimodalAgentMessage.image_content`. OPM does not strip data-URI headers, so the plugin
handles them.

```python
from ovos_plugin_manager.templates.agents import MultimodalAgentMessage, MessageRole

messages = [
    MultimodalAgentMessage(
        role=MessageRole.USER,
        content="What is in this image?",
        image_content=[b64_string],
    )
]
reply = engine.continue_chat(messages)

```

No OVOS org plugin implements this type. The base class and entry-point group exist so a plugin can provide one. See [Building Agent Plugins](building-agent-plugins.md).

---

## Deprecated Solver Types

The legacy `opm.solver.*` entry points are deprecated. Migrate existing plugins to the
corresponding `opm.agents.*` types.

| Deprecated entry point | Replacement | Why |
|---|---|---|
| `opm.solver.question` (`QuestionSolver`) | `opm.agents.chat` (`ChatEngine`) | Single-turn Q&A folds into the general chat contract. No separate type is needed. |
| `opm.solver.chat` (`ChatMessageSolver`) | `opm.agents.chat` (`ChatEngine`) | Same engine type as above. The two deprecated solvers converge on one replacement. |
| `opm.solver.question` (`CorpusSolver`) | `opm.agents.retrieval.documents` (`DocumentIndexerEngine`) | The engine indexes a list of texts with `ingest_corpus`. |
| `opm.solver.question` (`QACorpusSolver`) | `opm.agents.retrieval.qa` (`QAIndexerEngine`) | The engine indexes question and answer pairs with `ingest_corpus`. |
| `opm.solver.summarization` (`TldrSolver`) | `opm.agents.summarizer` (`SummarizerEngine`) | Renamed for clarity. The method is `summarize()` instead of `get_tldr()`. The engine does not translate the document, but `TldrSolver` can when its `enable_tx` argument is true. |
| `opm.solver.reading_comprehension` (`EvidenceSolver`) | `opm.agents.extractive_qa` (`ExtractiveQAEngine`) | Renamed to match the standard NLP task name (extractive QA over evidence). |
| `opm.solver.multiple_choice` (`MultipleChoiceSolver`) | `opm.agents.reranker` (`ReRankerEngine`) | Choosing among options is really scoring and ranking candidates, so it moved under the reranker contract. |
| `opm.solver.entailment` (`EntailmentSolver`) | `opm.agents.nli` (`NaturalLanguageInferenceEngine`) | Renamed to the standard NLI task name. Entailment is one of NLI's three labels. |
| `opm.coreference` | `opm.agents.coref` | Moved under the unified `opm.agents.*` namespace alongside the other engine types. |

A `QuestionSolver` that only looks up knowledge can port to `RetrievalEngine`
(`opm.agents.retrieval`) instead of `ChatEngine`.

The deprecated solver classes remain in `ovos_plugin_manager.templates.solvers`. The deprecated
coreference class is in `ovos_plugin_manager.templates.coreference`. `PersonaService` still loads
`QuestionSolver` and `ChatMessageSolver` plugins. The Common Query pipeline still loads
`MultipleChoiceSolver` plugins. Do not use a deprecated class in a plugin that you write.

---

## Plugin catalog

| Plugin | Description | License | Maturity |
|--------|-------------|---------|----------|
| [ovos-qdrant-embeddings-plugin](agent-plugins-reference.md#ovos-qdrant-embeddings-plugin) | The `QdrantEmbeddingsDB` plugin integrates with the [qdrant](https://qdrant.tech/) database to store, retrieve, and query embeddings. This plugin extends the abstract `EmbeddingsDB` class, using qdrant's capabilities. | MIT | Beta |
| [ovos-solver-plugin-aiml](agent-plugins-reference.md#ovos-solver-plugin-aiml) | A rule-based chatbot answer engine for OVOS, using AIML pattern matching. PyPI: `ovos-solver-aiml-plugin`. | MIT | Alpha |
| [ovos-persona](agent-plugins-reference.md#ovos-persona) | The persona pipeline (the **`PersonaService`** class) brings multi-persona management to OpenVoiceOS (OVOS), enabling interactive conversations with virtual assistants. With personas, you can customize how queries are handled by assigning specific solvers to each persona. | Apache-2.0 | Stable |
| [ovos-openai-plugin](agent-plugins-reference.md#ovos-openai-plugin) | Uses the [OpenAI Chat Completions API](https://platform.openai.com/docs/api-reference/chat/create) to provide a chat engine, a dialog-rewriting transformer, and a summarizer, all pointed at any OpenAI-compatible endpoint. | Apache-2.0 | Beta |
| [ovos-messagebus-chat-plugin](agent-plugins-reference.md#ovos-messagebus-chat-plugin) | `OVOSMessagebusChatAgent`: a `ChatEngine` (`opm.agents.chat`, entry point `ovos-messagebus`) that proxies each turn through a connected OVOS messagebus pipeline. | Apache-2.0 | Alpha |
| [ovos-wikipedia-plugin](agent-plugins-reference.md#ovos-wikipedia-plugin) | Answers factual questions by querying Wikipedia. | Apache-2.0 | Alpha |
| [ovos-chromadb-embeddings-plugin](agent-plugins-reference.md#ovos-chromadb-embeddings-plugin) | The `ChromaEmbeddingsDB` plugin integrates with the [ChromaDB](https://www.trychroma.com/) database to store, retrieve, and query embeddings. This plugin extends the abstract `EmbeddingsDB` class, using ChromaDB's capabilities. | MIT | Beta |
| [ovos-wolfram-alpha-plugin](agent-plugins-reference.md#ovos-wolfram-alpha-plugin) | Answers computational and factual questions via the Wolfram Alpha API. | Apache-2.0 | Alpha |
| [ovos-ddg-plugin](agent-plugins-reference.md#ovos-ddg-plugin) | Answers questions using DuckDuckGo instant-answer results. | Apache-2.0 | Alpha |
| [ovos-wordnet-plugin](agent-plugins-reference.md#ovos-wordnet-plugin) | Answers word-knowledge questions (definitions, synonyms, antonyms, and other relations) from the local WordNet corpus, as both a `RetrievalEngine` and a toolbox. | Apache-2.0 | Alpha |
| [ovos-solver-YesNo-plugin](agent-plugins-reference.md#ovos-solver-yesno-plugin) | A simple tool to indicate whether a user answered "yes" or "no" to a yes/no prompt. | MIT | Deprecated |
| [ovos-solver-failure-plugin](agent-plugins-reference.md#ovos-solver-failure-plugin) | Extreme fallback, just complains it does not have a brain | MIT | Beta |
| [ovos-gguf-plugin](agent-plugins-reference.md#ovos-gguf-plugin) | Unified GGUF wrapper for chat, summarization, dialog rewriting, translation, language detection, and text embeddings, all backed by quantized GGUF models via `llama-cpp-python`. | MIT | Beta |
| [ovos-persona-server](agent-plugins-reference.md#ovos-persona-server) | Standalone server that exposes an OVOS persona over an HTTP API. | Apache-2.0 | Stable |
| [ovos-solver-plugin-rivescript](agent-plugins-reference.md#ovos-solver-plugin-rivescript) | A rule-based chatbot answer engine for OVOS, using RiveScript pattern matching. PyPI: `ovos-solver-rivescript-plugin`. | MIT | Alpha |

--8<-- "snippets/maturity-disclaimer.md"

!!! note "`ovos-solver-YesNo-plugin` is deprecated"
    Use [ovos-YesNo-plugin](https://github.com/OpenVoiceOS/ovos-YesNo-plugin) instead. See [Deprecated Repos](deprecated-repos.md).

See [Tool Plugins: Available ToolBoxes](tool-plugins.md#available-toolboxes) and
[Tool Plugins: Available Chat Engines](tool-plugins.md#available-chat-engines) for the
standalone `opm.agents.toolbox` and `opm.agents.chat` plugin registries.

## Learn more

Full technical detail per plugin (repository link, entry-point group, config keys) lives on the
[Agent Plugins Reference](agent-plugins-reference.md) page linked from the table above.

---
**Read next:** [Building Agent Plugins](building-agent-plugins.md)
**Related:** [Agent Plugins Reference](agent-plugins-reference.md) · [Personas & PersonaService](personas.md) · [Agent Tool Plugins](tool-plugins.md) · [OpenAI-compatible](openai-plugin.md) · [GGUF / Local LLM](gguf-plugin.md)
