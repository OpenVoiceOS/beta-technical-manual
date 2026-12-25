# Connect a HiveMind Satellite to an A2A Agent
<!-- agent-hint
covers: How to set hivemind-a2a-agent-plugin as the agent protocol of hivemind-core, allow the client messages, and read the error sentences.
source: JarbasHiveMind/hivemind-a2a-agent-plugin:hivemind_a2a_agent_plugin/__init__.py, JarbasHiveMind/hivemind-a2a-agent-plugin:hivemind_a2a_agent_plugin/_client.py, JarbasHiveMind/HiveMind-core:hivemind_core/protocol.py, JarbasHiveMind/HiveMind-core:hivemind_core/scripts.py, JarbasHiveMind/HiveMind-core:hivemind_core/service.py, JarbasHiveMind/hivemind-plugin-manager:hivemind_plugin_manager/protocols.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ai-agent-a2a-solver.md
-->

Make a HiveMind master send the questions of its clients to an A2A agent, in place of an OVOS brain. Use the HiveMind A2A agent plugin when the questions of the clients of a HiveMind master must go to an agent that speaks A2A. The answers come back to the client that asked.

## What you get

The HiveMind agent protocol [`hivemind-a2a-agent-plugin`](https://github.com/JarbasHiveMind/hivemind-a2a-agent-plugin). The HiveMind master loads it in place of the OVOS agent protocol. The plugin answers each `QUERY` and `CASCADE` message: it sends the question to the A2A agent and sends the reply back as `speak` messages.

!!! note "Messages that the plugin answers"
    The plugin answers `QUERY` and `CASCADE` messages. It also answers a `BUS` message that carries `recognizer_loop:utterance` (sent by `hivemind-client terminal`) or `ovos.utterance.handle` (sent by a voice satellite). It ignores other `BUS` messages.

## Steps

1. Install the plugin and `hivemind-core`:

    ```bash
    pip install -U --pre hivemind-core hivemind-a2a-agent-plugin
    ```

    !!! warning "Alpha channel only"
        `hivemind-a2a-agent-plugin` has prerelease versions only. `hivemind-core` 4.0.0 does not answer `QUERY` or `CASCADE` messages, so this command installs its prerelease too. The `-U` flag upgrades an installed copy.

2. Set the agent protocol in `~/.config/hivemind-core/server.json`. `agent_protocol.module` names the plugin. The key with the plugin name holds its settings:

    ```json
    {
      "agent_protocol": {
        "module": "hivemind-a2a-agent-plugin",
        "hivemind-a2a-agent-plugin": {
          "agent_url": "http://localhost:8337/a2a",
          "auth_header": "Bearer secret",
          "timeout": 60,
          "streaming": false
        }
      }
    }
    ```

3. Add a client for each satellite, and allow the utterance types that it sends. A new client can send no message type, so the server denies its questions.

    ```bash
    hivemind-core add-client --name kitchen --allow recognizer_loop:utterance --allow ovos.utterance.handle
    ```

    The command prints the access key and the password for the satellite. For a client that exists, run `hivemind-core allow-msg recognizer_loop:utterance ovos.utterance.handle <client_id>`.

4. Restart `hivemind-core`. The log names the plugin:

    ```text
    INFO - Agent protocol: A2AAgentProtocol
    ```

The keys have the same meaning as for the [A2A solver](ai-agent-a2a-solver.md#steps). With `streaming` set to `true`, each chunk from the agent becomes one `speak` message.

The plugin also reads these keys from the OVOS configuration, under `hivemind.a2a_agent`. A key in `server.json` overrides the same key there.

## Which agents it can reach

The plugin uses the `a2a-sdk` client, the same as the [A2A solver](ai-agent-a2a-solver.md#which-agents-it-can-reach). It speaks A2A 1.0 and A2A 0.3, so the OVOS persona server is a valid agent. For a `QUERY` or `CASCADE` message, `hivemind-core` passes no session id, so each query starts its own A2A conversation. A satellite that sends an utterance as a `BUS` message keeps one A2A conversation for its session.

## If it fails

When the agent cannot answer, the plugin sends an error sentence to the client, and then the end of the query.

| What you see | Cause | What to do |
|---|---|---|
| `Error validating A2A agent ... (HTTP 404)` | `agent_url` is wrong, or the agent does not serve the agent card at that path | Make sure that `<agent_url>/.well-known/agent-card.json` answers. |
| `Error validating A2A agent ... Network communication error fetching agent card ...` | The agent does not run, or the host or port in `agent_url` is wrong | Start the agent. Then make sure that `<agent_url>/.well-known/agent-card.json` answers. |
| `Error contacting A2A agent: Client Request timed out` | The agent took longer than `timeout` | Increase `timeout`. |
| `A2A agent not configured` | `agent_url` is not set | Set `agent_url`. |

The plugin checks the agent card on the first question only. A later question that fails gives `Error contacting A2A agent: ...`.

## More information

- [Configuration](https://github.com/JarbasHiveMind/hivemind-a2a-agent-plugin/blob/dev/docs/configuration.md) in the `hivemind-a2a-agent-plugin` documentation, for all the settings.
- [HiveMind Agents](hivemind-agents.md) for how HiveMind relates to OVOS.
- The [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/) for the server, its clients and their permissions.
- [`hivemind-core`](https://github.com/JarbasHiveMind/HiveMind-core), the server that loads the plugin.
- [Satellites](satellites.md) to set up the devices that ask the questions.
- The [A2A specification](https://a2a-protocol.org/).

---
**Read next:** [AI Agents](ai-agents.md)
**Related:** [Answer through a remote A2A agent](ai-agent-a2a-solver.md) · [Talk to an OVOS persona over A2A](ai-agent-a2a-server.md) · [HiveMind Agents](hivemind-agents.md)
