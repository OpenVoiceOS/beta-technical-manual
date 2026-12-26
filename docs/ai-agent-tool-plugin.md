# Write a Tool Plugin (OPM ToolBox)

<!-- agent-hint
covers: How to write an opm.agents.toolbox plugin, test it, and use it from the persona server, the PHAL tools plugin and the agentic loop.
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/agent_tools.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/persona.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/__init__.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/tools.py, OpenVoiceOS/ovos-PHAL-plugin-tools:ovos_phal_plugin_tools/__init__.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/base.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/self_ask.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: tool-plugins.md
-->

--8<-- "snippets/alpha-only.md"

Write a tool plugin: a Python package that gives AI agents a typed tool, which every OVOS agent component can find and call. Use a tool plugin when an AI agent must do a task of your own in Python, such as read a sensor or call a service. You write the tool one time, and three OVOS components use it. The [persona server](persona-server.md) serves it over MCP and UTCP. The [PHAL](phal.md) tools plugin shares it on the messagebus. The [agentic loop](agentic-loop.md) gives it to a language model.

## What you get

A package with one `ToolBox` class. The class declares its tools with Pydantic models for the arguments and the result. OVOS turns those models into JSON Schema for the agent.

## Steps

1. Make this folder layout:

    ```text
    my-math-tools/
    ├── pyproject.toml
    └── my_math_tools/
        └── __init__.py
    ```

2. Write `my-math-tools/pyproject.toml`. The entry point in the `opm.agents.toolbox` group makes the plugin visible to OVOS:

    ```toml
    [build-system]
    requires = ["setuptools>=61"]
    build-backend = "setuptools.build_meta"

    [project]
    name = "my-math-tools"
    version = "0.1.0"
    dependencies = ["ovos-plugin-manager>=2.11.1a1"]

    [project.entry-points."opm.agents.toolbox"]
    my-math-tools = "my_math_tools:MathToolBox"
    ```

3. Write `my-math-tools/my_math_tools/__init__.py`:

    ```python
    from typing import List

    from ovos_plugin_manager.templates.agent_tools import AgentTool, ToolArguments, ToolBox, ToolOutput


    class AddArgs(ToolArguments):
        a: float
        b: float


    class AddResult(ToolOutput):
        sum: float


    def add(args: AddArgs) -> AddResult:
        return AddResult(sum=args.a + args.b)


    class MathToolBox(ToolBox):
        def __init__(self, config=None, bus=None):
            super().__init__(toolbox_id="my-math-tools", config=config, bus=bus)

        def discover_tools(self) -> List[AgentTool]:
            return [
                AgentTool(
                    name="add",
                    description="Add two numbers together.",
                    argument_schema=AddArgs,
                    output_schema=AddResult,
                    tool_call=add,
                )
            ]
    ```

    The `toolbox_id` must be the same as the entry-point name.

    Give each tool a name that no other toolbox uses. If two toolboxes have a tool with the same name, the result depends on the component:

    - `ovos-persona-server` publishes both tools as `<toolbox_id>__<name>`.
    - `ovos-PHAL-plugin-tools` logs a warning, and `ovos.tools.invoke` runs only the tool that loads last.
    - When the model names a tool, the loops of `ovos-agentic-loop` that call tools use the tool of the first toolbox in the `toolboxes` list. If that call fails, `ovos-self-ask-loop` and `ovos-critic-loop` try the tool with the same name in the next toolbox.

4. Install the package in the environment of the OVOS component that must use it:

    ```bash
    pip install -U --pre -e ./my-math-tools
    ```

5. Find the plugin and call the tool:

    ```python
    from ovos_plugin_manager.persona import find_toolbox_plugins

    toolbox = find_toolbox_plugins()["my-math-tools"]()
    print(list(toolbox.tools))
    print(toolbox.call_tool("add", {"a": 2, "b": 3}))
    print(toolbox.openai_tools)
    ```

    ```text
    ['add']
    sum=5.0
    [{'type': 'function', 'function': {'name': 'add', 'description': 'Add two numbers together.', 'parameters': {'properties': {'a': {'title': 'A', 'type': 'number'}, 'b': {'title': 'B', 'type': 'number'}}, 'required': ['a', 'b'], 'title': 'AddArgs', 'type': 'object'}}}]
    ```

