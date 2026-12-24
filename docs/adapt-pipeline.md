# Adapt Pipeline Plugin

<!-- agent-hint
covers: The Adapt keyword intent pipeline plugin, its stages, confidence score, thresholds, bus topics and domain variants.
source: OpenVoiceOS/ovos-adapt-pipeline-plugin:ovos_adapt/opm.py, OpenVoiceOS/ovos-adapt-pipeline-plugin:ovos_adapt/engine.py, OpenVoiceOS/ovos-adapt-pipeline-plugin:ovos_adapt/intent.py, OpenVoiceOS/ovos-adapt-pipeline-plugin:ovos_adapt/parser.py, OpenVoiceOS/ovos-adapt-pipeline-plugin:pyproject.toml, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/intents.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:pyproject.toml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: pipelines-overview.md
-->

!!! info "Maturity — Stable ⬤⬤⬤⬤◯"
    Stable, actively-maintained code, but its *use* is scenario-limited. See the Recommendation below before choosing it for a broad deployment. Maturity rates [repository health](maturity.md), [not fitness for your use case](maturity.md).

!!! abstract "In a nutshell"
    Adapt is one of the tools that helps the assistant figure out what you want when you speak to it. It works like a checklist: a skill says "if you hear these keywords together, this is the command for me." When you say "switch on the lamp", Adapt spots the keywords "switch on" and "lamp" and routes your request to the right skill. There is no guessing or learning involved. It simply matches the words it was told to look for. See the [Glossary](glossary.md) for terms, or [Padatious](padatious-pipeline.md) for a sister tool that learns from example sentences instead.

Shipped in the default pipeline.

The sections below are for people who deploy or customize OVOS.

