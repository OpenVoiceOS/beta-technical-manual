# Agent Tool Plugins

<!-- agent-hint
covers: The ToolBox plugin contract (opm.agents.toolbox), its bus topics, the shipped toolboxes, the tool adapters and where tool calls run.
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/agent_tools.py, OpenVoiceOS/ovos-PHAL-plugin-tools:ovos_phal_plugin_tools/__init__.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/react.py, OpenVoiceOS/ovos-tool-adapters:ovos_tool_adapters/mcp.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/server_tools.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: building-agent-plugins.md
-->

!!! abstract "In a nutshell"
    These plugins give an AI assistant real *abilities*, like fetching information or performing an action, instead of only talking. Each "tool" is described in a standard way. The AI can read this description to learn what the tool does and what information it needs. See [Agentic Loops](agentic-loop.md) for how an assistant decides to use them, and the [Glossary](glossary.md) for unfamiliar terms.

??? info "Formal specification"
    **[OVOS-TOOLS-1: Agent Tools Bus Contract](https://github.com/OpenVoiceOS/architecture/blob/dev/tools-1.md)**
    specifies the tool topics of the messagebus. It is a draft
    [architecture spec](architecture-specs.md). The PHAL plugin does not obey all of it. Its
    `ovos.tools.reload` response holds `loaded` and `total_tools`, and the spec asks for `tools`.
    When two toolboxes have a tool with the same name, the plugin uses the one that loads last,
    and the spec asks for an error. After a reload, one `ovos.persona.tools.call` request gets
    [more than one response](#messagebus-event-table), and the spec asks for one.

!!! warning "Alpha channel only"
    `ToolBox` and the `opm.agents.toolbox` group need the prerelease of the plugin manager:

    ```bash
    pip install -U --pre ovos-plugin-manager
    ```

    The stable [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) has no module `ovos_plugin_manager.templates.agent_tools`.

    Install the plugins on this page with `--pre` too. The stable `ovos-wordnet-plugin` registers
    its toolbox as `ovos-wordnet-tool`, and that toolbox does not accept the `bus` argument.
    Read [Release Channels](release-channels.md) before you mix channels.

The OPM `ToolBox` framework provides a standardized mechanism for exposing discoverable, schema-validated functions to OVOS agents (persona solvers, agentic loops, MCP/UTCP clients). For the authoring documentation, see [Building Agent Plugins: ToolBox](building-agent-plugins.md#toolbox).

---

## OPM ToolBox Interface

Every `ToolBox` plugin:

1. Declares its tools via `discover_tools()`, returning a list of `AgentTool` instances.
2. Each `AgentTool` carries Pydantic `argument_schema` and `output_schema` models — these are converted to JSON Schema for LLM tool-use / function-calling.
3. Registers messagebus handlers automatically when a bus is injected.

### Plugin entry point

```python
# pyproject.toml
[project.entry-points."opm.agents.toolbox"]
my-toolbox = "my_package:MyToolBox"
```

### Authoring a ToolBox plugin

A minimal `ToolBox` implementing a single `add` tool:

```python
from typing import List
from ovos_plugin_manager.templates.agent_tools import ToolBox, AgentTool, ToolArguments, ToolOutput

class AddArgs(ToolArguments):
    a: float
    b: float

class AddResult(ToolOutput):
    sum: float

def add(args: AddArgs) -> AddResult:
    return AddResult(sum=args.a + args.b)

class MathToolBox(ToolBox):
    def __init__(self, config=None, bus=None):
        # the plugin declares its own id, matching the entry-point name
        super().__init__(toolbox_id="my-toolbox", config=config, bus=bus)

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

The base class signature is `ToolBox.__init__(self, toolbox_id, config=None, bus=None)` —
`toolbox_id` is required and positional. A plugin normally hides it, taking
`__init__(self, config=None, bus=None)` and passing its own identity up, as above, so that
callers do not have to know the name.

!!! note "Loaders and shipped toolboxes agree on `(config, bus)`"
    All three loaders in the org ([`ovos-persona-server`](https://github.com/OpenVoiceOS/ovos-persona-server),
    `ovos-PHAL-plugin-tools`,
    [`ovos-agentic-loop`](https://github.com/OpenVoiceOS/ovos-agentic-loop)) construct a toolbox as `cls(config=..., bus=bus)`, and every
    shipped toolbox accepts `__init__(self, config=None, bus=None)`. Plugins own their
    own `toolbox_id`; no loader passes one. Write your toolbox with that signature.

`ToolBox.__init__` calls `discover_tools()` immediately to populate `self.tools`. If you give it
a bus, it calls `bind(bus)`, which registers these handlers:

| Message type | Request data | Data of the `.response` message |
|---|---|---|
| `ovos.persona.tools.discover` | *(none)* | `{tools: [{name, description, argument_schema, output_schema, toolbox_id}], toolbox_id}` |
| `ovos.persona.tools.call` | `{toolbox_id, name, kwargs}` | `{result, toolbox_id}` or `{error, toolbox_id}` |
| `ovos.persona.tools.<toolbox_id>.call` | `{name, kwargs}` | `{result, toolbox_id}` or `{error, toolbox_id}` |

Each loaded toolbox sends its own `discover` response. A toolbox answers
`ovos.persona.tools.call` only when `toolbox_id` in the data is its own. The topic with the id in
its name is the older form of the call topic. The `ovos.persona.tools.call` topic and the
`toolbox_id` field of each tool need `ovos-plugin-manager` 3.0.1a1 or later. The `ovos.tools.*`
topics [below](#phal-bus-provider) are a separate interface, which the PHAL plugin registers.

For the base class contract, see [Building Agent Plugins: ToolBox](building-agent-plugins.md#toolbox)
and the [ToolBox API reference](https://github.com/OpenVoiceOS/ovos-plugin-manager/blob/dev/docs/api/agent-tools.md).

### Walkthrough: your own tool, wired in

This mirrors the [Personas](personas.md) 3-step pattern, applied to a tool instead of a
persona. A skeleton toolbox with one tool, a script call, and a persona entry are enough.

**1. Define the ToolBox.** One tool, `check_disk_space`, shells out to a home script:

```python
# my_ops_tools/toolbox.py
import subprocess
from typing import List
from ovos_plugin_manager.templates.agent_tools import ToolBox, AgentTool, ToolArguments, ToolOutput

class DiskSpaceArgs(ToolArguments):
    path: str = "/"

class DiskSpaceResult(ToolOutput):
    output: str

def check_disk_space(args: DiskSpaceArgs) -> DiskSpaceResult:
    result = subprocess.run(
        ["/home/user/scripts/disk_report.sh", args.path],
        capture_output=True, text=True, timeout=10
    )
    return DiskSpaceResult(output=result.stdout.strip())

class OpsToolBox(ToolBox):
    def __init__(self, config=None, bus=None):
        super().__init__(toolbox_id="my-ops-tools", config=config, bus=bus)

    def discover_tools(self) -> List[AgentTool]:
        return [
            AgentTool(
                name="check_disk_space",
                description="Report free disk space for a given path by running a local script.",
                argument_schema=DiskSpaceArgs,
                output_schema=DiskSpaceResult,
                tool_call=check_disk_space,
            )
        ]
```

**2. Register the entry point:**

```toml
# pyproject.toml
[project.entry-points."opm.agents.toolbox"]
my-ops-tools = "my_ops_tools.toolbox:OpsToolBox"
```

**3. Wire it into a persona** alongside an LLM handler that can call it:

```json
{
  "name": "OpsAssistant",
  "handlers": ["ovos-react-loop"],
  "ovos-react-loop": {
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
      "api_url": "http://localhost:11434/v1",
      "model": "qwen2.5:7b",
      "allow_system_prompts": true
    },
    "toolboxes": ["my-ops-tools"]
  }
}
```

The persona names the loop as its handler, the loop's `brain` does the reasoning, and
`toolboxes` lists the entry-point name from step 2 so the loop loads `OpsToolBox` and
offers `check_disk_space` to the brain.

Set `model` to a model that your server serves. Without it, the plugin asks for `gpt-4o-mini`.
The loop sends the tool list to the brain in a system message. If `allow_system_prompts` is not `true`,
`ovos-chat-openai-plugin` removes system messages, and the model never sees the tools.

Install these packages in the same environment as your package:

```bash
pip install -U --pre ovos-persona ovos-agentic-loop ovos-openai-plugin
```

---

### Static vs instance members

| Member | Kind | Why |
|---|---|---|
| `tool_json_list` | `@property` | Reads `self.tools`, so it needs the instance's discovered tools. |
| `openai_tools` | `@property` | Calls `self.tools_to_openai_spec(self.tool_json_list)` on this instance's own tools. |
| `tools_to_openai_spec` | `@staticmethod` | Converts a plain `tool_json_list`-shaped list to the OpenAI tools spec. It takes no `self`, so a caller can hand it a list merged from **several** toolboxes at once, not just one instance's tools. |
| `normalize_tools` | `@staticmethod` | Coerces a `ToolBox`, an OpenAI tool dict, or a list mixing either, into one flat OpenAI tools list. It has to work before an instance is chosen, since one of its inputs is a whole list of toolboxes. |
| `validate_input` / `validate_output` | `@staticmethod` | Validate a given `AgentTool`'s schema against raw arguments/results; the tool being validated is passed in, so no instance state is needed. |

`ovos-agentic-loop`'s `NativeToolCallEngine` passes its list of `ToolBox` objects to a
tool-capable brain as `tools`. Such a chat engine turns the list into one OpenAI tools list with
`ToolBox.normalize_tools`.

---

## PHAL Bus Provider

[OpenVoiceOS/ovos-PHAL-plugin-tools](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-tools) is a [PHAL plugin](phal.md) that loads all installed `ToolBox` plugins and registers them on the messagebus. Any component that can emit bus messages can then use them.

```bash
pip install -U --pre ovos-PHAL-plugin-tools
```

Entry point group: `opm.phal`; plugin name `ovos-phal-plugin-tools`.

Put the settings of each toolbox in the section of this plugin in `mycroft.conf`, under the
entry-point name of the toolbox:

```json
{
  "PHAL": {
    "ovos-phal-plugin-tools": {
      "ovos-wolfram-alpha-tools": {"appid": "YOUR-APPID"}
    }
  }
}
```

The `ovos.tools.get` and `ovos.tools.invoke` topics address a tool by its name only. If two
toolboxes have a tool with the same name, the one that loads last wins, and the plugin logs a
warning.

### messagebus event table

| Message type | Direction | Payload |
|---|---|---|
| `ovos.tools.list` | → plugin | *(none)* |
| `ovos.tools.list.response` | plugin → | `{tools: [{name, description, argument_schema, output_schema, toolbox_id}]}` |
| `ovos.tools.get` | → plugin | `{name: str}` |
| `ovos.tools.get.response` | plugin → | Full schema dict or `{error: str}` |
| `ovos.tools.invoke` | → plugin | `{name: str, args: dict}` |
| `ovos.tools.invoke.response` | plugin → | `{name, result: dict}` or `{name, error: str}` |
| `ovos.tools.reload` | → plugin | *(none)* |
| `ovos.tools.reload.response` | plugin → | `{loaded: [str, ...], total_tools: int}` |

Every request gets an answer. Unknown tools, bad arguments, and tool exceptions
come back as an `error` field. The plugin never stays silent.

`ovos.tools.reload` does not remove the toolboxes that it replaces from the messagebus. After a
reload, one `ovos.persona.tools.call` request runs the tool two or more times and gets one
response for each run
([ovos-PHAL-plugin-tools#15](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-tools/issues/15)).
`ovos.tools.invoke` runs the tool one time.

### Third-party usage

```python
from ovos_bus_client import MessageBusClient
from ovos_bus_client.message import Message

bus = MessageBusClient()
bus.run_in_thread()

tools = bus.wait_for_response(Message("ovos.tools.list"))
schema = bus.wait_for_response(Message("ovos.tools.get", {"name": "add"}))
result = bus.wait_for_response(Message("ovos.tools.invoke",
                                       {"name": "add", "args": {"a": 1, "b": 2}}))
```

!!! warning "`wait_for_response` can block forever with the stable bus client"
    The default `timeout=3.0` does not include the time to connect. With the stable
    `ovos-bus-client`, if the messagebus is not reachable when `run_in_thread()` starts, the send
    waits without a limit and every call above blocks. Make sure that the messagebus service runs
    before you use this recipe.

!!! warning "Alpha channel only"
    `ovos-bus-client` 2.11.15a1 or later limits this wait. If the messagebus is not reachable, the
    send waits up to about 20 seconds, logs a warning and drops the message.
    `wait_for_response` then returns `None`. Test for `None` before you read `.data`.

---

## ovos-agentic-loop Toolboxes

The built-in toolboxes are listed on [Agentic Loops](agentic-loop.md#built-in-toolboxes).

Wire them into a persona. Install the loop with the `web` extra, which `ovos-web-search-tools`
needs:

```bash
pip install -U --pre 'ovos-agentic-loop[web]' ovos-openai-plugin ovos-persona
```

```json
{
  "name": "researcher",
  "handlers": ["ovos-react-loop"],
  "ovos-react-loop": {
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
      "api_url": "http://localhost:11434/v1",
      "model": "qwen2.5:7b",
      "allow_system_prompts": true
    },
    "toolboxes": ["ovos-math-tools", "ovos-web-search-tools"]
  }
}
```

---

## Exposing Tools over MCP / UTCP

The Persona Server can bridge any installed ToolBox plugin to MCP and UTCP clients. See [Use persona tools over MCP and UTCP](ai-agent-persona-tools.md).

### Function calling: client-side vs server-side tools

The [Persona Server](persona-server.md#function-calling-who-executes-what) can offer a model two
different kinds of tools in the same request, and only one of them is a `ToolBox`:

- **Client-side tools** are whatever the API caller put in the request's `tools` field. The
  caller executes them itself; the server only relays the model's `tool_calls`.
- **Server-side tools** come from every `ToolBox` plugin (documented here) that is installed in
  the environment of the server. The persona file does not filter them. A persona with a
  tool-capable chat engine gets all of them on the OpenAI chat route,
  `/openai/v1/chat/completions`. The server executes these tools in a bounded agentic loop. The
  [Persona Server](persona-server.md#function-calling-who-executes-what) page lists the two cases
  in which such a call reaches the client. Install only the toolboxes that each client can use.

If a client tool shares a name with an installed `ToolBox` tool, the server tool wins. The server
drops the duplicate before the model sees it. Give tools specific names (`search_local_docs`, not
`search`) to avoid the collision.

### Consuming an external MCP or UTCP server as a ToolBox

[`ovos-tool-adapters`](https://github.com/OpenVoiceOS/ovos-tool-adapters) ships two `opm.agents.toolbox` plugins that bridge an *external* tool server
into the `ToolBox` interface, so a persona can call it like any native toolbox:

| Plugin ID | Package | Bridges |
|---|---|---|
| `ovos-mcp-toolbox` | `ovos-tool-adapters` | An MCP server, over the `stdio`, `sse`, or `http` transport |
| `ovos-utcp-toolbox` | `ovos-tool-adapters` | A UTCP-manual-advertising HTTP server |

```bash
pip install -U --pre 'ovos-tool-adapters[mcp]'     # for ovos-mcp-toolbox
pip install -U --pre 'ovos-tool-adapters[utcp]'    # for ovos-utcp-toolbox
```

Each takes its own config section, keyed by plugin name **inside the loop's section**, beside
`toolboxes`. The loop passes `config["<plugin name>"]` from its own section to each toolbox, so a
section at the top level of the persona never reaches the loop's adapter. The
[Persona Server](persona-server.md) is the exception: it loads every installed toolbox and reads
its section from the top level of the default persona. For
`ovos-mcp-toolbox`, `transport` selects the connection kind: `stdio` needs `command` (and `args`),
`sse` and `http` need a `url`:

```json
{
  "name": "researcher",
  "handlers": ["ovos-react-loop"],
  "ovos-react-loop": {
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
      "api_url": "http://localhost:11434/v1",
      "model": "qwen2.5:7b",
      "allow_system_prompts": true
    },
    "toolboxes": ["ovos-mcp-toolbox"],
    "ovos-mcp-toolbox": {
      "transport": "stdio",
      "command": "uvx",
      "args": ["mcp-server-fetch"]
    }
  }
}
```

`ovos-utcp-toolbox` takes a `utcp_config` whose `manual_call_templates` list names each UTCP
manual. See [Give a persona MCP and UTCP tools](ai-agent-persona-uses-tools.md).

!!! warning "A ToolBox that fails to connect serves zero tools, silently"
    If the bridged server cannot be reached, or its config is wrong, the failure surfaces during
    plugin discovery as a logged warning or error. The caller sees no error. The persona keeps
    running and answers normally — it just offers no tools at all. If a persona that should have
    tools behaves as if it has none, check the server log for an `MCPToolBox` or `UTCPToolBox`
    message before assuming the model is refusing to call anything.

---

## Available ToolBoxes

These `opm.agents.toolbox` plugins each wrap one knowledge source as a set of callable
`AgentTool` functions. Call them directly with `ToolBox.call_tool(name, kwargs)`, or over the
bus. With `ovos-plugin-manager` 3.0.1a1 or later, send `ovos.persona.tools.call` with the data
`{toolbox_id, name, kwargs}`. With an earlier prerelease, send
`ovos.persona.tools.<toolbox_id>.call` with the data `{name, kwargs}`. `ovos-wikipedia-plugin`
1.1.2a5 requires `ovos-plugin-manager` below 3.0.0, so an environment that contains it has only
the second topic. A bus call gets an answer only when a process loads the toolbox with a bus,
for example the [PHAL tools plugin](#phal-bus-provider).

| Plugin ID | Tools | Package | API key |
|---|---|---|---|
| `ovos-wikipedia-tools` | `search_wikipedia` | [`ovos-wikipedia-plugin`](https://github.com/OpenVoiceOS/ovos-wikipedia-plugin) | None, public Wikipedia REST API |
| `ovos-ddg-tools` | `search_duckduckgo`, `duckduckgo_infobox`, `duckduckgo_image` | [`ovos-ddg-plugin`](https://github.com/OpenVoiceOS/ovos-ddg-plugin) | None, DuckDuckGo Instant Answer API |
| `ovos-wolfram-alpha-tools` | `search_wolfram_alpha` | [`ovos-wolfram-alpha-plugin`](https://github.com/OpenVoiceOS/ovos-wolfram-alpha-plugin) | Required, a free appid from developer.wolframalpha.com, set as `appid` in the plugin config |
| `ovos-wordnet-tools` | `define_word`, `word_relations` | [`ovos-wordnet-plugin`](https://github.com/OpenVoiceOS/ovos-wordnet-plugin) | None, local `wn` (Open English WordNet) corpus, auto-downloaded |

Skills are a natural place for more of these — weather, date and time, the ISS tracker — but
none of those skills registers an `opm.agents.toolbox` entry point.

The [agentic loop](agentic-loop.md) bundles its own toolboxes (`ovos-filesystem-tools`,
`ovos-shell-tools`, `ovos-web-search-tools`, `ovos-clock-tools`, `ovos-math-tools`,
`ovos-skill-md-toolbox`). See that page for those.

## Available Chat Engines

The OpenVoiceOS-org `opm.agents.chat` plugins are:

- `ovos-openai-plugin`
- `ovos-gguf-plugin`
- `ovos-messagebus-chat-plugin` (entry point `ovos-messagebus`)
- `ovos-solver-aiml-plugin`
- `ovos-solver-rivescript-plugin`
- `ovos-solver-failure-plugin`
- the `ovos-agentic-loop` reasoning loops
- `ovos-a2a-solver-plugin` (entry point `ovos-a2a-solver`), documented on
  [Answer through a remote A2A agent](ai-agent-a2a-solver.md)

See the [Agent Plugins catalog](agent-plugins.md#plugin-catalog). This manual only documents
plugins backed by an OpenVoiceOS-org repo.

## Testing Tool Calling Without a GPU

Reviewing tool-calling code needs a model that reliably *emits* tool calls, not necessarily a
smart one. A small CPU-only model under [llama.cpp](https://github.com/ggml-org/llama.cpp)'s
own OpenAI-compatible server is enough to exercise the whole path — server discovers tools,
model requests one, caller or server executes it — without a GPU:

```bash
llama-server -m Qwen3-0.6B-Q4_K_M.gguf --jinja -c 8192
```

Qwen3-0.6B at Q4_K_M quantization is a roughly 380 MB download. The `--jinja` flag turns on the
model's chat template. Where the template is off, the server produces no
`tool_calls` at all, and every tool-calling test degrades into an ordinary plain-text
conversation instead of failing loudly.

Point a persona at the running server with the OpenAI-compatible chat engine:

```json
{
  "name": "tool-test",
  "handlers": ["ovos-chat-openai-plugin"],
  "ovos-chat-openai-plugin": {
    "api_url": "http://localhost:8080/v1"
  }
}
```

Save this persona as `tool-test.json` and run it in the [Persona Server](persona-server.md), which
offers the installed toolboxes to the model:

```bash
pip install -U --pre ovos-persona-server ovos-openai-plugin ovos-wordnet-plugin
ovos-persona-server --persona tool-test.json
```

Send the requests to `/openai/v1/chat/completions` on port `8337`. The `ovos-persona` voice
pipeline passes no tools to a chat engine, so a persona with only a chat engine gets no tools
there.

Port `8080` here is `llama-server`'s default, which is also the documented default port of
[`ovos-stt-server`](stt-server.md) — if both run on the same host, start one of them on a
different port (`llama-server --port 8081` and adjust `api_url` to match).

!!! warning "Entry-point name vs. package name"
    The entry point is **`ovos-chat-openai-plugin`**, not the package name
    (`ovos-openai-plugin`, `pip install -U --pre ovos-openai-plugin`). Writing the package name into
    `handlers` instead of the entry-point name raises `ImportError: 'ovos-openai-plugin' not
    installed` — which reads like the package genuinely isn't installed, when the actual problem
    is the wrong key.

---
**Read next:** [AI Agents: MCP, UTCP and A2A](ai-agents.md)
**Related:** [Agentic Loop Architectures](agentic-loop.md) · [Agent Engine Types](agent-plugins.md)

**How-to:** [Write a tool plugin](ai-agent-tool-plugin.md) · [Share tools on the messagebus](ai-agent-bus-tools.md)
