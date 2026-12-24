# Common Query Pipeline

<!-- agent-hint
covers: The Common Query pipeline stage: question detection, answer collection and selection, the reranker, configuration and bus events.
source: OpenVoiceOS/ovos-common-query-pipeline-plugin:ovos_commonqa/opm.py, OpenVoiceOS/ovos-common-query-pipeline-plugin:pyproject.toml, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-flashrank-reranker-plugin:ovos_flashrank_solver/__init__.py, OpenVoiceOS/ovos-m2v-pipeline:ovos_m2v_pipeline/__init__.py, OpenVoiceOS/architecture:common-query.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: common-query.md
-->

!!! info "Maturity: Stable ⬤⬤⬤⬤◯"
    Established and production-ready, actively maintained. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    When you ask a general-knowledge question like "who wrote Hamlet?", the Common Query pipeline asks all your installed knowledge skills (Wikipedia, Wolfram Alpha, and so on) the same question at once, gathers their answers, and reads back the best one. Think of it as a quiz host who puts the question to every contestant and then announces the strongest reply. It never makes up answers itself. Every answer comes from a skill, so if you have no knowledge skills installed, it simply stays quiet. See the [Intent Pipeline overview](pipelines-overview.md) or the [Glossary](glossary.md).

Not in the default pipeline. Add its stage ID to `intents.pipeline` explicitly to use it.

The sections below are for people who deploy or customize OVOS.

!!! warning "Alpha channel only"
    This page describes the prerelease packages. The stable `ovos-common-query-pipeline-plugin` 1.1.9 and `ovos-core` 2.1.1 differ:

    - A `searching: true` reply moves the deadline to `extension_time` seconds after that reply. That deadline can be before or after `max_response_wait`.
    - The `common_query.question` event runs the contest but dispatches no answer.
    - The shipped `mycroft.conf` keeps the settings under `intents.common_query`. A section `intents.ovos-common-query-pipeline-plugin` that you add replaces that whole section.
    - `ovos-core` has no `match_timeout` limit.
    - `ovos-workshop` has the `CommonQuerySkill` base class.

