# Share Tools on the OVOS Messagebus (PHAL Tools Plugin)

<!-- agent-hint
covers: The PHAL tools plugin, its ovos.tools.* messages, the toolbox call topic, configuration and failures.
source: OpenVoiceOS/ovos-PHAL-plugin-tools:ovos_phal_plugin_tools/__init__.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/agent_tools.py, OpenVoiceOS/ovos-PHAL:ovos_PHAL/service.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ai-agent-tool-plugin.md
-->

--8<-- "snippets/alpha-only.md"

The [PHAL](phal.md) tools plugin shares every installed tool plugin on the OVOS [messagebus](bus-service.md). Skills, services and other programs on the device can then list and call the tools. Use the PHAL tools plugin when a skill, a GUI or a script on the messagebus of an OVOS device must use tool plugins, with no HTTP server and no MCP client.

## What you get

[`ovos-PHAL-plugin-tools`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-tools) loads every installed toolbox and answers four messages:

| Message | Data | Answer |
|---|---|---|
| `ovos.tools.list` | none | `{"tools": [{name, description, argument_schema, output_schema, toolbox_id}]}` |
| `ovos.tools.get` | `{"name": str}` | The schema of one tool, or `{"error": str}` |
| `ovos.tools.invoke` | `{"name": str, "args": dict}` | `{"name", "result": dict}` or `{"name", "error": str}` |
| `ovos.tools.reload` | none | `{"loaded": [str], "total_tools": int}` |

The answer message has the topic of the request with the suffix `.response`, for example `ovos.tools.list.response`.

Each request gets an answer. An unknown tool, bad arguments, or an error in the tool come back in the `error` field.

For bad arguments or an error in the tool, the `error` field names only the failed tool and toolbox. An example is `RuntimeError: Tool execution failed for 'add' in ToolBox 'my-math-tools'`. For `ovos.tools.invoke`, read the PHAL log for the cause ([ovos-plugin-manager#525](https://github.com/OpenVoiceOS/ovos-plugin-manager/issues/525)). A [direct call to a toolbox](#call-one-toolbox-directly) writes no log entry for the error.

!!! warning
    `ovos.tools.reload` does not remove the old toolboxes from the messagebus. After a reload, one [direct call to a toolbox](#call-one-toolbox-directly) runs the tool two or more times. Each run sends one answer ([ovos-PHAL-plugin-tools#15](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-tools/issues/15)). Restart the PHAL service after you install a tool plugin.

## Steps

1. Install the plugin and your tool plugins in the environment of the PHAL service:

    ```bash
    pip install -U --pre ovos-PHAL-plugin-tools
    pip install -e ./my-math-tools
    ```

2. Restart the PHAL service. The service log shows the toolboxes that the plugin found:

    ```text
    [ovos-phal-plugin-tools] found 1 toolbox plugin(s): ['my-math-tools']
    PHAL plugin loaded: ovos-phal-plugin-tools
    ```

3. From any program that can connect to the messagebus, list, describe and call the tools. The examples use the messagebus client [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client):

    ```python
    from ovos_bus_client import MessageBusClient
    from ovos_bus_client.message import Message

    bus = MessageBusClient()
    bus.run_in_thread()
    bus.connected_event.wait(10)

    tools = bus.wait_for_response(Message("ovos.tools.list"))
    print(sorted(t["name"] for t in tools.data["tools"]))
    result = bus.wait_for_response(Message("ovos.tools.invoke", {"name": "add", "args": {"a": 2, "b": 3}}))
    print(result.data)
    bad = bus.wait_for_response(Message("ovos.tools.invoke", {"name": "nope", "args": {}}))
    print(bad.data)
    bus.close()
    ```

    ```text
    ['add']
    {'name': 'add', 'result': {'sum': 5.0}}
    {'name': 'nope', 'error': "Unknown tool: 'nope'"}
    ```

    The list holds the tools of every toolbox in the environment of the PHAL service. Here, only `my-math-tools` is installed.

    When two toolboxes own a tool with the same name, the list shows both. `ovos.tools.get` and `ovos.tools.invoke` use the toolbox that loaded last, and the log shows a warning ([ovos-PHAL-plugin-tools#14](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-tools/issues/14)). To select one toolbox, [call it directly](#call-one-toolbox-directly).

## Configuration

The plugin needs no configuration. To give settings to a toolbox, put them in `mycroft.conf` under the entry-point name of the toolbox:

```json
{
  "PHAL": {
    "ovos-phal-plugin-tools": {
      "my-math-tools": {}
    }
  }
}
```

The toolbox receives the object under its name as `config`. To stop the plugin, set `"enabled": false` in the `ovos-phal-plugin-tools` section. Restart the PHAL service after a change.

## Call one toolbox directly

Each toolbox that the plugin loads also answers on the topic `ovos.persona.tools.call`, with the data `{"toolbox_id", "name", "kwargs"}`. This topic needs [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) 3.0.1a1 or later.

```python
from ovos_bus_client import MessageBusClient
from ovos_bus_client.message import Message

bus = MessageBusClient()
bus.run_in_thread()
bus.connected_event.wait(10)

reply = bus.wait_for_response(Message("ovos.persona.tools.call",
                                      {"toolbox_id": "my-math-tools",
                                       "name": "add", "kwargs": {"a": 2, "b": 3}}))
print(reply.data)
bus.close()
```

```text
{'result': {'sum': 5.0}, 'toolbox_id': 'my-math-tools'}
```

A call on this topic with no `toolbox_id`, or with a toolbox that no program loads, gets no answer. Each toolbox also answers on the per-toolbox topic `ovos.persona.tools.<toolbox_id>.call`, with the data `{"name", "kwargs"}`. Do not use the per-toolbox topic in new code. With an `ovos-plugin-manager` before 3.0.1a1, it is the only call topic of a toolbox.

## If it fails

| What you see | Cause | What to do |
|---|---|---|
| `wait_for_response` returns `None` | The PHAL service did not load the plugin. Or the request went to a topic that nobody answers. Or the tool ran longer than the default timeout of 3 seconds. | Read the PHAL log for `PHAL plugin loaded: ovos-phal-plugin-tools`. Use the topics on this page. For a slow tool, set a longer timeout: `bus.wait_for_response(message, timeout=30)`. |
| A tool is not in `ovos.tools.list` | The tool plugin is in a different environment | Install it in the environment of the PHAL service. Then restart the service. |
| A tool is missing, and its plugin is in the correct environment | The plugin could not import or create the toolbox, or `discover_tools()` raised an error | Read the PHAL log for `Failed to load plugin entry point` or `failed to load toolbox`. At debug level, read it for `deferred tool discovery`. The toolbox constructor must accept `config` and `bus`, as in [Write a tool plugin](ai-agent-tool-plugin.md). |
| `AttributeError: 'NoneType' object has no attribute 'data'` after a delay, and the log line `bus client did not reconnect` | The messagebus was not reachable, and the client dropped the request. With `ovos-bus-client` before 2.11.15a1, the program waits until the messagebus is reachable. | Start the messagebus service first. |

## More information

- [Bus API reference](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-tools#bus-api-reference) in the `ovos-PHAL-plugin-tools` README.
- [Agent Tool Plugins](tool-plugins.md#phal-bus-provider) for the place of the plugin among the other tool components.

---
**Read next:** [Give a persona MCP and UTCP tools](ai-agent-persona-uses-tools.md)
**Related:** [AI Agents](ai-agents.md) · [Write a tool plugin](ai-agent-tool-plugin.md) · [Use persona tools over MCP and UTCP](ai-agent-persona-tools.md)