??? info "📐 Formal specification"
    Adapt is a **pipeline plugin** under **[OVOS-PIPELINE-1 — Utterance Lifecycle & Pipeline](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**. It is a **keyword-intent** engine in the sense of **[OVOS-INTENT-3 — Intent Definition §4](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-3.md)**: it matches by *which vocabularies occur* (required / optional / one-of / excluded), with each occurring vocabulary doubling as a slot. The `.voc` vocabularies are written in the **[OVOS-INTENT-1 — Sentence Template Grammar](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-1.md)** (`(a|b)` / `[optional]` expansion). See the [spec index](architecture-specs.md).

The **Adapt Pipeline Plugin** brings rule-based, keyword-driven intent parsing to the **OVOS intent pipeline** using the Adapt parser. A skill registers keywords (vocabulary) and a rule describing which keywords must appear. When an utterance satisfies the rule, Adapt computes a confidence. It takes the share of the utterance characters that the found keywords cover. It multiplies that by the share of the found keywords that the intent uses. A value that an `.rx` pattern captures counts half in each of the two shares. Extra words lower the confidence. There is no training step and no neural network. Matching is deterministic.

In OVOS-PIPELINE-1 terms, Adapt is a pipeline plugin that exposes `match(utterances, lang, session) → Match | None`. The orchestrator runs it in `session.pipeline` order and takes the first match. Its `conf_high`, `conf_med` and `conf_low` thresholds are Adapt's own accept gate per stage, not a score the orchestrator ranks against other plugins (INTENT-3 §1.1 leaves scoring engine-specific). The `required`/`one-of`/`excluded` keyword roles are INTENT-3 §4.2 constraint roles. `.rx` regex entities are an OVOS implementation extension. INTENT-3 §4.4 deliberately leaves them out of the spec, because free-form text is better modeled as a template-intent slot.

**When it runs:** Adapt's high-confidence stage runs just after Padatious's. So an exact example match wins over a keyword rule, but a strong keyword match still beats most fallbacks. Its medium stage runs later in the default pipeline. The low stage is not in the default pipeline. The PyPI package is `ovos-adapt-parser`.

**Minimal example.** A skill registers vocabulary and a rule:

```python
# locale/en-us/On.voc     contains: switch on
# locale/en-us/Light.voc  contains: lamp

from ovos_workshop.decorators import intent_handler
from ovos_workshop.intents import IntentBuilder
from ovos_workshop.skills.ovos import OVOSSkill


class LightSkill(OVOSSkill):
    @intent_handler(IntentBuilder("LightOnIntent")
                    .require("On").require("Light"))
    def handle_light_on(self, message):
        ...
```

The skill loads each `.voc` file in its locale folder, so no registration call is necessary. To add a word from code, call `self.register_vocabulary("lantern", "Light")` in `initialize()`. The word comes first, then the keyword name.

For the text "switch on the lamp", the confidence is about 0.72. The two keywords cover 13 of its 18 characters, and the intent uses both. That clears `conf_high` (0.65).

A longer sentence with the same keywords scores lower. "could you please switch on the lamp in the kitchen" scores 0.26. Only the low stage accepts that score, and the default pipeline does not contain the low stage. Both values apply when no other registered keyword occurs in the sentence.

```mermaid
flowchart TD
    U[Utterance] --> T[Tokenize]
    T --> M{Match .voc keywords\nrequired / one-of / excluded}
    M -->|keywords found| S[Score by share of the utterance covered]
    S --> C{Score clears\nstage threshold?}
    C -->|yes| I[Intent + confidence]
    C -->|no| N[No match, try next stage]
    M -->|no keywords| N
```

*Diagram: the utterance is tokenized and checked against the keyword rule of each intent. The score comes from the share of the utterance that the keywords cover. The intent is accepted only if the score clears the threshold of the current stage.*

Adapt is good for **explicit, deterministic command-and-control**. But it scales poorly across many skills, and it is hard to localize. **It is not recommended for broad deployments.**

Prefer it for **personal skills** where you control the full vocabulary.

---

## Pipeline Stages

The plugin ships an OPM entry point, `ovos-adapt-pipeline-plugin`, mapped to the `AdaptPipeline` class. That class is a `ConfidenceMatcherPipeline`. OVOS exposes three matcher stages from it, selected in your pipeline config by these IDs. The short `adapt_*` aliases still work but are deprecated.

| Pipeline ID    | Legacy alias   | Matcher        | Recommended Use        |
| -------------- | -------------- | -------------- | ---------------------- |
| `ovos-adapt-pipeline-plugin-high`   | `adapt_high`   | `match_high`   | Personal skills only   |
| `ovos-adapt-pipeline-plugin-medium` | `adapt_medium` | `match_medium` | Use with caution       |
| `ovos-adapt-pipeline-plugin-low`    | `adapt_low`    | `match_low`    | Not recommended        |

Each stage scores the utterance with Adapt. It accepts the utterance if the score clears that stage's threshold.

The plugin does not match an utterance of 50 words or more. No configuration key changes this limit.

---

## Limitations

Adapt requires **hand-crafted rules** for every intent:

* ❌ **Poor scalability**: hard to manage with many skills


* ❌ **Difficult to localize**: rules rely on exact words and phrases


* ❌ **Prone to conflicts**: multiple skills defining overlapping rules can cause collisions or missed matches

As your skill library grows or if you operate in a multilingual setup, these problems increase.

**Recommendation:**

> 🟢 Use Adapt **only** in personal projects or controlled environments where you can fully define and test every possible phrase.

[Palavreado](palavreado.md) ([source](https://github.com/OpenVoiceOS/palavreado)) is another keyword parser. It uses the same type of hand-written keyword rules, so the limits above also apply to it.

!!! warning "Alpha channel only"
    The Palavreado pipeline plugin reads the same registration messages as Adapt. To install it, run
    `pip install -U --pre "palavreado[ovos]>=1.7.8a1"`. It is not a full replacement. It treats `one_of`
    groups as optional, so an intent with only `one_of` groups does not match. It does not use `.rx`
    entities.

---

## Configuration

Adapt confidence thresholds can be set in `mycroft.conf`:

```json
{
  "intents": {
    "ovos-adapt-pipeline-plugin": {
      "conf_high": 0.65,
      "conf_med": 0.45,
      "conf_low": 0.25
    }
  }
}
```

> The config section is keyed by the pipeline's plugin id (`intents.<pipeline-id>`), here
> `ovos-adapt-pipeline-plugin`.

* These thresholds gate which matcher stage accepts a result. The values shown are the source defaults.


* The default `intents.pipeline` lists the high and medium stages of the plugin. `ovos-core[plugins]` installs the plugin, but a bare `ovos-core` does not. To install the plugin alone, run `pip install ovos-adapt-parser`.

---

## When to Use Adapt in OVOS

Use this plugin **only when**:

* You are building **a personal or private skill**.


* You need **strict, predictable matching** (e.g., command-and-control).


* You are working in **a single language** and **control all skill interactions**.

Avoid using Adapt for public-facing or general-purpose assistant skills. Modern alternatives like **[Padatious](padatious-pipeline.md)**, **LLM-based parsers**, or **neural fallback models** are more scalable and adaptable.

---

## Advanced

**Entry points.** `AdaptPipeline` is the flat parser of the default pipeline. It subclasses `ConfidenceMatcherPipeline` and exposes `match_high`/`match_medium`/`match_low`.

!!! warning "Alpha channel only"
    The stable release has only the flat plugin. `ovos-adapt-parser>=1.3.0a1` registers two more
    `opm.pipeline` entry points over the same Adapt engine. To install them, run
    `pip install -U --pre "ovos-adapt-parser>=1.3.0a1"`.

    ```toml
    [project.entry-points."opm.pipeline"]
    "ovos-adapt-pipeline-plugin"              = "ovos_adapt.opm:AdaptPipeline"
    "ovos-adapt-domain-pipeline-plugin"       = "ovos_adapt.opm:DomainAdaptPipeline"
    "ovos-adapt-hierarchical-pipeline-plugin" = "ovos_adapt.opm:HierarchicalAdaptPipeline"
    ```

    `DomainAdaptPipeline` and `HierarchicalAdaptPipeline` keep one Adapt engine for each skill,
    to cut down on cross-skill keyword collisions. Prefer them when many skills run together.
    The hierarchical plugin first selects one skill by keyword coverage. It then scores only the
    intents of that skill, so a wrong selection loses the match.

    To use one, list its stage IDs in `intents.pipeline`, for example
    `ovos-adapt-domain-pipeline-plugin-high`. The two plugins read `intents.ovos-adapt-domain-pipeline-plugin`
    and `intents.ovos-adapt-hierarchical-pipeline-plugin`. When a plugin finds no block there, it
    reads `intents.ovos_adapt_domain_pipeline` or `intents.ovos_adapt_hierarchical_pipeline`.

    `ovos-core` loads each installed pipeline plugin that `intents.blacklisted_pipelines` does
    not name. All three Adapt plugins thus reply to each of the query topics below. In the
    domain and hierarchical plugins, `ovos.entity.deregister` does not remove the entity.

**Vocabulary files.** Skills supply keyword lists as `.voc` files (one phrase per line, with `(a|b)` alternatives and `[optional]` words expanded at registration). They supply regular-expression entities as `.rx` files using Python named groups, for example `(?P<Location>.+)`. Registration flows over the bus via `register_vocab` and `register_intent`.

**Query topics.** To inspect the plugin, send one of these [bus messages](bus-events.md):

| Query | Reply |
|---|---|
| `intent.service.adapt.get` (payload `utterance`) | `intent.service.adapt.reply` |
| `intent.service.adapt.manifest.get` | `intent.service.adapt.manifest` |
| `intent.service.adapt.vocab.manifest.get` | `intent.service.adapt.vocab.manifest` |

!!! warning "Alpha channel only"
    The plugin also accepts these
    [OVOS-INTENT-4](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-4.md) topics:
    `ovos.intent.register.keyword`, `ovos.entity.register`, `ovos.intent.deregister`,
    `ovos.entity.deregister`, `ovos.skill.deregister`, `ovos.intent.enable` and
    `ovos.intent.disable`. It rejects a `register_vocab` or `detach_skill` message that has no
    `skill_id` in `message.context`.

**Gotcha: collisions are silent.** Two skills that require overlapping vocabulary can shadow each other. The higher-scoring match wins with no warning. Make each skill's required keywords as specific as possible.

---

*Source code: [OpenVoiceOS/ovos-adapt-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-adapt-pipeline-plugin).*

---
**Read next:** [Palavreado](palavreado.md)
**Related:** [Pipelines Overview](pipelines-overview.md) · [Building Your Pipeline](building-your-pipeline.md) · [Padacioso](padacioso.md) · [Adapt Intents](intents-adapt.md) · [Conversational Context](context.md) · [Model2Vec Pipeline](m2v-pipeline.md) · [Debugging Intent Matching](debugging-intent-matching.md)
