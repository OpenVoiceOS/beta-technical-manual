# Agents Overview

<!-- agent-hint
covers: reading order of the Agents tab
source: OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-persona:ovos_persona/solvers.py, OpenVoiceOS/ovos-persona:ovos_persona/memory.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/agents.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: personas.md
-->

!!! abstract "In a nutshell"
    This tab covers adding conversational AI or LLM-backed behavior to OVOS through personas, instead of (or alongside) fixed skills. It walks from the persona concept through engine choice, memory, tools, and the LLM backends a persona can run on. For a fixed, deterministic skill instead, see the Skills tab.

This tab is for anyone adding conversational AI or LLM-backed behavior to OVOS, instead of (or alongside) fixed skills.

## Start here

1. [Personas & PersonaService](personas.md): the entry concept, a persona is a configured AI agent OVOS can talk to.
2. [Agent Engine Types](agent-plugins.md): the different kinds of agent engine. A persona can run on only some of them.
3. [Choosing an engine](agent-plugins.md#agent-engine-types): specialized agent engines beyond the basics.
4. [Building Agent Plugins](building-agent-plugins.md): write your own engine when the built-in ones don't fit.
5. [Agent Plugins Reference](agent-plugins-reference.md): the repository of each plugin in the agent plugin catalog, with its config keys or a link to the page that has them.
6. [Agent Plugin Walkthroughs](agent-plugin-walkthroughs.md): two worked examples, and the migration from solver plugins.

!!! warning "Alpha channel only"
    The `handlers` list of a persona takes chat, multimodal chat and retrieval engines. It also takes the deprecated question and chat solvers. It does not take the other kinds, such as a reranker or a summarizer. The stable release of `ovos-persona` reads only the `solvers` key, which takes solver plugins.

## Personas

In OVOS, a persona remembers the conversation of each session by default. The pages below cover persona memory. They also show how to run a persona as an HTTP service that other clients can reach.

!!! warning "Alpha channel only"
    A memory plugin controls what the persona keeps, and the pages below show how to change it. The stable `ovos-persona` has no memory plugins: `pip install -U --pre ovos-persona`.

- [Persona Memory](persona-memory.md): the memory plugins and their settings
- [Persona Server](persona-server.md): hosting personas as a standalone service
- [Personas and Memory](personas-and-memory.md): task pages with exact steps for persona memory and for several personas on one server
- [Persona Pipeline](persona-pipeline.md): when OVOS gives an utterance to a persona instead of a skill

## Loops, tools, interoperability

Once a persona can talk, it can also act. This group covers how an agent plans over multiple steps, how it calls out to tools, and how it reaches (or is reached by) agents and tools outside OVOS. Start with the loop architectures page.

- [Agentic Loop Architectures](agentic-loop.md): how an agent plans and acts over multiple steps.
- [Agent Tool Plugins](tool-plugins.md): giving an agent actions it can call.
- [AI Agents: MCP, UTCP and A2A](ai-agents.md): connecting to tools and agents outside OVOS, one task for each page.

## LLM Backends

A persona can run its language model on a hosted or self-hosted OpenAI-style API. The same LLM backend can also run as a pipeline transformer, without a persona.

!!! warning "Alpha channel only"
    A persona can also run its language model on a local GGUF model, and the GGUF plugin has a pipeline transformer too. This plugin has no stable release: `pip install -U --pre ovos-gguf-plugin ovos-persona`.

- [OpenAI-compatible](openai-plugin.md): hosted or self-hosted OpenAI-style APIs.
- [GGUF / Local LLM](gguf-plugin.md): running a model locally.
- [LLM Transformers](llm-transformers.md): using an LLM as a pipeline transformer rather than a persona.

Want a fixed, deterministic skill instead of an open-ended agent? That's the Skills tab. Deploying a persona remotely over HiveMind? See [Remote Agents with HiveMind](hivemind-agents.md) in the Production tab. The [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/) describes HiveMind itself.

---
**Read next:** [Personas & PersonaService](personas.md)
**Related:** [Skill Development Overview](skills-overview.md) · [Pipeline Overview & Reference](pipelines-overview.md) · [Production Overview](production-overview.md)