`call_tool` checks the arguments against `AddArgs` and the result against `AddResult`. `openai_tools` is the tool list in the function-calling format of OpenAI-compatible models.

## Where the tool shows up

| Component | How the tool appears | Task |
|---|---|---|
| [`ovos-persona-server`](https://github.com/OpenVoiceOS/ovos-persona-server) | An MCP tool `add` and a UTCP tool `add` | [Use persona tools over MCP and UTCP](ai-agent-persona-tools.md) |
| [`ovos-PHAL-plugin-tools`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-tools) | `ovos.tools.invoke` with `{"name": "add", "args": {"a": 2, "b": 3}}` on the messagebus | [Share tools on the messagebus](ai-agent-bus-tools.md) |
| [`ovos-agentic-loop`](https://github.com/OpenVoiceOS/ovos-agentic-loop) | A tool that the language model can call, when the section of the loop in the persona lists `my-math-tools` in `toolboxes` | [Connect your own tool to a persona](tool-plugins.md#walkthrough-your-own-tool-wired-in) |

The type of loop controls how a tool gets its arguments:

- To call `add`, use `ovos-react-loop`, `ovos-native-toolcall-loop`, `ovos-plan-execute-loop` or `ovos-reflexion-loop`.
- `ovos-self-ask-loop` and `ovos-critic-loop` send one text argument, named `query`, `q` or `text`. They cannot call `add`.
- `ovos-chain-of-thought-loop` and `ovos-tree-of-thoughts-loop` call no tools.

### Settings and messagebus

`self.config` holds the settings of the toolbox. Each component reads them from a different place.

| Component | Where the settings of `my-math-tools` go | `bus` |
|---|---|---|
| `ovos-persona-server` | A `"my-math-tools"` key at the top level of the default persona file. Without that key, `self.config` holds the full persona. | `None` |
| `ovos-PHAL-plugin-tools` | `mycroft.conf`, in `PHAL`, then `ovos-phal-plugin-tools`, then `my-math-tools` | The messagebus of the PHAL service |
| `ovos-agentic-loop` | A `"my-math-tools"` key in the section of the loop, beside `toolboxes` | `None` |

Read each setting with `self.config.get()`. Use a method of the class as `tool_call` when the tool reads a setting. Write the tool so that it operates without a messagebus.

## If it fails

| What you see | Cause | What to do |
|---|---|---|
| `KeyError: 'my-math-tools'` from `find_toolbox_plugins()["my-math-tools"]` | The package is not installed in this environment, the entry-point group is wrong, or the module raises an error at import | Install the package in the same environment. Use the group `opm.agents.toolbox`. Look for `Failed to load plugin entry point` in the log. |
| `call_tool` raises `ValueError: Tool input validation failed` | The arguments do not match `AddArgs` | Send the fields and types that the argument model declares. |
| `call_tool` raises `RuntimeError: Tool execution failed` | The tool function raised an error | Read the first exception in the traceback. It is the cause. |
| `call_tool` raises `RuntimeError` with `Tool output validation failed` or `returned an unexpected type` | The function did not return an `AddResult` or a dictionary that matches it | Return an `AddResult`, or a dictionary with the same fields. |
| A component loads the plugin but shows no tools | `discover_tools()` raised an error. The component does not show this error at the default log level. | Run `find_toolbox_plugins()["my-math-tools"]().refresh_tools()` in Python in the same environment. The call raises the error with its traceback. If the error depends on a setting, give the class that `config`. |

In the log of a component, the line `deferred tool discovery` shows only at the `DEBUG` level.

## More information

- [Agent tools](https://github.com/OpenVoiceOS/ovos-plugin-manager/blob/dev/docs/api/agent-tools.md) in the `ovos-plugin-manager` docs.
- [Agent Tool Plugins](tool-plugins.md) for the full `ToolBox` contract and the list of toolboxes.

---
**Read next:** [Use persona tools over MCP and UTCP](ai-agent-persona-tools.md)
**Related:** [AI Agents](ai-agents.md) · [Share tools on the messagebus](ai-agent-bus-tools.md) · [Agent Tool Plugins](tool-plugins.md)
