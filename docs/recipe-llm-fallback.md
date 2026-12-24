# Fallback + LLM: delegating unmatched utterances to an agent engine
<!-- agent-hint
covers: FallbackSkill recipe that sends unmatched utterances to a solver plugin or a chat engine
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/fallback.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/fallback_service.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/solvers.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/agents.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/chat.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: fallbacks.md
-->

!!! abstract "In a nutshell"
    You build a `FallbackSkill` that hands an unmatched utterance to a language model plugin as a last resort. It calls `register_fallback` with a high priority number, so that it is tried late.

**When you'd want this:** every intent-matching skill has had its turn and none of them understood the utterance. Instead of a flat "sorry, I don't understand," hand it to a language-model-backed plugin and speak whatever it comes back with.

!!! warning "Alpha channel only"
    The prerelease of `ovos-openai-plugin` registers no solver, so this skill finds no plugin
    there and answers nothing. On the prerelease channel, load a chat engine in the skill instead.
    The chat engine version of the skill is below the solver settings. See
    [the skill developer FAQ](skill-dev-faq.md#can-i-use-an-llm-inside-my-skill).

Install a solver plugin, here [`ovos-openai-plugin`](https://github.com/OpenVoiceOS/ovos-openai-plugin):

```bash
pip install ovos-openai-plugin
```

Then write the skill:

```python
from ovos_plugin_manager.templates.solvers import QuestionSolver
from ovos_workshop.skills.fallback import FallbackSkill


class LLMFallbackSkill(FallbackSkill):
    def initialize(self):
        # the entry point name of a solver plugin.
        # find_question_solver_plugins lists the opm.solver.question plugins,
        # and those in the legacy neon.plugin.solver group
        from ovos_plugin_manager.solvers import find_question_solver_plugins
        plugin_id = self.settings.get("solver_plugin", "ovos-solver-openai-plugin")
        plugins = find_question_solver_plugins()
        if plugin_id not in plugins:
            self.log.warning(f"solver plugin '{plugin_id}' not installed, "
                              "falling back to a plain 'I don't understand'")
            self.solver = None
        else:
            # the OpenAI solver raises ValueError when its config has no "key"
            solver_class = plugins[plugin_id]
            self.solver: QuestionSolver = solver_class(config=self.settings.get("solver_config", {}))

        # broad catch-all: let every more specific fallback/skill go first
        self.register_fallback(self.handle_fallback, 90)

    def can_answer(self, message):
        # required abstract method: a cheap yes/no before handle_fallback runs
        return self.solver is not None

    def handle_fallback(self, message):
        utterance = message.data["utterance"]
        if self.solver is None:
            return False
        answer = self.solver.get_spoken_answer(utterance, lang=self.lang)
        if answer:
            self.speak(answer)
            return True
        # no other fallback runs after this one, so report the failure here
        self.speak_dialog("no.answer")
        return False
```

Put the failure sentence in `locale/en-US/no.answer.dialog`, with one file for each language that
the skill supports.

Put the solver settings in the `settings.json` of the skill. `key` is required, also for a local
server that does not check it:

```json
{
  "solver_plugin": "ovos-solver-openai-plugin",
  "solver_config": {
    "api_url": "https://api.openai.com/v1",
    "key": "sk-...",
    "system_prompt": "You are a helpful assistant. Give short answers."
  }
}
```

If the `solver_config` of the OpenAI solver has no `key`, `initialize()` raises `ValueError` and
the skill does not load. The skill reads these settings in `initialize()` only, so restart
[`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) after you change them. See
[Skill Settings](skill-settings.md).

The OpenAI solver keeps the question and answer pairs in memory and sends the last 3 with each
request. The skill has one solver, so all users of the device share this memory. Set
`"enable_memory": false` in `solver_config` to switch it off. `memory_size` sets the number of pairs
that it sends, and must be `1` or more: with `0`, the solver sends all the pairs.

!!! warning "Alpha channel only"
    On the prerelease channel, the skill loads a chat engine. Install the prerelease of the plugin:

    ```bash
    pip install -U --pre ovos-openai-plugin
    ```

    ```python
    from ovos_plugin_manager.agents import find_chat_plugins
    from ovos_plugin_manager.templates.agents import AgentMessage, MessageRole
    from ovos_workshop.skills.fallback import FallbackSkill


    class LLMFallbackSkill(FallbackSkill):
        def initialize(self):
            plugin_id = self.settings.get("chat_engine", "ovos-chat-openai-plugin")
            engine_class = find_chat_plugins().get(plugin_id)
            if engine_class is None:
                self.log.warning(f"chat engine '{plugin_id}' is not installed")
                self.engine = None
            else:
                self.engine = engine_class(config=self.settings.get("engine_config", {}))
            self.register_fallback(self.handle_fallback, 90)

        def can_answer(self, message):
            return self.engine is not None

        def handle_fallback(self, message):
            question = AgentMessage(role=MessageRole.USER, content=message.data["utterance"])
            answer = self.engine.continue_chat([question], lang=self.lang).content
            if answer:
                self.speak(answer)
                return True
            self.speak_dialog("no.answer")
            return False
    ```

    The `settings.json` of this skill holds the engine settings under `engine_config`: `api_url`,
    `key`, `model` and `system_prompt`. A local server that does not check keys needs no `key`.
    The skill sends one message for each question, so the engine gets no earlier questions.
    See [OpenAI Agent Plugin](openai-plugin.md) and [Release Channels](release-channels.md).

### Moving parts

- `can_answer(message)` is a **required** method of [`FallbackSkill`](https://github.com/OpenVoiceOS/ovos-workshop): a cheap capability check the service can ask before committing to your handler. Returning whether the plugin loaded is enough here. A skill without this method never answers as a fallback. See [Fallback Skill](fallbacks.md) for the effect of a missing `can_answer` on each release channel.
- A `FallbackSkill` subclass calls `self.register_fallback(handler, priority)` in `initialize()`. The [fallback pipeline](fallback-pipeline.md) sends the utterance to one skill only. It takes the skills whose `can_answer` returned `True`, and picks the one with the lowest priority number. `handler` returns `True` if it produced an answer and `False` if it did not. `False` does not pass the utterance to the next fallback skill, so the handler must speak its own failure reply. Priority `90` is a high number, so willing fallback skills with a lower number get the utterance first. While this skill says that it can answer, a catch-all at priority `100` does not get the utterance. See [Fallback Skill](fallbacks.md) for the recommended priority tiers.
- `QuestionSolver.get_spoken_answer(query, lang=None, units=None)` is the common template every question-answering solver plugin implements. A plugin is just a Python entry point (`opm.solver.question`) you load by id through [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager), the same plugin-discovery pattern used everywhere else in OVOS.

    !!! warning "Alpha channel only"
        The prerelease of `ovos-plugin-manager` deprecates `ovos_plugin_manager.templates.solvers` (including the `QuestionSolver` used above) in favor of `ovos_plugin_manager.templates.agents.AbstractAgentEngine` and the `opm.agents.*` entry point groups. The stable release does not have `AbstractAgentEngine`. A plugin you write for the prerelease channel should target the agent API. See [Deprecated Solver Types](agent-plugins.md#deprecated-solver-types) for the full migration table and what each agent type replaces.

- The answer goes to `self.speak(text)` (a raw string), not to `self.speak_dialog(...)`, because the LLM's answer is not a template. It is already the exact sentence to say.

!!! tip "Full production example"
    [`ovos-skill-wolfie`](https://github.com/OpenVoiceOS/ovos-skill-wolfie) and [`ovos-skill-ddg`](https://github.com/OpenVoiceOS/ovos-skill-ddg) are real `FallbackSkill` skills that pair the `@fallback_handler` decorator with `@common_query`, so they can answer both as a last-resort fallback and as a ranked candidate earlier in the pipeline. The [Common Query pipeline](cq-pipeline.md) is not in the default pipeline, so add its stage to use the ranked candidates. [`ovos-skill-fallback-unknown`](https://github.com/OpenVoiceOS/ovos-skill-fallback-unknown) is the canonical catch-all, registered at priority 100. Priority decides which willing skill gets the utterance: the lowest number wins. 100 is the terminal tier, so the catch-all runs only when no fallback skill with a lower number says that it can answer.

---
**Read next:** [Skill Cookbook](skill-cookbook.md)
**Related:** [Fallback Skill](fallbacks.md) · [Fallback Pipeline](fallback-pipeline.md) · [OpenAI Agent Plugin](openai-plugin.md) · [Personas](personas.md) · [Deprecated Solver Types](agent-plugins.md#deprecated-solver-types) · [Common Query Framework](common-query.md)

*Source code: [ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop), [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager), [ovos-openai-plugin](https://github.com/OpenVoiceOS/ovos-openai-plugin).*
