# Persona Pipeline

<!-- agent-hint
covers: the persona pipeline stages, their mycroft.conf section, persona JSON handlers, persona voice commands and bus messages
source: OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-persona:ovos_persona/solvers.py, OpenVoiceOS/ovos-persona:ovos_persona/memory.py, OpenVoiceOS/ovos-persona:ovos_persona/locale/en-US/Release.voc, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-core:ovos_core/intent_services/stop_service.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/chat.py, OpenVoiceOS/architecture:persona.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: personas.md
-->

!!! info "Maturity — Stable ⬤⬤⬤⬤◯"
    Established and production-ready, actively maintained. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    A "persona" is a configurable AI character, often powered by a chatbot-style language model, that the assistant can hand your request to. This pipeline decides when to let that persona answer you instead of the usual command-matching skills, which is useful for open-ended chat or questions that no specific skill covers. You can set it to handle everything, or only step in when nothing else fits. See the [Glossary](glossary.md) for terms, or [Solver/Agent plugins](agent-plugins.md) for the components a persona uses to come up with answers.

Not in the default pipeline. Add its stage IDs to `intents.pipeline` explicitly to use it.

!!! warning "Alpha channel only"
    This page describes the prerelease of `ovos-persona`. The stable release does not have the `persona_id` session field, the `ovos.persona.*` bus messages or `memory_module`. It keeps one active persona for all sessions. It records `recognizer_loop:utterance` and `speak` as conversation history. To install the prerelease:

    ```bash
    pip install -U --pre -U ovos-persona ovos-openai-plugin
    ```

The sections below are for people who deploy or customize OVOS.

