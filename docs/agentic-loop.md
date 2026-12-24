# Agentic Loop Architectures

<!-- agent-hint
covers: The eight agentic loop plugins of ovos-agentic-loop, their config keys, the built-in toolboxes, and SKILL.md and AGENTS.md support.
source: OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/base.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/react.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/native_toolcall.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/plan_execute.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/reflexion.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/self_ask.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/critic.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/chain_of_thought.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/tree_of_thoughts.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/skills/toolbox.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/skills/loader.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/context/agents_md.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/tools/filesystem.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/tools/shell.py, OpenVoiceOS/ovos-agentic-loop:ovos_agentic_loop/tools/math.py, OpenVoiceOS/ovos-agentic-loop:pyproject.toml, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/chat.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/agent_tools.py, OpenVoiceOS/ovos-tool-adapters:pyproject.toml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: tool-plugins.md
-->

!!! abstract "In a nutshell"
    Normally an AI answers in one shot. An "agentic loop" lets it work more like a person solving a problem: think a little, take an action (such as looking something up), see the result, then think again, repeating until it has a good answer. OVOS ships several ready-made styles of that step-by-step reasoning, each suited to different kinds of tasks. The "tools" it can reach for are described in [Tool Plugins](tool-plugins.md). See the [Glossary](glossary.md) for unfamiliar terms.

