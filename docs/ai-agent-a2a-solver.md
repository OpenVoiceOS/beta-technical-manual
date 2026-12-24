# Answer Through a Remote A2A Agent (A2A Solver)
<!-- agent-hint
covers: How to install the A2A solver, write and use a persona that answers through a remote A2A agent, and read its errors.
source: OpenVoiceOS/ovos-a2a-agent-plugin:ovos_a2a_solver/engine.py, OpenVoiceOS/ovos-a2a-agent-plugin:ovos_a2a_solver/client.py, OpenVoiceOS/ovos-a2a-agent-plugin:pyproject.toml, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-persona:ovos_persona/locale/en-US/ask.intent, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ai-agent-a2a-server.md
-->

The A2A solver makes an OVOS persona hand each question to an agent on another server, over the A2A protocol. Use the A2A solver when OVOS must use an agent that speaks A2A as the brain of a persona, for example an agent built with LangGraph, CrewAI or Google ADK. A voice question then gets the answer of the remote agent.

## What you get

The persona handler `ovos-a2a-solver` from the [`ovos-a2a-solver-plugin`](https://github.com/OpenVoiceOS/ovos-a2a-agent-plugin) package. It sends each user message to the remote agent and returns the reply as the answer of the persona.

## Steps

1. Install the plugin and [`ovos-persona`](https://github.com/OpenVoiceOS/ovos-persona), which loads the persona file:

    ```bash
    pip install -U --pre -U "ovos-persona>=0.9.0a3" ovos-a2a-solver-plugin
    ```

    !!! warning "Alpha channel only"
        `ovos-a2a-solver-plugin` has prerelease versions only. The stable `ovos-persona` does not read the `handlers` key, so with it this persona never calls the remote agent. The `-U` flag upgrades an installed copy.

2. Write the persona file. `agent_url` is the base URL of the remote agent:

    ```json
    {
      "name": "remote helper",
      "handlers": ["ovos-a2a-solver"],
      "ovos-a2a-solver": {
        "agent_url": "https://my-a2a-agent.example.com",
        "auth_header": "Bearer <token>",
        "timeout": 60,
        "streaming": false
      }
    }
    ```

    | Key | Default | Description |
    |---|---|---|
    | `agent_url` | none | Base URL of the A2A agent. Required. |
    | `auth_header` | none | The value of the `Authorization` header, for example `Bearer <token>`. |
    | `timeout` | `60` | Seconds that the plugin waits for a connection, or for the next data from the agent. |
    | `streaming` | `false` | Use the streaming call of the agent. The persona then speaks each sentence when the agent has sent it. With `false`, the persona speaks the whole answer after the agent has finished. |

3. Save the file as `~/.config/ovos_persona/remote-helper.json`.

4. Add the stage `ovos-persona-pipeline-plugin-high` to `intents.pipeline` in `mycroft.conf`. The default pipeline has no persona stage. Your list replaces the default list, so keep the other stages in it. [Persona Pipeline](persona-pipeline.md#pipeline-strategies) shows where to put the stage.

5. Restart `ovos-core`. Say "ask remote helper about the speed of light". The answer comes from the remote agent.

## Which agents it can reach

The plugin uses the `a2a-sdk` client. It reads the agent card from `/.well-known/agent-card.json` under `agent_url`, and it sends each message to the URL in the card. It speaks only the JSON-RPC transport, in A2A 1.0 and A2A 0.3. An agent whose card offers only HTTP+JSON or gRPC is not supported: the log shows `no compatible transports found`. An agent that publishes only `/.well-known/agent.json`, the path of A2A 0.2, is not supported.

The OVOS persona server ([`ovos-persona-server`](https://github.com/OpenVoiceOS/ovos-persona-server)) from [Talk to an OVOS persona over A2A](ai-agent-a2a-server.md) is a valid remote agent. Set `agent_url` to the value of its `--a2a-base-url` flag, for example `http://localhost:8337/a2a`. A persona that sent "what is the speed of light?" to a persona server with a RiveScript persona gave this answer:

```text
Are such questions much on your mind?
```

The plugin sends only the newest user message. The first message of an OVOS session goes without a context id. The agent assigns one, and the plugin sends it with every later message of that session. The remote agent must keep the history for each context id, because the plugin does not send the earlier turns. By default, the OVOS persona server gives its persona only the newest message. To keep the history there, start the server with the environment variable `CHAT_MEMORY=transparent`.

The agent can stop a task to ask you a question (A2A task state `input-required`). The persona speaks the question. The next message of the session to this persona goes to the same task. Before such a talk, say "connect me to remote helper". The persona then takes each utterance that reaches its stage in the pipeline. A stage that is earlier in `intents.pipeline` can still take your answer.

When `streaming` is `true` and the agent card says that the agent does not stream, the plugin logs a warning and sends each message without streaming.

## If it fails

The persona speaks one line of its error dialog when the remote agent cannot answer. The log line that starts with `A2AChatEngine: task failed` gives the cause. When the plugin streams the answer, the line starts with `A2AChatEngine: streaming task failed`.

| What you see in the log | Cause | What to do |
|---|---|---|
| `Network communication error fetching agent card` | The agent is not running, or `agent_url` is wrong | Make sure that `<agent_url>/.well-known/agent-card.json` answers. |
| `Failed to fetch agent card from ... (HTTP 404)` | `agent_url` points at the wrong path | Set `agent_url` to the part of the URL before `/.well-known/agent-card.json`. |
| `(HTTP 401)`, `HTTP Error 401` or `HTTP Error: 401` | The agent needs a token, or the token is wrong | Set `auth_header`. |
| `Client Request timed out` | The agent took longer than `timeout` | Increase `timeout`. |
| `A2A task ended in TASK_STATE_FAILED` | The agent failed the task | Read the log of the agent. |

## More information

- [Settings](https://github.com/OpenVoiceOS/ovos-a2a-agent-plugin#settings) in the `ovos-a2a-agent-plugin` README.
- [Personas](personas.md) for persona files and handlers.
- The [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/) for HiveMind satellites.
- The [A2A specification](https://a2a-protocol.org/).

---
**Read next:** [Connect a HiveMind satellite to an A2A agent](ai-agent-hivemind-a2a.md)
**Related:** [AI Agents](ai-agents.md) · [Talk to an OVOS persona over A2A](ai-agent-a2a-server.md) · [Personas](personas.md)
