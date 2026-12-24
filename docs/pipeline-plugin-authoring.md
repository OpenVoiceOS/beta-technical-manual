# Writing a Pipeline Plugin
<!-- agent-hint
covers: writing a pipeline plugin: the base classes, IntentHandlerMatch, packaging, pipeline IDs and unit tests
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/pipeline.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/pipeline.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/dispatcher.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/session.py, OpenVoiceOS/architecture:pipeline-1.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: pipelines-overview.md
-->

!!! abstract "In a nutshell"
    A pipeline plugin is a checkpoint you write yourself: a small class with one job, deciding whether it understands an utterance and, if so, handing back a match. The guide below walks through building one, from the base classes to packaging and testing it without a running OVOS instance. For the built-in stages and how to order them, see [Pipelines Overview](pipelines-overview.md).

A pipeline plugin implements one `match(utterances, lang, message)` call. (The shipped base classes pass the full utterance `Message` as the third argument; the [PIPELINE-1 spec](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md) prescribes the extracted `session` carrier there instead — a known divergence. Get the session with `SessionManager.get(message)`, from `ovos_bus_client.session`.) Pick your base class by shape:

*   **`PipelinePlugin`**: a single-tier plugin. It exposes one bare pipeline ID and implements `match()` directly. Use this for stages like converse or common query.
*   **`ConfidenceMatcherPipeline`**: a `PipelinePlugin` subclass for plugins with high/medium/low tiers, like Adapt and Padatious. OVOS derives the `-high`/`-medium`/`-low` pipeline IDs from your single registered plugin at runtime. See [Pipeline IDs vs. plugins](pipelines-overview.md#pipeline-ids-vs-plugins) on the overview page.

Both classes come from `ovos_plugin_manager.templates.pipeline` in [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager). [ovos-core](https://github.com/OpenVoiceOS/ovos-core) loads and calls the plugins: see [Intent Service](intent-service.md). Register your plugin under the `opm.pipeline` entry-point group. Add an optional matching `opm.pipeline.config` group for config metadata. This is the same pattern used by [transformer and agent plugins](building-agent-plugins.md).

---

## The `ConfidenceMatcherPipeline` contract

Don't override `match()` on `ConfidenceMatcherPipeline`. The base class already implements it: it tries `match_high`, then `match_medium`, then `match_low`, and returns the first non-`None` result. You implement the three tier methods instead. All three, and `match()` on a plain `PipelinePlugin`, share one signature:

```python
def match_high(self, utterances: List[str], lang: str, message: Message) -> Optional[IntentHandlerMatch]:
    ...
```

Return `None` when your plugin does not want to claim the utterance. Return an `IntentHandlerMatch` when it does.

!!! warning "Alpha channel only"
    `ovos-core` 3.7.0a1 and later limits the time of each match call. The limit is `intents.<plugin id>.match_timeout`, else `intents.match_timeout`, with a default of 10 seconds. A call that takes longer counts as `None`. See [Intent pipeline limits](core.md#intent-pipeline-limits).

`IntentHandlerMatch` fields:

*   `match_type`: the message type of the dispatch that `ovos-core` sends. Use `<skill_id>:<intent_name>` (OVOS-PIPELINE-1 §7). The skill, or the plugin itself, must have a handler for this message type.
*   `match_data`: a dictionary that `ovos-core` merges into the data of the dispatch message. Always set it. Use `{}` when you have no data: with `None`, `ovos-core` discards the match.
*   `skill_id`: the component that handles the match.
*   `utterance`: the candidate string that matched.
*   `lang`: the BCP-47 tag of the language that the plugin matched the utterance in (OVOS-PIPELINE-1 §4.1). The plugin sets it, and ovos-core does not fill it in. It is `None` when the plugin does not set it. The stable `ovos-plugin-manager` does not have this field: see the alpha warning in [Packaging](#packaging).
*   `updated_session`: the session changes that your plugin makes during the match (OVOS-PIPELINE-1 §4.2). Make a copy with `copy.deepcopy(SessionManager.get(message))`, change the copy, and return the copy in this field. Do not change the original session object. Keep the same `session_id`. Do not change the [deployment-owned fields](session.md#deployment-owned-fields): they belong to the deployment, not to a match.

!!! warning "Alpha channel only"
    `ovos-core` 3.2.4a1 and later ignores an `updated_session` that has a different `session_id`, and logs an error.

    `ovos-core` 3.2.9a1 and later uses the intent name, the part of `match_type` after `:`, to control skill activation. OVOS-PIPELINE-1 §7.3 reserves the names `converse`, `response`, `stop`, `common_query` and `fallback`. For the first four names, `ovos-core` does not add the skill to `session.active_handlers` and does not send `{skill_id}.activate`. A `fallback` match activates the skill, as an ordinary intent does. Use a reserved name only for a match of that role.

    The stable `ovos-core` 2.1.1 activates the skill of each match that has a `skill_id`, unless the skill deactivated itself during that match round.

The constructor is `__init__(self, bus=None, config=None)`. This differs from the transformer templates: there is no `name` or `priority` argument. `self.bus` defaults to a `FakeBus()` when you pass none. A `FakeBus` needs no running message bus, so you can unit test a plugin standalone.

Pipeline plugins have no numeric priority field. Their order comes from the `pipeline` list of the session. The default of that list is the deployer's `intents.pipeline` config list. See [Pipeline Structure](pipelines-overview.md#pipeline-structure) on the overview page. First match wins.

---

## Minimal example

```python
from typing import List, Optional

from ovos_bus_client.message import Message
from ovos_plugin_manager.templates.pipeline import ConfidenceMatcherPipeline, IntentHandlerMatch

# toy heuristic: exact phrase at high confidence, substring at medium, never at low
PHRASES = {"turn off the lights": "lights.skill"}
KEYWORDS = {"lights": "lights.skill"}


class DemoPipeline(ConfidenceMatcherPipeline):
    def match_high(self, utterances: List[str], lang: str, message: Message) -> Optional[IntentHandlerMatch]:
        for utt in utterances:
            skill_id = PHRASES.get(utt.strip().lower())
            if skill_id:
                return IntentHandlerMatch(match_type=f"{skill_id}:exact", match_data={},
                                          skill_id=skill_id, utterance=utt, lang=lang)
        return None

    def match_medium(self, utterances: List[str], lang: str, message: Message) -> Optional[IntentHandlerMatch]:
        for utt in utterances:
            for keyword, skill_id in KEYWORDS.items():
                if keyword in utt.lower():
                    return IntentHandlerMatch(match_type=f"{skill_id}:keyword", match_data={},
                                              skill_id=skill_id, utterance=utt, lang=lang)
        return None

    def match_low(self, utterances: List[str], lang: str, message: Message) -> Optional[IntentHandlerMatch]:
        return None
```

In this example, the skill `lights.skill` must handle the message types `lights.skill:exact` and `lights.skill:keyword`.

A single-tier `PipelinePlugin` looks the same, minus the three tiers: you implement `match()` directly instead of `match_high`/`match_medium`/`match_low`.

---

## Packaging

```toml
[project]
name = "ovos-demo-pipeline-plugin"
version = "0.0.1"
dependencies = ["ovos-plugin-manager>=3.2.0a1"]

[project.entry-points."opm.pipeline"]
ovos-demo-pipeline-plugin = "ovos_demo_pipeline_plugin:DemoPipeline"
```

!!! warning "Alpha channel only"
    `IntentHandlerMatch.lang` is in `ovos-plugin-manager` 3.2.0a1 and later. Install your package with `pip install -U --pre -e .`.

    The stable `ovos-core` 2.1.1 requires an `ovos-plugin-manager` version below 3.0.0. For a stable install, remove the version floor from `dependencies` and remove `lang=lang` from the example.

---

## Enable it

`ovos-core` loads each installed pipeline plugin, but calls it only when its pipeline ID is in the pipeline list. A `ConfidenceMatcherPipeline` has one ID for each tier: add each tier that must run. A plain `PipelinePlugin` has only the bare ID. `ovos-core` passes the `intents.<plugin id>` section of the configuration to the constructor as `config`.

Your `intents.pipeline` list replaces the default list, so keep the other stages that you use. This example is a short list:

```json
{
  "intents": {
    "pipeline": [
      "ovos-stop-pipeline-plugin-high",
      "ovos-converse-pipeline-plugin",
      "ovos-demo-pipeline-plugin-high",
      "ovos-demo-pipeline-plugin-medium",
      "ovos-fallback-pipeline-plugin-low"
    ],
    "ovos-demo-pipeline-plugin": {}
  }
}
```

---

## Test it without OVOS

```python
from ovos_bus_client.message import Message
from ovos_demo_pipeline_plugin import DemoPipeline

def test_demo_pipeline_matches_exact_phrase():
    plugin = DemoPipeline()  # no bus argument -> uses a default FakeBus()
    result = plugin.match_high(["turn off the lights"], "en-us", Message("recognizer_loop:utterance"))
    assert result is not None
    assert result.skill_id == "lights.skill"

def test_demo_pipeline_falls_through_to_medium():
    plugin = DemoPipeline()
    msg = Message("recognizer_loop:utterance")
    assert plugin.match_high(["check the lights"], "en-us", msg) is None
    result = plugin.match(["check the lights"], "en-us", msg)
    assert result is not None
    assert result.match_type == "lights.skill:keyword"
```

No running OVOS instance, bus, or skill is needed for either test.

---

## Verify discovery

`ovos_plugin_manager.pipeline.find_pipeline_plugins()` wraps the general `find_plugins(PluginTypes.PIPELINE)` helper. Confirm your entry point resolves after installing your package:

```python
from ovos_plugin_manager.pipeline import find_pipeline_plugins

assert "ovos-demo-pipeline-plugin" in find_pipeline_plugins()
```

---

## Related pages

Worked examples already in this manual:

*   Tiered `ConfidenceMatcherPipeline` plugins: [Adapt Pipeline](adapt-pipeline.md), [Padatious Pipeline](padatious-pipeline.md), [Stop Pipeline](stop-pipeline.md)
*   Single-tier `PipelinePlugin` plugins: [Converse Pipeline](converse-pipeline.md), [Common Query Pipeline](cq-pipeline.md)

---
**Read next:** [Building Your Pipeline](building-your-pipeline.md)
**Related:** [Pipelines Overview](pipelines-overview.md) · [Adapt Pipeline](adapt-pipeline.md) · [Padatious Pipeline](padatious-pipeline.md) · [Building Agent Plugins](building-agent-plugins.md)