??? info "📐 Formal specification"
    These loops run *inside* a **persona**, and a persona is a formal pipeline
    role:
    **[OVOS-PERSONA-1 — Persona Pipeline Plugin](https://github.com/OpenVoiceOS/architecture/blob/dev/persona.md)**
    defines a persona as a **complete conversational agent**, summonable as a
    first-class pipeline stage. When the active persona (selected by
    `session.persona_id`) is reached, it claims the utterance and generates the
    response, exactly the slot the agentic brains below fill. For the
    full set see the **[spec index](architecture-specs.md)**.

[ovos-agentic-loop](https://github.com/OpenVoiceOS/ovos-agentic-loop) implements eight agentic reasoning patterns as standard OPM `ChatEngine` plugins. Each pattern wraps a configurable inner LLM, the brain, in a reasoning procedure for OVOS personas. The ReAct, native tool-call, plan-and-execute, reflexion, self-ask and critic loops can call tools from `ToolBox` plugins. The chain-of-thought and tree-of-thoughts loops use no tools.

The default pattern, `ovos-react-loop`, alternates thinking and acting until it has an answer
or hits `max_iterations`:

```mermaid
stateDiagram-v2
    [*] --> Think
    Think --> ToolCall: brain decides a tool is needed
    ToolCall --> Observe: ToolBox runs the call
    Observe --> Think: result fed back into context
    Think --> Answer: brain has enough to reply
    Answer --> [*]
```

*Diagram:* The loop starts at Think and ends at Answer, branching to a ToolCall and Observe cycle whenever the brain decides a tool is needed before it has enough to reply.

!!! tip "Which loop should I pick?"
    - Just need the model to use a tool and answer? Start with **`ovos-react-loop`**. It's the
      general-purpose default, and every other loop is a variation for a specific need.
    - Your model's API supports native `tool_calls` (most modern hosted LLMs)? Use
      **`ovos-native-toolcall-loop`** instead. It does the same job with less prompt overhead.
      It falls back to the ReAct text loop only when the brain plugin does not declare native
      tool support. [`ovos-chat-openai-plugin`](openai-plugin.md) always declares it. With that
      brain, use `ovos-react-loop` for a model that cannot call tools.
    - Multi-step task where doing the steps in the wrong order matters (e.g. booking a trip)?
      Use **`ovos-plan-execute-loop`** to plan up front, then execute.
    - The model's first attempt is often wrong and could improve on a second pass? Use
      **`ovos-reflexion-loop`** (self-critique + retry) or **`ovos-critic-loop`** (verify factual
      claims specifically).
    - The question is really several smaller questions bundled together ("who directed the movie
      that won best picture the year X was born?")? Use **`ovos-self-ask-loop`**.
    - Pure reasoning with no tools involved (math, logic puzzles)? Use
      **`ovos-chain-of-thought-loop`**.
    - Open-ended exploration where several candidate solution paths are worth comparing before
      committing? Use **`ovos-tree-of-thoughts-loop`**. It is the most expensive option, so
      reserve it for problems where a single reasoning path is unreliable.

---

## Installation

```bash
pip install -U --pre ovos-agentic-loop

# The brain that the configuration example uses
pip install -U --pre ovos-openai-plugin

# Optional: web search support
pip install -U --pre 'ovos-agentic-loop[web]'
```

!!! warning "Alpha channel only"
    Install the package with `--pre`. The stable release does not load the brain from the
    configuration, and it does not have `ovos-native-toolcall-loop`.

---

## Loop Architectures

Each is registered under `opm.agents.chat` via a thin `factory.py` subclass
(`<Name>EnginePlugin`) of the implementation class listed below:

| Entry point | Implementation class | Best for |
|---|---|---|
| `ovos-react-loop` | `ReActLoopEngine` | General tool-using Q&A |
| `ovos-native-toolcall-loop` | `NativeToolCallEngine` | Tool-using Q&A with brains that expose native `tool_calls` (falls back to the ReAct text loop otherwise) |
| `ovos-plan-execute-loop` | `PlanAndExecuteEngine` | Multi-step tasks requiring an upfront plan |
| `ovos-reflexion-loop` | `ReflexionEngine` | Tasks requiring self-critique and retry |
| `ovos-self-ask-loop` | `SelfAskEngine` | Compositional questions needing sub-questions |
| `ovos-chain-of-thought-loop` | `ChainOfThoughtEngine` | Reasoning without tools (math, logic) |
| `ovos-critic-loop` | `CRITICEngine` | Factual tasks requiring claim verification |
| `ovos-tree-of-thoughts-loop` | `TreeOfThoughtsEngine` | Exploration-heavy problems (beam search) |

---

## Configuration

Loop engines share a config envelope, but the step budget is per loop: `max_iterations` is
read by the ReAct, Reflexion, and NativeToolCall loops (NativeToolCall inherits it from
ReAct). The plan-and-execute, critic, self-ask and tree-of-thoughts loops have their own
budget keys, listed below. The chain-of-thought loop makes one model call and has no budget.
It takes an optional `system_prompt` key, which it puts before its step-by-step instruction.

```json
{
  "name": "MyAgent",
  "handlers": ["ovos-react-loop"],
  "ovos-react-loop": {
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
      "api_url": "http://localhost:11434/v1",
      "model": "qwen2.5:7b",
      "allow_system_prompts": true
    },
    "toolboxes": ["ovos-math-tools", "ovos-web-search-tools", "ovos-clock-tools"],
    "max_iterations": 10
  }
}
```

`api_url` is the `/v1` base of the endpoint; the plugin appends `/chat/completions` itself, so do not include that suffix. Set `model` to a model that your server serves. Without it, the plugin asks for `gpt-4o-mini`.

Set `allow_system_prompts` to `true`. Most loops send their instructions as system messages, and the ReAct loop sends its tool list this way. [`ovos-chat-openai-plugin`](openai-plugin.md) removes system messages unless this key is `true`. The model then does not see the tool list.

| Key | Description |
|-----|-------------|
| `brain` | OPM entry point of the inner `ChatEngine` |
| `toolboxes` | List of OPM `ToolBox` entry points to load |
| `max_iterations` | Maximum reasoning steps before forced conclusion. **ReAct, Reflexion, and NativeToolCall** (inherited from ReAct); the other loops ignore it |

The `brain`'s own plugin config (here `ovos-chat-openai-plugin`) is nested *inside* the loop's own block (`ovos-react-loop`), not at the persona root: the loop engine loads it with `config.get(brain_id, {})` read from its own config, so the brain is a sub-plugin resolved in the loop's namespace rather than the persona's.

### Per-loop limits

Beyond the shared `max_iterations`, several loops read their own budget keys from
the engine config (each defaults if unset):

| Loop | Key | Default | Meaning |
|---|---|---|---|
| `ovos-reflexion-loop` | `max_reflections` | `3` | Reflection episodes before returning the last answer |
| `ovos-plan-execute-loop` | `max_step_iterations` | `5` | Tool-call cycles per plan step |
| `ovos-plan-execute-loop` | `max_steps` | `10` | Plan steps executed |
| `ovos-critic-loop` | `max_critique_rounds` | `2` | Critique → verify → revise rounds |
| `ovos-self-ask-loop` | `max_follow_ups` | `8` | Sub-questions before forcing a final answer |
| `ovos-tree-of-thoughts-loop` | `n_branches` | `3` | Candidate thoughts generated per step |
| `ovos-tree-of-thoughts-loop` | `beam_width` | `2` | Branches kept after evaluation |
| `ovos-tree-of-thoughts-loop` | `max_depth` | `4` | Reasoning depth before forcing an answer |

`ovos-self-ask-loop` and `ovos-critic-loop` send a tool one plain string, as `query`, `q` or
`text`. Give them a tool that accepts this argument, such as `web_search`.
`get_current_datetime` takes no argument, so it also runs. The math, filesystem, shell and
`SKILL.md` tools need other arguments and do not work with these two loops.
`ovos-self-ask-loop` can send a follow-up question to the first tool of the first toolbox, so
put the search toolbox first in `toolboxes`.

---

## Built-in Toolboxes

| Entry point | Class | Tools |
|---|---|---|
| `ovos-math-tools` | `MathToolBox` | `evaluate_expression`, `unit_convert`, `statistics_summary`, `solve_equation` |
| `ovos-filesystem-tools` | `FileSystemToolBox` | `read_file`, `write_file`, `list_directory`, `search_in_files`, `find_files` |
| `ovos-shell-tools` | `ShellToolBox` | `run_command` (disabled by default; requires `allow_shell: true`) |
| `ovos-web-search-tools` | `WebSearchToolBox` | `web_search` (requires `ovos-agentic-loop[web]`) |
| `ovos-clock-tools` | `ClockToolBox` | `get_current_datetime` |
| `ovos-skill-md-toolbox` | `SkillMDToolBox` | One tool per installed `SKILL.md` |

---

## SKILL.md Integration

The `ovos-skill-md-toolbox` toolbox finds the `SKILL.md` files that installed packages ship, and makes one agent tool from each file. The `name` frontmatter field becomes the tool name: it is lowercased, each run of characters other than a-z and 0-9 becomes one `_`, and `_` at the ends is removed (`my-skill` becomes `my_skill`). The toolbox skips a file without a `name` or a `description` field. Write each frontmatter value on one line. The body becomes the system prompt for a sub-LLM call:

```markdown
---
name: my-skill
description: Does something useful.
---
You are a helpful assistant specialised in...
```

A package can also declare its file in the `opm.agents.skill_md` entry point group. The `extra_skill_md_paths` key of the toolbox adds more files.

Add `ovos-skill-md-toolbox` to `toolboxes` to load these tools. They can run with `ovos-react-loop` and `ovos-native-toolcall-loop`, which give their brain to the toolbox. With the other loops loaded from a persona file, a `SKILL.md` tool does not run. The body is a system message, so set `allow_system_prompts` to `true`.

The toolbox adds no tool to the tool list at load time. With `ovos-react-loop` and `ovos-native-toolcall-loop`, the model does not see the `SKILL.md` tools until the loop searches this toolbox for a tool name. With these two loops, a persona file that lists only `ovos-skill-md-toolbox` therefore gives the model no tool.

---

## AGENTS.md Context Management

`AgentsMDContextManager` assembles system prompts from `AGENTS.md` files at runtime:

```python
from ovos_agentic_loop.context.agents_md import AgentsMDContextManager

ctx = AgentsMDContextManager({
    "agents_md_sources": ["auto"],          # auto-discover from installed packages
    "include_sections": ["Rules", "Style"], # filter to specific headings
})
messages = ctx.build_conversation_context(utterance, session_id="s1")
```

It also registers as an OPM plugin, entry point `ovos-agents-md-context-plugin` in the `opm.agents.memory` group. To use it in a [persona](personas.md), name it in the `memory_module` key at the top level of the persona file. Put its settings at the top level too:

```json
{
  "name": "ProjectAgent",
  "handlers": ["ovos-react-loop"],
  "memory_module": "ovos-agents-md-context-plugin",
  "ovos-agents-md-context-plugin": {
    "include_sections": ["Rules", "Style"]
  },
  "ovos-react-loop": {
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
      "api_url": "http://localhost:11434/v1",
      "model": "qwen2.5:7b",
      "allow_system_prompts": true
    }
  }
}
```

The `AGENTS.md` prompt is a system message, so `ovos-chat-openai-plugin` needs `allow_system_prompts: true`. See [Persona Memory](persona-memory.md).

---

## Security Notes

- `ShellToolBox`: `allow_shell` defaults to `false`. Only enable with fully-trusted LLMs. Commands are passed directly to `/bin/sh`.
- `FileSystemToolBox`: set `root_path` to the directory that the agent works in. This is not a sandbox. If you do not trust the model, isolate the process with a separate user or a container.
- `MathToolBox`: `evaluate_expression` parses its input with `ast.parse` and an allowlist. The toolbox is not a sandbox. Load it only when you trust the model and its input.

### Toolbox security keys

The settings of a toolbox go inside the section of the loop, beside `toolboxes`, under the entry point name of the toolbox. The loop ignores a section at the top level of the persona file.

| Toolbox | Key | Default | Effect |
|---|---|---|---|
| `FileSystemToolBox` | `root_path` | `"."` | Base directory of the file tools. It is not a security boundary |
| `FileSystemToolBox` | `allow_write` | `true` | When `false`, `write_file` is disabled (read-only agent) |
| `ShellToolBox` | `allow_shell` | `false` | Must be `true` for `run_command` to execute at all |
| `ShellToolBox` | `allowed_commands` | `[]` | When non-empty, the command string must start with one of these entries. It is a filter against mistakes, not a security boundary |
| `ShellToolBox` | `max_timeout` | `120` | Upper bound (seconds) the per-call `timeout` is capped to |

A persona with read-only file tools:

```json
{
  "name": "FileReader",
  "handlers": ["ovos-react-loop"],
  "ovos-react-loop": {
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
      "api_url": "http://localhost:11434/v1",
      "model": "qwen2.5:7b",
      "allow_system_prompts": true
    },
    "toolboxes": ["ovos-filesystem-tools"],
    "ovos-filesystem-tools": {
      "root_path": "/srv/agent",
      "allow_write": false
    }
  }
}
```

---

## External Tool Servers

Use [`ovos-tool-adapters`](https://github.com/OpenVoiceOS/ovos-tool-adapters) to connect an MCP server (`ovos-mcp-toolbox`) or a UTCP manual (`ovos-utcp-toolbox`) to the loop as a `ToolBox`. Install it with `pip install -U --pre 'ovos-tool-adapters[mcp,utcp]'`. See [Give a persona MCP and UTCP tools](ai-agent-persona-uses-tools.md).

---

---
**Read next:** [Agent Tool Plugins](tool-plugins.md)
**Related:** [Agent Engine Types](agent-plugins.md) · [Building Agent Plugins](building-agent-plugins.md) · [AI Agents: MCP, UTCP and A2A](ai-agents.md) · [Personas & PersonaService](personas.md)
