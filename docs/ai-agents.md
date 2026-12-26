# AI Agents: MCP, UTCP and A2A
<!-- agent-hint
covers: The index of the AI agent tasks over MCP, UTCP and A2A, the default server ports, and the security of the agent endpoints.
source: OpenVoiceOS/ovos-stt-server:ovos_stt_http_server/__main__.py, OpenVoiceOS/ovos-stt-server:ovos_stt_http_server/__init__.py, OpenVoiceOS/ovos-tts-server:ovos_tts_server/__main__.py, OpenVoiceOS/ovos-tts-server:ovos_tts_server/__init__.py, OpenVoiceOS/ovos-translate-server:ovos_translate_server/__main__.py, OpenVoiceOS/ovos-translate-server:ovos_translate_server/__init__.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/__main__.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/__init__.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/utcp.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/a2a.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: persona-server.md
-->

!!! abstract "In a nutshell"
    OpenVoiceOS (OVOS) can give its speech, translation and reasoning abilities to outside AI agents, and it can use tools and agents that live outside OVOS. Three open protocols make this work: MCP, UTCP and A2A. Each page in this section is one task that you can do, with the exact steps and the real output.

## What you can do

| What you can do | Task | Component | Component docs |
|---|---|---|---|
| Transcribe speech from Claude Code, Claude Desktop, opencode, Mistral Vibe or any MCP or UTCP agent | [Transcribe audio from an AI agent](ai-agent-transcribe.md) | `ovos-stt-server` | [AI agents: MCP and UTCP](https://github.com/OpenVoiceOS/ovos-stt-server/blob/dev/docs/ai-agents.md) |
| Make speech from an AI agent | [Let an AI agent speak](ai-agent-speak.md) | `ovos-tts-server` | [AI agent integration](https://github.com/OpenVoiceOS/ovos-tts-server#ai-agent-integration) |
| Translate text and detect its language from an AI agent | [Translate text from an AI agent](ai-agent-translate.md) | `ovos-translate-server` | [AI agent integration](https://github.com/OpenVoiceOS/ovos-translate-server#ai-agent-integration) |
| Let other agents talk to an OVOS persona | [Talk to an OVOS persona over A2A](ai-agent-a2a-server.md) | `ovos-persona-server` | [A2A endpoint](https://github.com/OpenVoiceOS/ovos-persona-server#a2a-endpoint) |
| Write a tool that every OVOS agent component can use | [Write a tool plugin](ai-agent-tool-plugin.md) | `ovos-plugin-manager` | [Agent tools](https://github.com/OpenVoiceOS/ovos-plugin-manager/blob/dev/docs/api/agent-tools.md) |
| Call the installed OVOS tool plugins from an AI agent | [Use persona tools over MCP and UTCP](ai-agent-persona-tools.md) | `ovos-persona-server` | [AI agent integration](https://github.com/OpenVoiceOS/ovos-persona-server#ai-agent-integration) |
| Share tools with every program on an OVOS device | [Share tools on the messagebus](ai-agent-bus-tools.md) | `ovos-PHAL-plugin-tools` | [Bus API reference](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-tools#bus-api-reference) |
| Give a persona tools from an MCP or UTCP server | [Give a persona MCP and UTCP tools](ai-agent-persona-uses-tools.md) | `ovos-agentic-loop`, `ovos-tool-adapters` | [Toolboxes](https://github.com/OpenVoiceOS/ovos-agentic-loop/blob/dev/docs/toolboxes.md), [MCP](https://github.com/OpenVoiceOS/ovos-tool-adapters/blob/dev/docs/mcp.md), [UTCP](https://github.com/OpenVoiceOS/ovos-tool-adapters/blob/dev/docs/utcp.md) |
| Let a persona answer through an agent on another server | [Answer through a remote A2A agent](ai-agent-a2a-solver.md) | `ovos-a2a-agent-plugin` | [Settings](https://github.com/OpenVoiceOS/ovos-a2a-agent-plugin#settings) |
| Connect HiveMind voice satellites to an A2A agent | [Connect a HiveMind satellite to an A2A agent](ai-agent-hivemind-a2a.md) | `hivemind-a2a-agent-plugin` | [Configuration](https://github.com/JarbasHiveMind/hivemind-a2a-agent-plugin/blob/dev/docs/configuration.md) |

For the setup of `hivemind-core`, satellites and permissions, see the [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/) and [Remote Agents with HiveMind](hivemind-agents.md).

## The three protocols

- **MCP** (Model Context Protocol) lets an AI assistant, such as Claude Code, Claude Desktop, opencode or Mistral Vibe, find and call the tools of a server.
- **UTCP** (Universal Tool Calling Protocol) gives an agent a JSON manual at `GET /utcp`. The manual tells the agent how to call the server's own HTTP endpoints, so no wrapper process is necessary.
- **A2A** (Agent-to-Agent) lets one agent give a full question to another agent and get the answer back.

| Protocol | How an agent finds the tools | How an agent calls a tool | What the server needs |
|---|---|---|---|
| UTCP | `GET /utcp` returns a UTCP 1.0 manual | The agent calls the HTTP endpoints that the manual names | Nothing. The endpoint is always on. |
| MCP | MCP `initialize` and `tools/list` at `/mcp` | MCP `tools/call` over Streamable HTTP | The `mcp` extra and the `--mcp` flag |
| A2A | `GET /a2a/.well-known/agent-card.json` | JSON-RPC 2.0 `SendMessage` | The `a2a` extra and the `--a2a-base-url` flag |

!!! warning "Alpha channel only"
    The packages `ovos-PHAL-plugin-tools`, `ovos-a2a-solver-plugin` (from the `ovos-a2a-agent-plugin` repository) and `hivemind-a2a-agent-plugin` have prerelease versions only. The stable releases of `ovos-stt-http-server`, `ovos-translate-server` and `ovos-persona-server` do not have these agent endpoints. To get the UTCP endpoint, install a prerelease with `pip install -U --pre <name>`. For MCP, add the extra: `pip install -U --pre "<name>[mcp]"`. For A2A, use `pip install -U --pre "ovos-persona-server[a2a]"`.

```mermaid
flowchart LR
    subgraph Outside OVOS
        Agent["AI agent<br/>Claude Code, Claude Desktop,<br/>opencode, Mistral Vibe,<br/>UTCP or A2A client"]
        ExtTools["MCP or UTCP server"]
        ExtA2A["A2A agent"]
    end
    subgraph OVOS
        STT[STT server]
        TTS[TTS server]
        TX[Translate server]
        PS[Persona server]
        Loop["Persona with an<br/>agentic loop"]
        Solver["Persona with<br/>ovos-a2a-solver"]
        HM["hivemind-core with<br/>hivemind-a2a-agent-plugin"]
    end
    Agent -->|"MCP, UTCP"| STT
    Agent -->|"MCP, UTCP"| TTS
    Agent -->|"MCP, UTCP"| TX
    Agent -->|"MCP, UTCP, A2A"| PS
    Loop -->|"MCP, UTCP"| ExtTools
    Solver -->|A2A| ExtA2A
    HM -->|A2A| ExtA2A
```

*Diagram:* On the left, outside agents call the four OVOS servers. On the right, three OVOS components call tools and agents outside OVOS.

## Default ports

| Server | Command | Default port |
|---|---|---|
| [STT](stt-server.md) | `ovos-stt-server` | `8080` |
| [TTS](tts-server.md) | `ovos-tts-server` | `9666` |
| [Translate](translate-server.md) | `ovos-translate-server` | `9686` |
| [Persona](persona-server.md) | `ovos-persona-server` | `8337` |

## Security

!!! danger "The agent endpoints have no authentication"
    `/mcp`, `/utcp`, `/tools/*` and `/a2a` accept every request. Any client that can reach the port can call every tool. By default, each of the four servers listens on `0.0.0.0`, which is every network interface. To accept connections from the same computer only, add `--host 127.0.0.1` to the server command. To serve other hosts, use a trusted network, or put a reverse proxy with authentication in front of the server.

---
**Read next:** [Transcribe audio from an AI agent](ai-agent-transcribe.md)
**Related:** [Agent Tool Plugins](tool-plugins.md) · [Agentic Loops](agentic-loop.md) · [Persona Server](persona-server.md)
