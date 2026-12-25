# AI Agents & Personas in OpenVoiceOS

<!-- agent-hint
covers: The agent engine groups, the persona JSON format, persona memory, the PersonaService pipeline and its configuration, and the messagebus chat engine.
source: OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-persona:ovos_persona/solvers.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/agents.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/chat.py, OpenVoiceOS/ovos-memory-plugins:ovos_memory_plugins/longterm.py, OpenVoiceOS/ovos-messagebus-chat-plugin:ovos_messagebus_chat_plugin/__init__.py, OpenVoiceOS/ovos-solver-failure-plugin:ovos_solver_failure_plugin/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: persona-pipeline.md
-->

!!! abstract "In a nutshell"
    A "persona" is a chosen personality and brain for your assistant. Think of it as deciding *who* answers you and how they sound, much like picking a character. Behind each persona are interchangeable "engines" (the actual AI pieces that do the thinking), and a routing layer decides which persona should handle each thing you say. This lets you swap or combine brains without rebuilding the whole assistant. To dig deeper see [Tool Plugins](tool-plugins.md) and [Persona Memory](persona-memory.md), or the [Glossary](glossary.md) for unfamiliar terms.

!!! tip "Just want an LLM (ChatGPT-style) answering your questions? 3 steps"
    1. **Install a chat backend**: a cloud [OpenAI-compatible](openai-plugin.md) model, or a
       fully-local [GGUF](gguf-plugin.md) model (no account, and no internet when `model` is the
       path of a file on the device).
    2. **Create a persona** that points at it: a small JSON file in `~/.config/ovos_persona/`
       (see [Defining a persona](#personas-named-agent-identities) below).
    3. **Send unanswered questions to it**: add `ovos-persona-pipeline-plugin-low` to
       `intents.pipeline`, before `ovos-fallback-pipeline-plugin-low` (see
       [Pipeline placement](#pipeline-placement)). Set `handle_fallback: true`, and set
       `default_persona` to the name of your persona. The
       [persona pipeline](persona-pipeline.md) page describes the stages.

    After these steps, the LLM answers anything that no skill handles. The sections below give the full
    architecture. You don't need it to get started.

!!! warning "Alpha channel only"
    The `opm.agents.chat` engines and the `handlers` key need the prerelease of the persona
    packages:

    ```bash
    pip install -U --pre ovos-persona ovos-openai-plugin
    ```

    The stable [`ovos-persona`](https://github.com/OpenVoiceOS/ovos-persona) reads only the `solvers` key. It loads a persona file that has
    only `handlers`, but that persona has no LLM and logs no error about it.

OpenVoiceOS (OVOS) provides a flexible, modular system for integrating AI agents into voice-first
environments. The architecture is built in layers: low-level **agent engine plugins** registered
through OPM, named **personas** that combine one or more engines into a conversational identity,
and the **PersonaService** pipeline plugin that routes live utterances to the right persona at
runtime.

---

## Agent Engine Plugins (OPM `opm.agents.*`)

Agent engines are the building blocks. Each engine type solves one well-defined sub-problem. They
are discovered and loaded by
[`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) at runtime using
Python entry points.

See [Agent Plugins](agent-plugins.md) for the full `opm.agents.*` entry-point table. The
engine types used below are:

| Entry point group | Base class | Purpose |
|---|---|---|
| `opm.agents.chat` | `ChatEngine` | Multi-turn conversational LLM |
| `opm.agents.memory` | `AgentContextManager` | Per-session conversation history management |
| `opm.agents.toolbox` | `ToolBox` | Tool/function-calling registry |

Each group has a parallel `*.config` group for plugin config metadata. The chat and memory base
classes are in `ovos_plugin_manager.templates.agents`. `ToolBox` is in
`ovos_plugin_manager.templates.agent_tools`. The `AgentMessage` dataclass carries messages between
engines:

```python
from ovos_plugin_manager.templates.agents import AgentMessage, MessageRole

msg = AgentMessage(role=MessageRole.USER, content="What is the speed of light?")

```

`MessageRole` values: `SYSTEM`, `DEVELOPER`, `USER`, `ASSISTANT`, `TOOL`.

See [Agent Plugins](agent-plugins.md) for the engine-type reference. For configuration examples,
see [OpenAI-compatible](openai-plugin.md) and [GGUF / Local LLM](gguf-plugin.md).

---

## Personas (Named Agent Identities)

A **persona** is a named conversational identity defined by a JSON file (or an OPM plugin entry
point). It lists one or more agent engine plugin IDs in priority order and carries per-plugin
configuration inline.

```json
{
  "name": "My Assistant",
  "handlers": ["ovos-chat-openai-plugin"],
  "ovos-chat-openai-plugin": {
    "api_url": "https://api.openai.com/v1",
    "key": "sk-...",
    "model": "gpt-4o-mini",
    "system_prompt": "You are a helpful voice assistant. Be concise."
  }
}

```

The `"solvers"` key is an alias for `"handlers"`. Plugins are tried in order.
The first handler that returns a non-empty answer wins.

### Available Personas

`opm.plugin.persona` plugins ship a ready-made persona as a static dict, which `ovos-persona`
loads directly instead of reading a hand-written JSON file. The dict is the same shape as the
JSON file: a `name`, a `solvers` or `handlers` list that names the plugins to try in order, and
one config block per named plugin.

```python
LLAMA_DEMO = {
    "name": "Remote LLama",
    "solvers": ["ovos-chat-openai-plugin"],
    "ovos-chat-openai-plugin": {
        "api_url": "https://llama.smartgic.io/v1",
        "key": "sk-xxxx",
        "model": "llama3.1:8b"
    }
}
```

A top-level `chat_engine` or `system_prompt` key has no effect. Set `system_prompt` inside the
config block of the chat engine.

!!! warning "Alpha channel only"
    The `LLAMA_DEMO` dict above and the `Remote Llama` backend in the table below are those of
    the prerelease of `ovos-openai-plugin`. In the stable release, the backend is
    `ovos-solver-openai-plugin`.

    The prerelease of `ovos-persona` reads `handlers`, and reads the `"solvers"` key if
    `handlers` is absent. It raises `ValueError` if it finds neither. The stable release reads
    only `solvers`, and uses `ovos-solver-failure-plugin` if that key is absent.

This manual only covers plugins backed by an OpenVoiceOS-org repository:

| Persona ID | Backend | Package |
|---|---|---|
| `Remote Llama` | `ovos-chat-openai-plugin` | [`ovos-openai-plugin`](https://github.com/OpenVoiceOS/ovos-openai-plugin) |
| `WikiHow` | WikiHow solver | [`ovos-skill-wikihow`](https://github.com/OpenVoiceOS/ovos-skill-wikihow) |

`ovos-persona` installs `ovos-openai-plugin`, so `Remote Llama` loads on each install. A question
that this persona answers goes to the public demo server `https://llama.smartgic.io/v1`. It can
be the default persona when `default_persona` is not set. To stop it from loading, add
`Remote Llama` to `persona_blacklist`, or set `ignore_plugin_personas` to `true`.

### Persona with session memory

Pair any chat engine with an `opm.agents.memory` plugin to persist per-session conversation
history across turns.

!!! warning "Alpha channel only"
    The stable `ovos-persona` does not read `memory_module`. Install the prerelease packages:

    ```bash
    pip install -U --pre ovos-persona ovos-memory-plugins
    ```

The long-term memory plugin comes from
[`ovos-memory-plugins`](https://github.com/OpenVoiceOS/ovos-memory-plugins). If the plugin is not
installed, the persona loads with no memory and logs a warning.

```json
{
  "name": "Assistant with Memory",
  "memory_module": "ovos-memory-plugin-longterm",
  "handlers": ["ovos-chat-openai-plugin"],
  "ovos-chat-openai-plugin": {
    "api_url": "https://api.openai.com/v1",
    "key": "sk-...",
    "model": "gpt-4o-mini",
    "system_prompt": "You are a helpful assistant.",
    "allow_system_prompts": true
  },
  "ovos-memory-plugin-longterm": {
    "api_url": "http://localhost:8000/v1",
    "summarize_every": 6,
    "recent_window": 4
  }
}

```

The memory plugin gives the summary to the chat engine as a system message, so set
`allow_system_prompts` to `true`. The `api_url` of the memory block is the endpoint that writes
the summaries. It must be an OpenAI-compatible endpoint that needs no API key, because the plugin
sends none.

The `memory_module` key names an `opm.agents.memory` plugin. The default when omitted is
`"ovos-agents-short-term-memory-plugin"`, `BasicShortTermMemory` from `ovos-persona`. For the
other backends, see [Persona Memory](persona-memory.md#backends).

### Non-LLM personas

A persona does not need an LLM. A handler can be one of these `opm.agents.*` engines: a chat
engine, a multimodal chat engine, a retrieval engine, a document indexer or a QA indexer. A
deprecated question solver or chat solver also works.
[`get_utterance_handler_plugins()`](https://github.com/OpenVoiceOS/ovos-persona/blob/dev/ovos_persona/solvers.py)
collects these plugins.

This persona uses no LLM, but it is not offline. The Wikipedia, DuckDuckGo and Wolfram Alpha
handlers send the question to those online services.

```json
{
  "name": "OldSchoolBot",
  "handlers": [
    "ovos-wikipedia-plugin",
    "ovos-ddg-plugin",
    "ovos-wolfram-alpha-plugin",
    "ovos-wordnet-plugin",
    "ovos-solver-failure-plugin"
  ],
  "ovos-wolfram-alpha-plugin": {"appid": "Y7353-XXX"}
}

```

Each name in `handlers` must be installed. If one is missing, the persona does not load, and the
log shows `Failed to load`. Install the plugins of this example.

!!! warning "Alpha channel only"
    A persona loads retrieval engines only with the prerelease of `ovos-persona`. The Wikipedia,
    DuckDuckGo and Wolfram Alpha plugins have only prereleases:

    ```bash
    pip install -U --pre ovos-persona ovos-wikipedia-plugin ovos-ddg-plugin ovos-wolfram-alpha-plugin ovos-wordnet-plugin
    ```

`ovos-persona` installs
[`ovos-solver-failure-plugin`](https://github.com/OpenVoiceOS/ovos-solver-failure-plugin). It is a
terminal handler that always answers with an error dialog, so the persona never goes silent.

For a persona that answers on the device, list only handlers that work there, for example
`ovos-wordnet-plugin` and `ovos-solver-failure-plugin`. `ovos-wordnet-plugin` downloads its
lexicon the first time it needs it. For a language without native definitions, it translates
English definitions with the configured translation plugin, which can be an online service.

---

## PersonaService — Pipeline Plugin

`PersonaService` (`ovos_persona.PersonaService`) is the runtime component. It registers as an
`opm.pipeline` plugin and integrates directly with the OVOS intent pipeline.

Entry point: `opm.pipeline = ovos-persona-pipeline-plugin`

```mermaid
flowchart TD
    U[Utterance] --> PS[PersonaService]
    PS -->|"match_high:<br/>release/summon/<br/>list/check/ask"| MI[Persona command?]
    MI -->|yes| R1[Handle command]
    MI -->|no,<br/>persona active| AP[Active persona]
    PS -->|"match_low:<br/>persona active"| AP
    PS -->|"match_medium:<br/>keyword fallback"| MM[Release/summon/ask<br/>keyword match]
    MM -->|matched| R1
    PS -->|"match_low: no active persona,<br/>handle_fallback"| DP[default_persona]
    AP --> H1[handlers, in order]
    DP --> H1
    H1 -->|first non-empty<br/>response| A[Answer]
```

*Diagram:* The flow starts at the utterance. A persona command is handled directly. Other utterances go to the handlers of the active persona, or to those of the default persona.

### Pipeline placement

A `pipeline` list in your file replaces the default list. Keep the default stages and add the
persona stages:

```json
{
  "intents": {
    "pipeline": [
      "ovos-stop-pipeline-plugin-high",
      "ovos-converse-pipeline-plugin",
      "ovos-ocp-pipeline-plugin-high",
      "ovos-padatious-pipeline-plugin-high",
      "ovos-adapt-pipeline-plugin-high",
      "ovos-m2v-pipeline-high",
      "ovos-persona-pipeline-plugin-high",
      "ovos-ocp-pipeline-plugin-medium",
      "ovos-fallback-pipeline-plugin-high",
      "ovos-stop-pipeline-plugin-medium",
      "ovos-padatious-pipeline-plugin-medium",
      "ovos-adapt-pipeline-plugin-medium",
      "ovos-fallback-pipeline-plugin-medium",
      "ovos-persona-pipeline-plugin-low",
      "ovos-fallback-pipeline-plugin-low"
    ]
  }
}

```

### Confidence levels

| Level | Method | Behavior |
|---|---|---|
| High | `match_high()` | Matches persona management intents (summon, release, list, check, ask). If a persona is active and no management intent matched, delegates to `match_low()`. |
| Medium | `match_medium()` | Keyword fallback for release, and for summon/ask when padatious confidence was too low. |
| Low | `match_low()` | Runs the keyword match first. Then it sends the utterance to the active persona. If no persona is active and `handle_fallback` is `true`, the default persona gets it. That is `default_persona`, or the first loaded persona if the key is not set. |

### Configuration

Put the keys in the `intents.persona` section of `mycroft.conf`. The service reads the `intents.ovos-persona-pipeline-plugin` section first, and it reads `intents.persona` only when that section is absent or empty. Use one of the two sections, not both:

```json
{
  "intents": {
    "persona": {
      "handle_fallback": true,
      "default_persona": "My Assistant"
    }
  }
}

```

| Key | Default | Description |
|---|---|---|
| `personas_path` | XDG config folder `ovos_persona/` (usually `~/.config/ovos_persona`) | Directory for user JSON persona files. Write the full path: `~` does not expand ([ovos-persona#270](https://github.com/OpenVoiceOS/ovos-persona/issues/270)) |
| `default_persona` | first loaded | Persona used when `handle_fallback` is active |
| `handle_fallback` | `false` | Route all unhandled utterances to `default_persona` |
| `persona_blacklist` | `[]` | Personas to skip: the file name without `.json` for a user file, the entry point name for a plugin persona |
| `ignore_plugin_personas` | `false` | Skip OPM-registered plugin personas |
| `min_intent_confidence` | `0.6` | Minimum padatious confidence for persona intents |
| `intent_cache` | XDG data folder `mycroft/intent_cache/` | Cache directory for the Padatious persona intents |

(`memory_module` is **not** a PersonaService key. It is a **per-persona** JSON key set inside each persona file. See above.)

### Voice intents

| Intent | Example utterances |
|---|---|
| Summon | "Connect me to Claude", "Let me chat with My Assistant" |
| Ask | "Ask Claude what the meaning of life is" |
| List | "What personas are available?" |
| Check | "Who am I talking to right now?" |
| Release | "Stop the interaction", "Go dormant" |

The persona plugin matches these commands itself. Summon, ask, list, and check use its `.intent` files in its own Padatious container (Padacioso if Padatious is not installed). For `ca-ES` and `gl-ES`, only list and check use that container, and the second keyword matcher below handles summon and ask. Release is a keyword match on `Release.voc`, and it works only while a persona is active. A second keyword matcher catches summon and ask sentences that name a loaded persona and that the intent files miss. While a persona is active, the plugin also catches every other utterance that reaches it.

---

## Persona Loading

`PersonaService.load_personas()` loads from two sources:

1. **User JSON files** in `~/.config/ovos_persona/`: each `.json` file becomes a `Persona`. The
   `"name"` field inside the JSON overrides the filename.

2. **OPM plugin personas**: packages that register via the `opm.plugin.persona` entry point
   group (unless `ignore_plugin_personas: true`).

A user persona has precedence: a plugin persona with the same name as a loaded file is skipped,
and the log records it. `persona_blacklist` applies to both sources. For a user file, it compares
the file name without `.json`, not the `name` field
([ovos-persona#271](https://github.com/OpenVoiceOS/ovos-persona/issues/271)). For a plugin
persona, it compares the entry point name.

The service reads the persona files when it starts. Restart `ovos-core` after you add or change a
file.

---

## ovos-core as a Chat Engine

`ovos-messagebus-chat-plugin` (entry point `ovos-messagebus`, class `OVOSMessagebusChatAgent`,
group `opm.agents.chat`) exposes a running `ovos-core` instance as a persona handler. This
enables OVOS to act as an agent inside another system, for example a Docker network or a
[HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) server, without exposing the [messagebus](bus-service.md) directly.

```json
{
  "name": "Open Voice OS",
  "handlers": ["ovos-messagebus", "ovos-solver-failure-plugin"],
  "ovos-messagebus": {
    "autoconnect": true,
    "host": "127.0.0.1",
    "port": 8181,
    "timeout": 30,
    "source_name": "messagebus_chat_agent"
  }
}

```

Set `autoconnect` to `true` in a persona file. Its default is `false`. With `false`, the engine has no messagebus connection, so each turn fails and the persona tries the next handler. `host` (default `127.0.0.1`) and `port` (default `8181`) name the messagebus of the target `ovos-core`.

`timeout` (default `30`) is a number of seconds. The engine stops the wait when no `speak` message and no end of the utterance (`ovos.utterance.handled`) arrive in that time. A `speak` message extends the wait, so a skill that emits several `speak` messages in a row does not time out early. The persona pipeline streams the answer. In a streamed answer, the engine waits for the end of the utterance after the first `speak`, and `timeout` does not limit that wait. Without streaming, each `timeout` period that gets a `speak` is followed by one more period. `source_name` (default `messagebus_chat_agent`) is written to `context.source` on every bus message the engine sends, so routing rules on the target `ovos-core` can identify — and exclude — traffic that originated from this engine.

To use this engine, install
[`ovos-messagebus-chat-plugin`](https://github.com/OpenVoiceOS/ovos-messagebus-chat-plugin) and
name the `ovos-messagebus` chat engine in the persona.

!!! warning "Alpha channel only"
    `ovos-messagebus-chat-plugin` has only prereleases:

    ```bash
    pip install -U --pre ovos-persona ovos-messagebus-chat-plugin
    ```

**Note:** routing OVOS back through itself creates an infinite loop if this engine is used inside
a persona that is *already* loaded by the same running `ovos-core`. It is intended for
cross-instance bridging, not local routing. Use `source_name` to detect or filter such loops on
the receiving side. For secure remote access see [HiveMind Agents](hivemind-agents.md).

OVOS keeps no state for a named session. For `get_response`, common query follow-ups and context,
the engine stores the session of each chat. It sends that session with the next turn of the same
`session_id`. This needs `ovos-messagebus-chat-plugin` 0.1.4a1 or later. The engine keeps up to
`max_sessions` chats (default `256`) and first drops the one that was not used for the longest time. The `default`
session belongs to OVOS. A [memory plugin](persona-memory.md) on top of this engine only affects
the LLM-facing `messages` list. It does not drive OVOS-side skill or session continuity.

---

---
**Read next:** [Agent Engine Types](agent-plugins.md)
**Related:** [Persona Memory](persona-memory.md) · [Persona Server](persona-server.md) · [Choosing Plugins](choosing-plugins.md#ai-agents-llm-chat-backends) · [Persona Pipeline](persona-pipeline.md) · [Personas and Memory](personas-and-memory.md)

**How-to:** [Make a persona remember](persona-remember.md) · [Memory for each person](persona-family-memory.md) · [A persona per device](persona-per-device.md) · [Several personas on one server](persona-several-on-one-server.md) · [Answer from your documents](persona-local-documents.md) · [Move from solver plugins](persona-solver-migration.md)
