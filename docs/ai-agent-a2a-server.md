# Talk to an OVOS Persona over A2A
<!-- agent-hint
covers: publishing an OVOS persona as an A2A agent with ovos-persona-server
source: OpenVoiceOS/ovos-persona-server:ovos_persona_server/a2a.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/__init__.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/__main__.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/persona.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/config.py, OpenVoiceOS/ovos-persona-server:pyproject.toml, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-persona:ovos_persona/solvers.py, OpenVoiceOS/ovos-solver-plugin-rivescript:ovos_solver_rivescript_plugin/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: persona-server.md
-->

Publish an OVOS persona as an A2A agent, so that other agents can send it questions and get its answers. Use the A2A server when agents from other frameworks must use an OVOS persona. The other agent speaks the Agent-to-Agent (A2A) protocol, for example a LangGraph, CrewAI or Google ADK agent, or a client built on `a2a-sdk`.

## What you get

- An agent card at `http://localhost:8337/a2a/.well-known/agent-card.json`. The card names the persona, its skills, and the URL for questions.
- A JSON-RPC endpoint at `http://localhost:8337/a2a/` that accepts A2A 1.0 `SendMessage` and `SendStreamingMessage`. It also accepts the A2A 0.3 names `message/send` and `message/stream`.

A request with an A2A 1.0 method name must have the HTTP header `A2A-Version: 1.0`. Without this header, the server reads the request as A2A 0.3 and returns the error `-32009`. The `a2a-sdk` client sends the header.

## Start the server

!!! warning "Alpha channel only"
    The `a2a` extra is only in the prerelease channel. Install the server
    from that channel:

    ```bash
    pip install -U --pre "ovos-persona-server[a2a]" ovos-solver-rivescript-plugin
    ```

1. Write the [persona file](personas.md) `helper.json`. This persona uses the [`ovos-solver-rivescript-plugin`](https://github.com/OpenVoiceOS/ovos-solver-plugin-rivescript) handler, which answers from RiveScript rules. It needs no language model:

    ```json
    {
      "name": "helper",
      "description": "A small OVOS persona that answers from RiveScript rules",
      "handlers": ["ovos-solver-rivescript-plugin"]
    }
    ```

2. Start the server with `--a2a-base-url`. The URL goes into the agent card, so use the address that other agents can reach:

    ```bash
    ovos-persona-server --persona helper.json --a2a-base-url http://localhost:8337/a2a
    ```

3. Read the agent card:

    ```bash
    curl -s http://localhost:8337/a2a/.well-known/agent-card.json
    ```

    The card names the persona and two interfaces at the same URL, one for A2A 1.0 and one for A2A 0.3. The start of the card:

    ```text
    {"name":"helper","description":"A small OVOS persona that answers from RiveScript rules","supportedInterfaces":[{"url":"http://localhost:8337/a2a/","protocolBinding":"JSONRPC","protocolVersion":"1.0"},{"url":"http://localhost:8337/a2a/","protocolBinding":"JSONRPC","protocolVersion":"0.3"}],"version":"1.0","capabilities":{"streaming":true}, ...
    ```

## Ask the persona a question

This script uses the `a2a-sdk` client (`pip install "a2a-sdk[http-server]>=1.2.3"`). The client reads the agent card and sends the question to the URL in the card:

```python
import asyncio
import httpx
from a2a.client.client import ClientConfig
from a2a.client.client_factory import ClientFactory
from a2a.helpers.proto_helpers import get_artifact_text, new_text_message
from a2a.types import Role, SendMessageRequest, TaskState

async def main():
    async with httpx.AsyncClient(timeout=30) as http:
        client = await ClientFactory(ClientConfig(httpx_client=http, streaming=False)).create_from_url(
            "http://localhost:8337/a2a")
        request = SendMessageRequest(message=new_text_message("hello", role=Role.ROLE_USER))
        async for event in client.send_message(request):
            task = event.task
            print(TaskState.Name(task.status.state), [get_artifact_text(a) for a in task.artifacts])

asyncio.run(main())
```

```text
TASK_STATE_COMPLETED ['Hi. :)']
```

The RiveScript rules choose from several replies, so the text can be different.

By default, the server gives the persona only the newest message, not the earlier turns. To keep a history for each A2A `contextId`, start the server with the environment variable `CHAT_MEMORY=transparent`. The client must then send the `contextId` of the first task with each later message. Use this mode only for trusted clients. See [Memory, RAG and embeddings](persona-server.md#memory-rag-embeddings). A chat engine handler that keeps its own state receives the `contextId` as the session id in both modes.

## Serve several personas

Give `--persona` once for each persona. Each persona gets its own agent card at `/a2a/<persona name>/.well-known/agent-card.json`. The card at `/a2a/` belongs to the default persona. The default is the first persona that the server loads. To select a different one, use `--default-persona <persona name>`. See [Run Several Personas on One Server](persona-several-on-one-server.md).

## If it fails

| What you see | Cause | What to do |
|---|---|---|
| `/a2a/...` returns `404` | The server started without `--a2a-base-url`, or `a2a-sdk` is not installed | Install the `a2a` extra. Start the server with `--a2a-base-url`. |
| The client gets `-32601 Method not found` | The client sends a method name from an A2A draft, such as `tasks/send` | Use a client that sends `SendMessage`, or the A2A 0.3 name `message/send`. |
| A remote client cannot connect to the URL in the card | `--a2a-base-url` names an address that only the server can reach | Give the public address of the server, or the address of its reverse proxy. |

!!! danger "No authentication"
    The A2A endpoint answers every request. By default, the server listens on all network interfaces (`--host 0.0.0.0`). To accept connections only from the same computer, add `--host 127.0.0.1`. To serve other computers, bind the server to a trusted network, or put a reverse proxy with authentication in front of it.

## More information

- [A2A endpoint](https://github.com/OpenVoiceOS/ovos-persona-server#a2a-endpoint) in the `ovos-persona-server` README, and its [A2A page](https://github.com/OpenVoiceOS/ovos-persona-server/blob/dev/docs/a2a.md).
- [Persona Server](persona-server.md) for the other chat APIs of the server.
- The [A2A specification](https://a2a-protocol.org/).

---
**Read next:** [Write a tool plugin](ai-agent-tool-plugin.md)
**Related:** [AI Agents](ai-agents.md) · [Answer through a remote A2A agent](ai-agent-a2a-solver.md) · [Connect a HiveMind satellite to an A2A agent](ai-agent-hivemind-a2a.md)
