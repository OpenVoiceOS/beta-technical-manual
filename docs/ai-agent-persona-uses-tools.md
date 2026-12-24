# Give a Persona MCP and UTCP Tools (Agentic Loop and Tool Adapters)

<!-- agent-hint
covers: tools from an MCP server or a UTCP manual for an OVOS persona, with ovos-agentic-loop and ovos-tool-adapters
source: OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/base.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/native_toolcall.py, OpenVoiceOS/ovos-tool-adapters:ovos_tool_adapters/mcp.py, OpenVoiceOS/ovos-tool-adapters:ovos_tool_adapters/utcp.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/__init__.py, OpenVoiceOS/ovos-translate-server:ovos_translate_server/utcp.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: agentic-loop.md
-->

Give an OVOS persona tools from an MCP server or a UTCP manual, so that its language model can call them while it answers. Use this setup when an OVOS persona with a language model must use tools that another server offers, such as the [translate server](ai-agent-translate.md) or any third-party MCP server.

## What you get

- [`ovos-agentic-loop`](https://github.com/OpenVoiceOS/ovos-agentic-loop) runs the reasoning loop. Its `brain` is the language model, and its `toolboxes` are the tools.
- [`ovos-tool-adapters`](https://github.com/OpenVoiceOS/ovos-tool-adapters) turns a server into a toolbox: `ovos-mcp-toolbox` for an MCP server, and `ovos-utcp-toolbox` for a UTCP manual.
- [`ovos-persona-server`](https://github.com/OpenVoiceOS/ovos-persona-server) serves the [persona](personas.md) over HTTP. See [Persona Server](persona-server.md).
- [`ovos-openai-plugin`](https://github.com/OpenVoiceOS/ovos-openai-plugin) connects the loop to the language model. See [OpenAI plugin](openai-plugin.md).

## Before you start

You need:

- A language model with an OpenAI-compatible API that can call tools. A small local model is enough. For example, `llama-server -m Qwen3-0.6B-Q4_K_M.gguf --jinja --port 8081` from [llama.cpp](https://github.com/ggml-org/llama.cpp) serves one at `http://localhost:8081/v1`.
- A tool server. The steps below use the translate server from [Translate text from an AI agent](ai-agent-translate.md), started with `--mcp` on port `9686`.

!!! warning "Alpha channel only"
    The loop and the adapters install from the prerelease channel:

    ```bash
    pip install -U --pre ovos-persona-server ovos-agentic-loop "ovos-tool-adapters[mcp,utcp]" ovos-openai-plugin
    ```

## Use tools from an MCP server

1. Write the persona file `translator.json`. The settings of each toolbox go **inside** the section of the loop, beside `toolboxes`:

    ```json
    {
      "name": "translator",
      "description": "Answers with tools from the OVOS translate server",
      "handlers": ["ovos-native-toolcall-loop"],
      "ovos-native-toolcall-loop": {
        "brain": "ovos-chat-openai-plugin",
        "ovos-chat-openai-plugin": {
          "api_url": "http://localhost:8081/v1",
          "model": "qwen3-0.6b"
        },
        "toolboxes": ["ovos-mcp-toolbox"],
        "ovos-mcp-toolbox": {
          "transport": "http",
          "url": "http://localhost:9686/mcp",
          "timeout": 30
        }
      }
    }
    ```

2. Start the tool server first, then serve the persona:

    ```bash
    ovos-persona-server --persona translator.json
    ```

    Each toolbox connects to its tool server when the persona server loads the persona. It reads the list of tools at that time and keeps it. It reads the list again only when the model calls a tool that is not in the list. If the tool server was not running then, or if its list of tools changes, restart the persona server.

3. Ask a question through the OpenAI-compatible API of the persona server:

    ```bash
    curl -s http://localhost:8337/openai/v1/chat/completions -H 'Content-Type: application/json' \
      -d '{"model": "translator", "messages": [{"role": "user", "content": "Translate \"the kitchen light is on\" into German."}]}'
    ```

    The `content` of the answer:

    ```text
    The translated sentence in German is: **"Das Küchenlicht ist an"**.
    ```

    While the persona answered, the translate server logged the tool call:

    ```text
    "POST /mcp HTTP/1.1" 200 OK
    ```

## Use tools from a UTCP manual

Replace the toolbox in the loop section. `ovos-utcp-toolbox` lists each manual in `manual_call_templates`:

```json
{
  "name": "translator-utcp",
  "description": "Answers with tools from a UTCP manual",
  "handlers": ["ovos-native-toolcall-loop"],
  "ovos-native-toolcall-loop": {
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
      "api_url": "http://localhost:8081/v1",
      "model": "qwen3-0.6b"
    },
    "toolboxes": ["ovos-utcp-toolbox"],
    "ovos-utcp-toolbox": {
      "utcp_config": {
        "manual_call_templates": [{
          "name": "ovos_translate",
          "call_template_type": "http",
          "url": "http://localhost:9686/utcp",
          "http_method": "GET"
        }]
      },
      "timeout": 30
    }
  }
}
```

The question "Translate "good night" into Portuguese." got this answer:

```text
The translated text in Portuguese is: "boa noite".
```

The translate server logged the call that the UTCP tool made:

```text
"GET /translate/auto/pt/good%20night HTTP/1.1" 200 OK
```

## Choose the transport of an MCP server

| Transport | Settings |
|---|---|
| Streamable HTTP | `"transport": "http", "url": "http://..."` |
| SSE | `"transport": "sse", "url": "http://..."` |
| A local command (stdio) | `"transport": "stdio", "command": "uvx", "args": ["mcp-server-fetch"]`, and an optional `"env": {...}` |

The `http` and `sse` transports take only the `url`. The adapter has no setting for an HTTP header, so these two transports cannot send a Bearer token or a custom header. For a server with HTTP Basic authentication, put the user name and the password in the URL: `https://user:password@host/mcp`.

Each adapter also takes `timeout` (seconds for each call, default `30`). The loop keys each adapter's config by its entry-point name, so one persona can use one MCP adapter and one UTCP adapter, not two of the same type.

## If it fails

| What you see | Cause | What to do |
|---|---|---|
| `MCPToolBox: failed to connect to MCP server: 'command'` in the log | The toolbox settings are at the top level of the persona, so the loop gives the adapter an empty config | Move the `ovos-mcp-toolbox` section into the section of the loop. |
| The UTCP adapter loads no tools, and the log shows no error from it | The `ovos-utcp-toolbox` section is at the top level of the persona, so the loop gives the adapter an empty config | Move the `ovos-utcp-toolbox` section into the section of the loop. |
| The answer comes but the tool server logs no call | The model answered from its own knowledge, or it cannot call tools | Use a model that supports tool calls. Start `llama-server` with `--jinja`. |
| A `tool_providers` config loads no tools | `tool_providers` is not a UTCP key | Use `manual_call_templates`. |
| The UTCP adapter registers no tools for `http` | `utcp-http` is not installed | Install `ovos-tool-adapters[utcp]`, which installs `utcp-http`. |

## More information

- [Toolboxes](https://github.com/OpenVoiceOS/ovos-agentic-loop/blob/dev/docs/toolboxes.md) in the `ovos-agentic-loop` docs.
- [MCP](https://github.com/OpenVoiceOS/ovos-tool-adapters/blob/dev/docs/mcp.md) and [UTCP](https://github.com/OpenVoiceOS/ovos-tool-adapters/blob/dev/docs/utcp.md) in the `ovos-tool-adapters` docs.
- [Agentic Loops](agentic-loop.md) for the reasoning loops.

---
**Read next:** [Answer through a remote A2A agent](ai-agent-a2a-solver.md)
**Related:** [AI Agents](ai-agents.md) · [Translate text from an AI agent](ai-agent-translate.md) · [Write a tool plugin](ai-agent-tool-plugin.md) · [Agent Tool Plugins](tool-plugins.md) · [Personas](personas.md) · [Persona Server](persona-server.md) · [OpenAI plugin](openai-plugin.md)