??? info "📐 Formal specification"
    The persona plugin is specified by **[OVOS-PERSONA-1 — Persona Pipeline Plugin](https://github.com/OpenVoiceOS/architecture/blob/dev/persona.md)**, built on **[OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**. See the [spec index](architecture-specs.md).

The **`ovos-persona-pipeline-plugin`** provides a dynamic way to integrate persona-based conversational behavior into the OVOS pipeline system. It allows you to route user utterances to AI personas instead of skill matchers, depending on context and configuration.

!!! note "How the spec frames it"
    A persona is a **complete conversational agent** that, when active, claims *every* utterance reaching its pipeline stage (PERSONA-1 §2). The active persona is held in one session field, **`session.persona_id`** (PERSONA-1 §3). Absent means no-persona mode (deterministic skills only); set means that persona's plugin catches everything that reaches it. The specification says that a persona plugin is a self-matching pipeline plugin (PIPELINE-1 §7.0): its `Match.skill_id` equals its own `pipeline_id`. `ovos-persona` sets `persona.openvoiceos` instead ([ovos-persona#275](https://github.com/OpenVoiceOS/ovos-persona/issues/275)).

    **Summon** sets `persona_id` (via `Match.updated_session`, a client, or a session sync). **Dismiss** clears it. To dismiss a persona, say a release phrase, for example "deactivate the chatbot" (see [Stop Conversation](#stop-conversation)). A stop from the stop pipeline does not clear `persona_id`. It only ends an answer that is in progress ([ovos-persona#286](https://github.com/OpenVoiceOS/ovos-persona/issues/286)). After a voice summon, a client that removes `persona_id` does not dismiss the persona ([ovos-persona#290](https://github.com/OpenVoiceOS/ovos-persona/issues/290)).

    The "full control / hybrid / fallback" strategies below are different positions for the `persona` stage (route 2, active-persona catch-all) and an optional `persona_fallback` stage (route 3) in `session.pipeline` (PERSONA-1 §10). In `mycroft.conf`, the `persona` stage is `ovos-persona-pipeline-plugin-high`. The `persona_fallback` stage is `ovos-persona-pipeline-plugin-low`.

---

## Overview

The `persona-pipeline` is a plugin for the OVOS pipeline architecture, shipped in the separate **`ovos-persona`** package (not part of `ovos-core`). It dynamically delegates user utterances to a configured **Persona**. The persona attempts to resolve the intent using a sequence of **[Solver](agent-plugins.md) Plugins** (e.g., LLMs, search tools, knowledge bases).

You can configure it to:

- Intercept all utterances and give full control to the persona.


- Fall back to the persona only if skills don't match.


- Operate based on confidence tiers (high/medium/low).

---

## Plugin Structure

Persona ships as the external `ovos-persona` package, which registers a single `opm.pipeline` entry point:

```ini
[project.entry-points."opm.pipeline"]
ovos-persona-pipeline-plugin = "ovos_persona:PersonaService"
```

`PersonaService` is a `ConfidenceMatcherPipeline` (and an `OVOSAbstractApplication`), so the single base ID auto-expands into three confidence-tier matchers you can place in the pipeline:

| Matcher ID                             | Tier   | Usage                            |
|----------------------------------------|--------|----------------------------------|
| `ovos-persona-pipeline-plugin-high`    | high   | Active persona interactions and persona-control intents |
| `ovos-persona-pipeline-plugin-medium`  | medium | Keyword-gated persona queries |
| `ovos-persona-pipeline-plugin-low`     | low    | [Fallback](fallback-pipeline.md) persona handling |

Insert the tier IDs you need into your `mycroft.conf` under the `intents.pipeline` key to activate persona handling at the appropriate stage.

---

## Configuration

```jsonc
{
  "intents": {
    "ovos-persona-pipeline-plugin": {
      "handle_fallback": true,
      "default_persona": "Remote Llama",
      "min_intent_confidence": 0.6
    },
    "pipeline": [
      // depending on strategy, insert the persona stage(s) here, see below
    ]
  }
}
```

### `ovos-persona-pipeline-plugin` section options:

| Key                      | Description                                                                 |
|--------------------------|-----------------------------------------------------------------------------|
| `handle_fallback`        | When `true`, the low tier routes utterances to the default persona if no persona is active (default `false`) |
| `default_persona`        | Persona for the low tier when `handle_fallback` is `true`, and for a `persona:query` with no named or active persona. When unset, the first loaded persona. It does not activate a persona, and the high and medium tiers do not use it |
| `min_intent_confidence`  | Confidence floor for the high-tier persona-control intents (summon/list/active/ask; default `0.6`) |
| `personas_path`          | Directory to load persona JSON files from (defaults to the XDG persona dir). Write the full path, for example `/home/ovos/.config/ovos_persona`. The service does not expand `~` ([ovos-persona#270](https://github.com/OpenVoiceOS/ovos-persona/issues/270)) |
| `persona_blacklist`      | Personas to exclude. For a JSON file, give the file name without `.json`, not the `name` field ([ovos-persona#271](https://github.com/OpenVoiceOS/ovos-persona/issues/271)). For a plugin persona, give the entry point name |
| `ignore_plugin_personas` | When `true`, skip personas provided by installed plugins                     |
| `intent_cache`           | Cache directory for the persona-control intent matcher (defaults to `intent_cache/` under the XDG data dir) |

> Conversation memory is configured **per persona**, not in this pipeline section. The `memory_module` key of the persona JSON names the memory plugin. The options of that plugin go in a block of the persona JSON with the plugin name, for example `"ovos-agents-short-term-memory-plugin": {"max_history": 10}`. For this default plugin, `max_history` counts messages, two for each exchange (default `5`). See [Persona Memory](persona-memory.md).

---

## Pipeline Strategies

```mermaid
flowchart TD
    U[Utterance] --> P1{"Strategy?"}
    P1 -- "Full Control" --> PA["ovos-persona-pipeline-plugin-high\n(after stop, before skills)"]
    P1 -- "Hybrid" --> SK["Padatious/Adapt high\n(skills first)"]
    SK -- no match --> PB["ovos-persona-pipeline-plugin-high\n(summoned persona)"]
    PB -- no active persona --> FB
    P1 -- "Fallback Only" --> FB["ovos-fallback-pipeline-plugin-medium"]
    FB -- no match --> PC["ovos-persona-pipeline-plugin-low\n(default_persona)"]
```

*Diagram: an utterance's route depends on the chosen strategy. Full Control puts an active persona before the skills. Hybrid tries the skills first, then the persona. Fallback Only tries the fallback pipeline before the default persona.*

### 1. **Full Control (Persona-First)**

In this mode, an **active persona overrides** all skills. Before you summon a persona, `ovos-persona-pipeline-plugin-high` claims only persona commands, so skills work as usual. `default_persona` has no effect on this tier. After a summon (for example, "connect me to Remote Llama"), the persona handles every utterance that reaches it until you release it.

```jsonc
{
  "pipeline": [
    "ovos-stop-pipeline-plugin-high",
    "ovos-persona-pipeline-plugin-high",
    "ovos-converse-pipeline-plugin",
    "ovos-padatious-pipeline-plugin-high",
    "ovos-adapt-pipeline-plugin-high"
    // ...remaining stages as needed
  ]
}
```

Keep the stop stage first. Then a bare "stop" still stops what runs while a persona is active. It does not release the persona.

- Best for immersive chatbot experiences


- While a persona is active, skills like music, alarms, and weather do not trigger

---

### 2. **Hybrid Mode (Skills First)**

Only unmatched or low-confidence utterances are routed to the persona. The `ovos-persona-pipeline-plugin-high` stage serves a persona that is already summoned. The `ovos-persona-pipeline-plugin-low` stage sends unmatched utterances to the default persona when `handle_fallback` is `true`.

```jsonc
{
  "pipeline": [
    "ovos-stop-pipeline-plugin-high",
    "ovos-converse-pipeline-plugin",
    "ovos-padatious-pipeline-plugin-high",
    "ovos-adapt-pipeline-plugin-high",
    "ovos-persona-pipeline-plugin-high",
    "ovos-fallback-pipeline-plugin-medium",
    "ovos-persona-pipeline-plugin-low"
    // ...remaining stages as needed
  ]
}
```

!!! example "A complete, copy-pasteable `mycroft.conf` for Hybrid Mode"
    !!! warning "Alpha channel only"
        This is the default pipeline of the `ovos-config` prerelease with two added entries. The default pipeline of the stable `ovos-config` does not have `ovos-padatious-pipeline-plugin-medium`.

    If you changed your pipeline, add only the two persona entries to it.

    ```jsonc
    {
      "intents": {
        "ovos-persona-pipeline-plugin": {
          "handle_fallback": true,
          "default_persona": "Remote Llama"
        },
        "pipeline": [
          "ovos-stop-pipeline-plugin-high",
          "ovos-converse-pipeline-plugin",
          "ovos-ocp-pipeline-plugin-high",
          "ovos-padatious-pipeline-plugin-high",
          "ovos-adapt-pipeline-plugin-high",
          "ovos-persona-pipeline-plugin-high",
          "ovos-m2v-pipeline-high",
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

    With `handle_fallback: true`, the persona low tier claims every utterance that reaches it, if the default persona is loaded. The stages after it then do not run.

- Preserves traditional voice assistant behavior


- Persona fills in where skills fall short

---

### 3. **Fallback Mode Only**

Even when no persona is active, this mode allows the pipeline to fall back to a **default persona** for unmatched utterances. This mode needs `"handle_fallback": true` in the `ovos-persona-pipeline-plugin` section.

```jsonc
{
  "pipeline": [
    // ...earlier stages as needed
    "ovos-fallback-pipeline-plugin-medium",
    "ovos-persona-pipeline-plugin-low",
    "ovos-fallback-pipeline-plugin-low"
  ]
}
```

- Replaces [`skill-ovos-fallback-chatgpt`](https://github.com/OpenVoiceOS/ovos-skill-fallback-chatgpt)


- Fallbacks to a default persona response for a consistent assistant feel

---

## Persona Resolution Flow

1. **[Utterance](life-of-an-utterance.md) Received**


2. Pipeline matchers are checked in order.


3. If `persona-pipeline` is reached:


    - If a persona is **active**, send utterance to that persona.


    - If no persona is active and `handle_fallback` is enabled, the low tier uses the **default_persona**.


4. The persona delegates to its configured **handlers** (solver plugins) until one returns a response.


5. The pipeline returns the matched response back to the user.

---

## Persona Configuration

Personas are loaded from the XDG persona config directory (typically `~/.config/ovos_persona/`, overridable via the `personas_path` config key). Each `*.json` file in that directory defines one persona (its name is the `"name"` field, or the filename without `.json`). Plugin-provided personas are also discovered unless `ignore_plugin_personas` is set.

### Example:

!!! warning "Alpha channel only"
    The `handlers` key and the `ovos-chat-openai-plugin` engine of [ovos-openai-plugin](https://github.com/OpenVoiceOS/ovos-openai-plugin) need the prerelease:

    ```bash
    pip install -U --pre -U ovos-persona ovos-openai-plugin
    ```

    The stable `ovos-persona` reads only the `solvers` key.

```json
{
  "name": "Remote Llama",
  "handlers": [
    "ovos-chat-openai-plugin",
    "ovos-solver-failure-plugin"
  ],
  "ovos-chat-openai-plugin": {
    "api_url": "https://llama.smartgic.io/v1",
    "key": "sk-xxx",
    "model": "llama3.1:8b",
    "system_prompt": "You are a friendly and concise assistant."
  }
}

```

Each persona defines a `handlers` list (the key `solvers` is an alias for it).

- Handlers are attempted **in order**.


- The first handler to return a valid result ends the search.


- Include a `"ovos-solver-failure-plugin"` ([ovos-solver-failure-plugin](https://github.com/OpenVoiceOS/ovos-solver-failure-plugin)) as a final fallback for graceful error handling. It always answers with a fixed no-answer line from its `no_brain.dialog`, so the persona never goes silent.


- Install every handler in the list. A persona with a handler that is not installed does not load, and the log shows `Failed to load`.

---

## Persona Intents

`"ovos-persona-pipeline-plugin-high"` supports a set of core voice intents to manage persona interactions.

These intents control the Persona Service directly, without extra setup. The backing intent/vocab files are `list_personas.intent`, `active_persona.intent`, `summon.intent` (activate), `ask.intent` (single-shot), and `Release.voc` (stop). Each intent file maps to a bus event:

| File | Bus event |
|---|---|
| `summon.intent` | `persona:summon` |
| `ask.intent` | `persona:query` |
| `list_personas.intent` | `persona:list` |
| `active_persona.intent` | `persona:check` |

In `ca-ES` and `gl-ES`, the service does not load `summon.intent` and `ask.intent`. In these languages, summon and single-shot questions work only through the keyword match of the medium and low tiers. That match needs the exact persona name in the utterance.

A spoken persona name is matched against the registered personas by exact case-insensitive name first, then by fuzzy string matching (`PARTIAL_TOKEN_SET_RATIO`, minimum score `0.7`), so close matches like "chat gpt" resolve to a persona named "ChatGPT".

### **List Personas**

**Example Utterances**:

- "What personas are available?"
- "Can you list the personas?"
- "What personas can I use?"

### **Check Active Persona**

**Example Utterances**:

- "Who am I talking to right now?"
- "Is there an active persona?"
- "Which persona is in use?"

### **Activate a Persona**

**Example Utterances**:

- "Connect me to {persona}"
- "Enable {persona}"
- "Start a conversation with {persona}"

### **Single-Shot Persona Questions**

Enables users to query a persona directly without entering an interactive session.

**Example Utterances**:

- "Ask {persona} what they think about {utterance}"
- "What does {persona} say about {utterance}?"
- "Query {persona} for insights on {utterance}"

### **Stop Conversation**

**Example Utterances**:

- "Stop the interaction"
- "Deactivate the chatbot"
- "Shut up"

Releasing a persona (via the `Release.voc` keyword match) ends the active session. The service clears the session's persona and emits `ovos.persona.dismissed`, so later utterances flow back through the normal pipeline. To end an in-flight streaming answer, use stop. Persona uses `skill_id` `persona.openvoiceos`.

The release check matches a phrase anywhere in the utterance, before the persona answers. In English, an utterance that contains `stop`, `halt`, `remove`, `release`, `terminate`, `bye`, `turn off` or `switch off` releases an active persona. For example, "how do I turn off the water" releases it. A stop stage before the persona stage takes a bare "stop" first. The full list of phrases is in [Release.voc](https://github.com/OpenVoiceOS/ovos-persona/blob/dev/ovos_persona/locale/en-US/Release.voc).

---

## Bus Events

The Persona Service listens for these bus events:

| Event | Purpose |
|---|---|
| `persona:query` | Ask the active (or a named) persona a single-shot question |
| `persona:summon` | Activate a persona for the session |
| `persona:list` | List available personas |
| `persona:check` | Report which persona is active |
| `persona:release` | Deactivate the active persona |
| `ovos.persona.query` → `ovos.persona.answer` | Out-of-band Q&A to a **named** persona (OVOS-PERSONA-1 §8.5). Bypasses the pipeline and never changes `session.persona_id`. The persona reads the memory of the caller's session and does not record the exchange |
| `ovos.persona.list` → `ovos.persona.list.response` | Out-of-band persona discovery (§8.7) |

The out-of-band messages and the two broadcasts of the service carry these keys:

| Message | Payload |
|---|---|
| `ovos.persona.query` | `persona_id`, `utterance` |
| `ovos.persona.answer` | `persona_id`, `utterance`, `response` (`null` when the persona is unknown or gives no answer) |
| `ovos.persona.list.response` | `pipeline_id` (`persona.openvoiceos`), `personas`: a list of `{persona_id, name}` |
| `ovos.persona.activated` | `persona_id`, `session_id`. The service sends it after a summon |
| `ovos.persona.dismissed` | `persona_id`, `session_id`. The service sends it after a release |

The service records each exchange that it answers for `persona:query`, in the memory of the persona that answered. It does not listen to `recognizer_loop:utterance` or `speak`.

Responses use these dialog keys: `activated_persona`, `release_persona`, `active_persona`, `no_active_persona`, `unknown_persona`, `no_personas`, `list_personas`, `persona_error`.

---

*Source code: [OpenVoiceOS/ovos-persona](https://github.com/OpenVoiceOS/ovos-persona).*

---
**Read next:** [Transformers Overview](transformer-plugins.md)
**Related:** [Personas & PersonaService](personas.md) · [Persona Memory](persona-memory.md) · [Use a Persona per Device](persona-per-device.md) · [Building Your Pipeline](building-your-pipeline.md) · [Persona Server](persona-server.md) · [Agent / Solver Plugins](agent-plugins.md) · [Common Query Pipeline](cq-pipeline.md)