??? info "Formal specification"
    Common Query is specified by **[OVOS-COMMON-QUERY-1: Common Query Pipeline Plugin](https://github.com/OpenVoiceOS/architecture/blob/dev/common-query.md)**, built on **[OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**. See the [spec index](architecture-specs.md).

The **Common Query Pipeline Plugin** answers general-knowledge questions. When an
utterance looks like a question ("Who wrote Hamlet?", "How tall is Everest?"), it
broadcasts the question to every installed **CommonQuery skill**, collects their
answers, and picks the best one.

It does **not** generate text or do retrieval-augmented generation. Every answer
comes from a skill. It is also not a chit-chat handler.

Think of it as a referee that asks all your knowledge skills the same question
and returns the strongest reply.

---

## Quick start

It ships with the `ovos-core[plugins]` extra, and can be installed standalone:

```bash
pip install ovos-common-query-pipeline-plugin
```

It registers one pipeline matcher: **`ovos-common-query-pipeline-plugin`** (legacy
alias `common_qa`). Add it to your pipeline before the medium and low fallback stages,
so that intents win first. Your `pipeline` list replaces the default list, so keep every
stage that you need. See [Building your pipeline](building-your-pipeline.md). This is the
default list with Common Query added:

```json
{
  "intents": {
    "pipeline": [
      "ovos-stop-pipeline-plugin-high",
      "ovos-converse-pipeline-plugin",
      "ovos-ocp-pipeline-plugin-high",
      "ovos-padatious-pipeline-plugin-high",
      "ovos-adapt-pipeline-plugin-high",
      "ovos-m2v-pipeline-high",
      "ovos-ocp-pipeline-plugin-medium",
      "ovos-fallback-pipeline-plugin-high",
      "ovos-stop-pipeline-plugin-medium",
      "ovos-padatious-pipeline-plugin-medium",
      "ovos-adapt-pipeline-plugin-medium",
      "ovos-common-query-pipeline-plugin",
      "ovos-fallback-pipeline-plugin-medium",
      "ovos-fallback-pipeline-plugin-low"
    ]
  }
}
```

Then install one or more common query skills and ask a question. Examples are
[ovos-skill-wikipedia](https://github.com/OpenVoiceOS/ovos-skill-wikipedia),
[ovos-skill-wolfie](https://github.com/OpenVoiceOS/ovos-skill-wolfie) (Wolfram Alpha) and
[ovos-skill-ddg](https://github.com/OpenVoiceOS/ovos-skill-ddg). The `skills-internet`
extra of [ovos-core](https://github.com/OpenVoiceOS/ovos-core) installs all three. To write
your own skill, see [Common Query Skills](common-query.md).

---

!!! note "Why it never blocks fallback (and spec topic names)"
    Common Query is a **scatter-gather contest** that runs entirely inside `match` (COMMON-QUERY-1 §2). It polls skills, collects full answers, and ranks them, only returning a `Match` if one clears the confidence threshold. Otherwise it returns `None` and the orchestrator continues to fallback. The answer is the claim decision, so this is the spec's documented exception to PIPELINE-1 §4.4's "return fast" rule (§2.1).

    In the specification, a win returns a **self-addressed** Match on the reserved `intent_name` `common_query` (PIPELINE-1 §7.3), dispatched on `<pipeline_id>:common_query`, and the plugin's own handler speaks the answer. The shipped plugin does not do this. It returns a Match for the winning skill on `question:action.<skill_id>`, and that skill speaks the answer. The topic names also differ:

    | OVOS-COMMON-QUERY-1 (canonical) | Shipped code |
    |---|---|
    | `ovos.common_query.ping` / `.pong`: wants-to-answer poll | discovery handshake (same names) |
    | `ovos.common_query.request`: full-answer request — a static broadcast topic, with the target skill named in `data.skill_id`, never in the topic | `question:query` broadcast |
    | `ovos.common_query.response`: a skill's answer plus `conf`, responder identity in `data.skill_id` | `question:query.response` |
    | `<pipeline_id>:common_query`: reserved-name handler dispatch (the one genuine colon/dispatch topic in this family) | `question:action.<skill_id>` |

## How it works

```mermaid
sequenceDiagram
    participant P as CommonQAService
    participant S1 as Skill A
    participant S2 as Skill B

    P->>S1: question:query
    P->>S2: question:query
    S1-->>P: question:query.response (answer, conf)
    S2-->>P: question:query.response (searching: true)
    Note over P,S2: the limit stays at max_response_wait
    S2-->>P: question:query.response (answer, conf)
    P->>P: select best (reranker or self conf)
    P->>S1: question:action.<skill_id>
```

*Diagram: CommonQAService broadcasts question:query to Skill A and Skill B, collects their query.response answers (one skill first reports that it is searching), then selects the best answer and dispatches question:action to the winning skill.*

The matcher class is `CommonQAService` (a `PipelinePlugin`, so it exposes a single
`match()`, hence the one `ovos-common-query-pipeline-plugin` ID, not high/medium/low tiers).

1. **Question detection**: `is_question_like()` requires at least 3 words and a
   "question word" (`QuestionWord` vocab), and rejects utterances that match
   `Play`, `Weather`, `Alerts`, or a misc blacklist. Non-questions are skipped, so
   the query never goes out. Each language has its own vocabulary files. A language
   matches only if the plugin has a `QuestionWord.voc` file for it or for a close
   variant. In the [locale folder](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin/tree/dev/ovos_commonqa/locale),
   the plugin covers each language whose folder contains `QuestionWord.voc`.

2. **Broadcast**: emits `question:query` with the phrase. CommonQuery skills are
   discovered on startup via an `ovos.common_query.ping` / `ovos.common_query.pong`
   handshake.

3. **Collect**: skills reply on `question:query.response`, each with an answer and
   a self-reported confidence. A skill first replies with `searching: true`. This
   reply does not extend the wait: `max_response_wait` is the fixed limit.

4. **Select**: the pipeline chooses the best answer. If a reranker plugin is configured and
   loaded, it scores the candidate answers. Otherwise the skills' own confidences
   order them.

5. **Deliver**: returns an `IntentHandlerMatch`. The match type is
   `question:action.<skill_id>`, so the selected skill is told to speak its answer.
   The type is plain `question:action` for a skill whose `pong` does not set
   `is_classic_cq: false`.

The plugin also listens on the `common_query.question` bus event (`data.utterance`).
This event runs the same contest without the question detection, and the plugin emits
the `question:action` dispatch of the winner. The [Model2Vec pipeline](m2v-pipeline.md)
uses it for its `common_query:common_query` label. It does so only when Common Query is
in the session pipeline.

---

## Configuration

```json
{
  "intents": {
    "ovos-common-query-pipeline-plugin": {
      "min_self_confidence": 0.5,
      "min_reranker_score": 0.2,
      "reranker": "ovos-flashrank-reranker-plugin",
      "ovos-flashrank-reranker-plugin": {"model": "ms-marco-TinyBERT-L-2-v2"}
    }
  }
}
```

Put the settings in `intents.ovos-common-query-pipeline-plugin`. The plugin reads the
legacy `intents.common_query` key only when that section is absent or empty. The shipped
`mycroft.conf` defines the section, so settings under `intents.common_query` have no
effect on a default install.

To configure the reranker, add a block with the plugin name as the key. For FlashRank,
`model` selects the model. The default is `ms-marco-MultiBERT-L-12`.

| Key | Default | Description |
|-----|---------|-------------|
| `min_self_confidence` | `0.5` | Minimum confidence a skill must self-report to be considered. A value below `0.5` has no effect on `@common_query` skills, because [ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop) does not send answers below `0.5`. |
| `min_reranker_score` | `0.2` | Minimum reranker score to accept a reranked answer. |
| `reranker` | `ovos-flashrank-reranker-plugin` | An installed reranker plugin name used to reorder candidate answers, if installed. The pipeline still loads this through the legacy `opm.solver.multiple_choice` group (a `MultipleChoiceSolver`), not the `opm.agents.reranker` contract. See [Agent Plugins](agent-plugins.md). |
| `ignore_skill_scores` | `true` | When a reranker is loaded, trust its order over the skills' self-scores. |
| `min_response_wait` | `1` | The plugin reads this key, but it has no effect. |
| `max_response_wait` | `4` | Hard cap (seconds) on gathering responses, regardless of extensions. |
| `extension_time` | `1` | The plugin reads this key, but it has no effect. The wait never goes past `max_response_wait`. |
| `min_conf` | `0.01` | Final gate after selection. The plugin compares it with the highest self-reported confidence of all replies, not with the confidence of the selected answer. |

The reranker is optional. Without one, selection falls back to the skills'
self-reported confidences.

The default reranker,
[ovos-flashrank-reranker-plugin](https://github.com/OpenVoiceOS/ovos-flashrank-reranker-plugin),
is an optional dependency. A plain install of the plugin does not include it, and
`ovos-core[plugins]` does not include it. Install it with this command:

```bash
pip install "ovos-common-query-pipeline-plugin[reranker]"
```

!!! note "Shipped defaults differ slightly"
    The bundled `mycroft.conf` ships an `intents.ovos-common-query-pipeline-plugin`
    section that overrides some of the library defaults above: `max_response_wait: 6`
    and `extension_time: 3`, which has no effect. Its `reranker` is
    `ovos-flashrank-reranker-plugin`, the same plugin the library falls back to when no
    reranker is configured at all.

`ovos-core` also limits each `match` call. The limit is
`intents.ovos-common-query-pipeline-plugin.match_timeout`, then `intents.match_timeout`,
then 10 seconds. A call that reaches the limit counts as no match, so `ovos-core` skips
Common Query for that utterance. If `max_response_wait` plus the reranker time can reach
the limit, raise `match_timeout`. See
[Core: Intent pipeline limits](core.md#intent-pipeline-limits).

---

## Performance

* The pipeline stops early only when every discovered common query skill sends an
  answer. Skills that the session blacklists do not count.
* A skill that declines, or that has a confidence below `0.5`, does not count as
  finished. One such skill makes the query take the full `max_response_wait`
  (6 seconds in the shipped configuration).
* A skill that replies after `max_response_wait` is ignored.
* Rerankers add latency, noticeably so on constrained hardware (for example, a Raspberry
  Pi). Tune the wait times and thresholds to taste.

---

## Notes

* **Answers come from skills only**: no generation, no RAG.
* **Not chit-chat**: strictly factual question answering.
* **Skills required**: with no CommonQuery skills installed, the matcher returns
  nothing immediately.
* The `CommonQuerySkill` base class is not part of `ovos-workshop`. Write skills with
  the [`@common_query` decorator](common-query.md).
* If a skill answers the ping without `is_classic_cq: false`, the plugin logs a
  deprecation warning and dispatches its win on plain `question:action`.

---

*Source code: [OpenVoiceOS/ovos-common-query-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin).*

---
**Read next:** [Persona Pipeline](persona-pipeline.md)
**Related:** [Common Query Skills](common-query.md) · [Converse Pipeline](converse-pipeline.md) · [OCP Pipeline](ocp-pipeline.md) · [Bus Events Reference](bus-events.md) · [Debugging Intent Matching](debugging-intent-matching.md)
