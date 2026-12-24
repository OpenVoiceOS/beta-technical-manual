# OVOS Intent Pipeline

<!-- agent-hint
covers: the order of the intent pipeline, matcher IDs, the default pipeline, plugin packages and confidence tiers
source: OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:pyproject.toml, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-m2v-pipeline:ovos_m2v_pipeline/__init__.py, OpenVoiceOS/ovos-m2v-pipeline:pyproject.toml, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: pipeline-plugin-authoring.md
-->

!!! abstract "In a nutshell"
    When you speak to your assistant, something has to figure out *what you actually want* and act on it. The intent pipeline is the part that does that: it passes your words through a series of checkpoints, each trying to understand the request, from confident exact matches down to best-guess fallbacks. The first checkpoint that recognizes your request handles it, much like a help desk that sends your question to the right department. See the [Glossary](glossary.md) and the [Fallback Pipeline](fallback-pipeline.md) for related terms.

??? info "📐 Formal specification"
    The utterance lifecycle and the pipeline-plugin contract are specified by **[OVOS-PIPELINE-1 — Utterance Lifecycle & Pipeline](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**. The intents these plugins consume are specified by **[OVOS-INTENT-3 — Intent Definition](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-3.md)** (keyword and template intents) over the **[OVOS-INTENT-1 — Sentence Template Grammar](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-1.md)**. See the [spec index](architecture-specs.md) for the full set.

The OpenVoiceOS (OVOS) Intent Pipeline is a modular, extensible system that interprets user utterances and maps them to actions or responses. It orchestrates pipeline plugins and fallback mechanisms to produce accurate, contextually relevant responses.

In the default list, the high-confidence stop, OCP, Padatious and Adapt stages and the converse stage come before Model2Vec. The persona stages, which can call an LLM, are not in the default list. This order is a deliberate design choice. See the [blog post](https://blog.openvoiceos.org/posts/2025-11-25-gofai) for why classic Adapt/Padatious matching earns the first checkpoints.

When the entry utterance carries no authoritative language tag, the [orchestrator](intent-service.md) resolves the language **once**, from session evidence. It passes that same resolved tag into every plugin's `match` call for the utterance. A plugin may refine it locally but must not silently re-derive its own answer. Otherwise different stages could match the same utterance in different languages depending on ordering.

If `intents.multilingual_matching` is `true` (default `false`), the orchestrator also tries each stage in the other configured languages before it goes to the next stage. See [Language Selection](lang-selection.md).

---

## What is an Intent Pipeline?

An intent pipeline in OVOS is a sequence of processing stages that analyze user input to determine the user's intent. Each stage uses a different strategy, ranging from high-confidence pipeline plugins to fallback mechanisms.

This layered approach lets OVOS handle a wide range of user queries at varying levels of specificity and complexity.

---

## Matcher taxonomy

The manual groups pipeline plugins into four kinds. The first is always-on pipeline
furniture; the other three are matchers you pick between:

| Group | Members | What it answers | In the default pipeline? |
|---|---|---|---|
| Flow Stages | [Converse](converse-pipeline.md), [Stop](stop-pipeline.md), [Fallback](fallback-pipeline.md) | Not a matcher choice — session bookkeeping and the last-resort catch-all every deployment needs | Yes, all three |
| Keyword Matchers | [Adapt](adapt-pipeline.md) (default), [Palavreado](palavreado.md) (extra) | "Which registered keywords occur in this utterance?" | Adapt only |
| Utterance Matchers | [Padatious](padatious-pipeline.md) (default), [Model2Vec](m2v-pipeline.md) (default), [Padacioso](padacioso.md) (extra), [Nebulento](nebulento.md) (extra), [Hierarchical KNN](knn-pipeline.md) (extra) | "Which registered example sentence does this utterance resemble?" | Padatious and Model2Vec only |
| Specialized Matchers | [OCP media](ocp-pipeline.md) (default), [Common Query](cq-pipeline.md) (extra), [Persona](persona-pipeline.md) (extra) | Domain-specific requests: media playback, open questions, persona chat | OCP media only |

"Default" means the plugin's stage IDs appear in the bundled `intents.pipeline`
list (see below). "Extra" means you install the plugin and add its stage IDs
yourself.

!!! warning "A bare `ovos-core` has no Adapt, Padatious, Model2Vec or OCP matcher"
    `pip install ovos-core` gives the converse, stop and fallback pipeline plugins. Its
    dependency `ovos-workshop` installs `padacioso`, so the Padacioso stages need no separate
    install. For the other matchers, install the `plugins` extra or each matcher package. When
    no installed plugin provides a listed stage, the intent service logs
    `Unknown pipeline matcher` and skips the stage. See [Troubleshooting](troubleshooting.md).

!!! warning "Alpha channel only"
    The `plugins` extra of the stable `ovos-core` does not install `ovos-padatious`. The extra
    of the prerelease does, and `pip` needs `--pre` to install it:

    ```bash
    pip install -U --pre "ovos-core[plugins]"
    ```

---

!!! note "Spec vocabulary in one paragraph"
    In OVOS-PIPELINE-1 terms, every stage below is a **pipeline plugin** identified by an opaque `pipeline_id`. Each one exposes exactly one operation to the **orchestrator**: `match(utterances, lang, session) → Match | None`, where `session` is the session carrier the orchestrator extracts from the utterance's `context.session` (PIPELINE-1 §4). Note a known spec/implementation divergence: the shipped `ovos-plugin-manager` base classes pass the full `Message` as the third argument, and plugins read the session from `message.context["session"]` themselves.

    The orchestrator iterates the plugins in the order given by `session.pipeline` and stops at the **first** one that returns a `Match`. **First match wins.** There is *no* cross-plugin confidence comparison. The per-stage `conf_high/medium/low` thresholds below are each plugin's *own* internal accept/reject gate, not a score the orchestrator ranks between plugins.

    `ovos-core` refuses a `Match` from a skill or intent that the session blacklists, and continues. See [Per-session exclusions](permissions.md#per-session-exclusions).

    On a match the orchestrator dispatches the handler on the topic `<skill_id>:<intent_name>` (PIPELINE-1 §7) and emits the handler-lifecycle trio. If no plugin claims, it emits `ovos.intent.unmatched`.

    PIPELINE-1 §7.3 leases **reserved `intent_name` values** (`converse`, `response`, `stop`, `common_query`, `fallback`) to the converse, stop, common-query and fallback stages. Skills may not register those names. The shipped converse, common-query and fallback plugins do not use the reserved names. They return their own match types, such as `converse:skill`, `question:action.<skill_id>` and `ovos.skills.fallback.<skill_id>.request`.

!!! warning "Alpha channel only"
    The prerelease `ovos-core` also refuses a `Match` when a required slot is missing or a
    context gate is not satisfied. A `match` call that does not return within
    `intents.match_timeout` (default 10 seconds) counts as no match. The stable `ovos-core`
    does not emit the handler-lifecycle trio. It reports an utterance that no plugin claims as
    `complete_intent_failure`, not as `ovos.intent.unmatched`.

    For a targeted stop, the stop stage of the prerelease `ovos-core` uses the reserved name
    and returns `<skill_id>:stop`. The stable `ovos-core` returns `stop:skill`.

---

## Pipeline Structure

When an utterance arrives, OVOS walks the pipeline in list order and gives the utterance to each stage until one claims it. The orchestrator does not sort stages by confidence. The default list puts `ovos-ocp-pipeline-plugin-medium` before `ovos-fallback-pipeline-plugin-high`. The tables on this page group stages by three confidence levels:

*   **High Confidence**: Primary pipeline plugins that provide precise matches.
*   **Medium Confidence**: Secondary parsers that handle less specific queries.
*   **Low Confidence**: [Fallback](fallback-pipeline.md) mechanisms for ambiguous or unrecognized inputs.

```mermaid
flowchart TD
    U[Utterance] --> H["High Confidence<br/>(e.g. Padatious high)"]
    H -- claims --> D1[Dispatch to skill]
    H -- no match --> M["Medium Confidence"]
    M -- claims --> D1
    M -- no match --> L["Low Confidence<br/>(Fallback)"]
    L -- claims --> D1
    L -- no match --> UM[ovos.intent.unmatched]
```

*Diagram (simplified; the real order is the `intents.pipeline` list): an utterance is tried against High Confidence, then Medium Confidence, then Low Confidence (fallback) stages. The first stage that claims it dispatches to the skill. If none does, it ends as ovos.intent.unmatched.*

The first stage that matches wins, so the order of the list matters. Put a strict stage before a loose one. Each component is a plugin, so you can enable, disable, or reorder it in your config.

!!! note "`intents.pipeline` orders matchers: it does not gate loading"
    The config list controls which loaded matchers are *tried* and in what order. Every
    installed pipeline plugin is discovered and initialized at startup (some load models when
    they do), also when `intents.pipeline` does not name it. To keep a plugin from loading,
    uninstall its package.

!!! warning "Alpha channel only"
    With `ovos-core` 2.6.0a1 and later, you can keep the package installed and stop the load.
    Put the plugin id (not a `-high` matcher id) in `intents.blacklisted_pipelines`.

Ordering is **the arbitration model, not a missing feature** (PIPELINE-1 §6.2). An earlier plugin gets to answer before any later plugin is asked.

This lets a stateful interceptor that depends on session state claim "yes" / "next" / "resume" / "stop" *before* a general pipeline plugin would match the bare words. Examples include converse with an open response window, an active persona, OCP holding paused media to *resume*, and stop.

Such selective plugins are deliberately conservative. They claim only when both the utterance and the session warrant it, and return `None` otherwise, trusting their position rather than competing on a score. Heterogeneous engines share no common score space to rank across anyway.

### Pipeline IDs vs. plugins

The IDs you list in your `pipeline` config (like `ovos-adapt-pipeline-plugin-high`) are not separate plugins. A confidence-aware plugin registers a single OPM entry point (e.g. `ovos-adapt-pipeline-plugin`), and OVOS derives the `-high`/`-medium`/`-low` matcher stages from it at runtime. Plugins that match at only one confidence level (such as `ovos-converse-pipeline-plugin` or `ovos-common-query-pipeline-plugin`) expose a single bare ID.

#### The pip package is a third name again

A pipeline ID is not a package name either, and `pip install <pipeline-id>` fails outright for
several of them. Install the distribution, not the ID:

| Pipeline ID | pip package |
|---|---|
| `ovos-padatious-pipeline-plugin` | `ovos-padatious` |
| `ovos-adapt-pipeline-plugin` | `ovos-adapt-parser` |
| `ovos-m2v-pipeline` | `ovos-m2v-pipeline` |
| `ovos-persona-pipeline-plugin` | `ovos-persona` |
| `ovos-ocp-pipeline-plugin` | `ovos-ocp-pipeline-plugin` |
| `ovos-common-query-pipeline-plugin` | `ovos-common-query-pipeline-plugin` |

For Model2Vec, OCP and Common Query, the ID and the package name are the same. This makes the
other names easy to get wrong. To find the package behind an installed pipeline ID, remove the
`-high`, `-medium` or `-low` suffix. Then ask which distribution registered that entry point:

```bash
python3 -c "
from importlib.metadata import distributions
for d in distributions():
    for e in d.entry_points:
        if e.group == 'opm.pipeline':
            print(e.name, '->', d.metadata['Name'])"
```

The short names (`adapt_high`, `common_qa`, …) are **deprecated aliases**. ovos-core accepts them and maps them to the canonical plugin IDs, so existing configs keep working this way. The default configuration of `ovos-config` 2.0.0 and later uses the canonical names shown below. The default configuration of `ovos-config` 1.2.2 uses the short names. Use the canonical names in your config.

---

## Available Pipeline Components

Below is a list of available pipeline components, grouped by confidence level. The **Pipeline ID** column shows the canonical name to put in your `pipeline` config. The **Legacy alias** column shows the deprecated short name that some configs use. ovos-core maps it to the canonical ID each time it resolves the pipeline. Use the canonical names.

!!! note "The bundled default pipeline"
    The default `pipeline` list shipped in the `mycroft.conf` of a prerelease `ovos-config` uses
    the canonical plugin IDs, in this order:

    --8<-- "snippets/default-pipeline.md"

    Note that Padatious/Adapt's low tier, Model2Vec's medium/low tiers, OCP's low tier,
    Common Query, Persona, and the `-low` tiers of stop/padatious are **not** in the default
    list; you add them yourself if you want them.

!!! warning "Alpha channel only"
    The default list of the stable `ovos-config` does not have
    `ovos-padatious-pipeline-plugin-medium`.

### High Confidence Components

| Pipeline ID | Legacy alias | Description |
|---|---|---|
| `ovos-stop-pipeline-plugin-high` | `stop_high` | Exact match for stop commands (replaces [skill-ovos-stop](https://github.com/OpenVoiceOS/skill-ovos-stop)) |
| `ovos-converse-pipeline-plugin` | `converse` | Continuous conversation interception for skills |
| `ovos-padatious-pipeline-plugin-high` | `padatious_high` | High-confidence matches using [Padatious](padatious-pipeline.md) |
| `ovos-adapt-pipeline-plugin-high` | `adapt_high` | High-confidence matches using [Adapt](adapt-pipeline.md) |
| `ovos-fallback-pipeline-plugin-high` | `fallback_high` | High-priority fallback skill matches |
| `ovos-ocp-pipeline-plugin-high` | `ocp_high` | High-confidence media-related queries |
| `ovos-persona-pipeline-plugin-high` | — | Persona commands (summon, release, list, check, ask) and the active persona conversation (e.g., LLM integration) |
| `ovos-m2v-pipeline-high` | — | Model2Vec classifier: matches only intents that the model was trained on |

> **OCP vs. Common Query:** these are two unrelated pipeline plugins that both start with "Common."
> **OCP** (Common Play, the `ocp_*` stages above) matches media-*playback* requests like "play X."
> **Common Query** (the `common_qa` stage further below) sends a question to every skill that can
> answer it and picks the best response. Neither one calls into the other.

### Medium Confidence Components

| Pipeline ID | Legacy alias | Description |
|---|---|---|
| `ovos-stop-pipeline-plugin-medium` | `stop_medium` | Medium-confidence stop command matches |
| `ovos-padatious-pipeline-plugin-medium` | `padatious_medium` | Medium-confidence matches using Padatious |
| `ovos-adapt-pipeline-plugin-medium` | `adapt_medium` | Medium-confidence matches using Adapt |
| `ovos-ocp-pipeline-plugin-medium` | `ocp_medium` | Medium-confidence media-related queries |
| `ovos-fallback-pipeline-plugin-medium` | `fallback_medium` | Medium-priority fallback skill matches |
| `ovos-persona-pipeline-plugin-medium` | — | Requests that name a persona (summon it, or ask its opinion), and release of the active persona |
| `ovos-m2v-pipeline-medium` | — | Model2Vec classifier: matches only intents that the model was trained on |

### Low Confidence Components

| Pipeline ID | Legacy alias | Description |
|---|---|---|
| `ovos-stop-pipeline-plugin-low` | `stop_low` | Low-confidence stop command matches (disabled by default) |
| `ovos-padatious-pipeline-plugin-low` | `padatious_low` | Low-confidence matches using Padatious (disabled by default) |
| `ovos-adapt-pipeline-plugin-low` | `adapt_low` | Low-confidence matches using Adapt |
| `ovos-ocp-pipeline-plugin-low` | `ocp_low` | Low-confidence media-related queries |
| `ovos-fallback-pipeline-plugin-low` | `fallback_low` | Low-priority fallback skill matches |
| `ovos-common-query-pipeline-plugin` | `common_qa` | Sends utterance to common-query skills (best match among skills) |
| `ovos-persona-pipeline-plugin-low` | — | First tries the medium-stage match. If that fails, it sends the utterance to the active persona. With no active persona, it uses the default persona only when `intents.ovos-persona-pipeline-plugin.handle_fallback` is `true` (default `false`). See [Persona Pipeline](persona-pipeline.md) |
| `ovos-m2v-pipeline-low` | — | Model2Vec prototype tier: matches the example templates of the loaded skills (`low_tier`, default `prototype`) |

!!! warning "Alpha channel only"
    The prototype tier and `ovos-m2v-prototype-pipeline` need the prerelease of
    `ovos-m2v-pipeline` (`pip install -U --pre ovos-m2v-pipeline`). In the stable release,
    `ovos-m2v-pipeline-low` uses the classifier, as the other two tiers do.

---

### Other available matchers (not enabled by default)

These are additional intent-matcher pipeline plugins that you can install and add to the
pipeline. The HiveMind plugin is a
[JarbasHiveMind](https://github.com/JarbasHiveMind/ovos-hivemind-pipeline-plugin) project, and
the others are OpenVoiceOS projects. Most expose the same high/medium/low confidence tiers as Adapt/Padatious;
`ovos-hivemind-pipeline-plugin` is a single-tier catch-all instead:

| Plugin | Description |
|---|---|
| [Padacioso](padacioso.md) | Literal template matcher (simplematch), no training. A pure-Python sibling of [Padatious](padatious-pipeline.md). |
| [Nebulento](nebulento.md) | Fuzzy / typo-tolerant template matcher (rapidfuzz), no training step. Listens on the same `padatious:register_intent` bus events, plus a hierarchical variant. |
| [Palavreado](palavreado.md) | Dead-simple keyword matcher on the same `register_vocab`/`register_intent` events as [Adapt](adapt-pipeline.md). A skill handler reads its keywords from `message.data["keywords"]`, and `.rx` files do not work. |
| [Hierarchical KNN](knn-pipeline.md) | Embedding-based two-stage k-NN matcher (Granite embeddings + FAISS), a heavier semantic alternative to [Model2Vec](m2v-pipeline.md) (~360 MB download, AVX2, 11 languages). |
| [`ovos-markov-pipeline-plugin`](https://github.com/OpenVoiceOS/ovos-markov-pipeline-plugin) | Markov-chain perplexity ensemble. Trains one word-level Markov chain per intent from example utterances and picks the intent whose model has the lowest perplexity for the utterance. Lightweight, GPU-free, and trains in milliseconds. A practical baseline for small skill sets. |
| [`ovos-hivemind-pipeline-plugin`](hivemind-agents.md#as-an-intent-pipeline-stage) | Delegates the utterance to a remote [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) agent, a catch-all "ask a smarter OVOS" stage. |
| `ovos-m2v-prototype-pipeline` | Model2Vec in prototype mode for all three tiers, with no training step. It is in the `ovos-m2v-pipeline` package. See [M2V Pipeline](m2v-pipeline.md). |

!!! warning "Alpha channel only"
    The Palavreado pipeline plugin and the hierarchical Nebulento matcher need the prerelease
    packages (`pip install -U --pre "palavreado[ovos]"`, `pip install -U --pre "nebulento[ovos]"`). The stable
    `palavreado` has no pipeline plugin. `ovos-markov-pipeline-plugin` has prereleases only.
    `ovos-hivemind-pipeline-plugin` also needs the prerelease
    (`pip install -U --pre ovos-hivemind-pipeline-plugin`), because the stable release does not
    complete the connection to hivemind-core.

---

## Customizing the Pipeline

You can customize the intent pipeline through [configuration files](config.md). You can enable or disable specific components, change their order, and set confidence thresholds.

Put the thresholds under `intents.<plugin id>`. Adapt, Padatious, Palavreado, Padacioso and Nebulento read `conf_high`, `conf_med` and `conf_low`. Model2Vec and Hierarchical KNN name the middle key `conf_medium`. The thresholds in the example below are not the defaults. The Adapt defaults are `0.65`, `0.45` and `0.25`.

```json
{
  "intents": {
    "ovos-adapt-pipeline-plugin": {
      "conf_high": 0.5,
      "conf_med": 0.3,
      "conf_low": 0.2
    },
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
      "ovos-fallback-pipeline-plugin-medium",
      "ovos-fallback-pipeline-plugin-low"
    ]
  }
}
```

---

## Writing a Pipeline Plugin

Want to build your own matcher stage instead of just configuring the bundled
ones? The full walkthrough — base classes, the `ConfidenceMatcherPipeline`
contract, a minimal worked example, packaging, and testing without a running
OVOS instance — is on [Writing a Pipeline Plugin](pipeline-plugin-authoring.md).

---

## Pipeline Plugins Reference

Each pipeline plugin has its own manual page with full configuration details, grouped
the same way as the [Matcher taxonomy](#matcher-taxonomy) above:

Source repositories:
[ovos-core](https://github.com/OpenVoiceOS/ovos-core) (converse, stop, fallback),
[ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) (base classes),
[Adapt](https://github.com/OpenVoiceOS/ovos-adapt-pipeline-plugin),
[Padatious](https://github.com/OpenVoiceOS/ovos-padatious-pipeline-plugin),
[Model2Vec](https://github.com/OpenVoiceOS/ovos-m2v-pipeline),
[OCP](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin),
[Common Query](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin),
[Persona](https://github.com/OpenVoiceOS/ovos-persona),
[Palavreado](https://github.com/OpenVoiceOS/palavreado),
[Padacioso](https://github.com/OpenVoiceOS/padacioso),
[Nebulento](https://github.com/OpenVoiceOS/nebulento),
[Hierarchical KNN](https://github.com/OpenVoiceOS/ovos-hierarchical-knn-pipeline).

### Flow Stages

| Plugin | Description | Default? | Manual page |
|--------|-------------|----------|-------------|
| `ovos-converse-pipeline-plugin` | Give active skills first claim on follow-up utterances | Yes | [Converse Pipeline](converse-pipeline.md) |
| `ovos-stop-pipeline-plugin` | Match "stop" and interrupt commands | Yes | [Stop Pipeline](stop-pipeline.md) |
| `ovos-fallback-pipeline-plugin` | Last-resort handlers when nothing matched | Yes | [Fallback Pipeline](fallback-pipeline.md) |

### Keyword Matchers

| Plugin | Description | Default? | Manual page |
|--------|-------------|----------|-------------|
| `ovos-adapt-pipeline-plugin` | Adapt Intent Parser | Yes | [Adapt Pipeline](adapt-pipeline.md) |
| `palavreado` | Keyword matcher, an alternative to Adapt | No | [Palavreado](palavreado.md) |

### Utterance Matchers

| Plugin | Description | Default? | Manual page |
|--------|-------------|----------|-------------|
| `ovos-padatious-pipeline-plugin` | Neural network intent-matching pipeline plugin | Yes | [Padatious Pipeline](padatious-pipeline.md) |
| `ovos-m2v-pipeline` | Intent matching powered by the Model2Vec model | Yes | [M2V Pipeline](m2v-pipeline.md) |
| `ovos-padacioso-pipeline-plugin` | Literal template matcher, no training | No | [Padacioso](padacioso.md) |
| `ovos-nebulento-pipeline-plugin` | Fuzzy / typo-tolerant template matcher | No | [Nebulento](nebulento.md) |
| `ovos-hierarchical-knn-pipeline` | Embedding-based two-stage k-NN matcher | No | [Hierarchical KNN Pipeline](knn-pipeline.md) |

### Specialized Matchers

| Plugin | Description | Default? | Manual page |
|--------|-------------|----------|-------------|
| `ovos-ocp-pipeline-plugin` | Specialized media handling | Yes | [OCP Pipeline](ocp-pipeline.md) |
| `ovos-common-query-pipeline-plugin` | Answer questions by gathering answers from several skills | No | [Common Query Pipeline](cq-pipeline.md) |
| `ovos-persona-pipeline-plugin` | Route conversation to a persona (LLM or other agent) | No | [Persona Pipeline](persona-pipeline.md) |

The [Common Query *skill* API](common-query.md) (how a skill answers queries) is a
different page from the pipeline plugin above.

Audio, utterances and replies also pass through transformer stages before and after matching:
audio, utterance, metadata, typed slots, intent, dialog and TTS. Each stage is an ordered
chain, except typed slots, where one selected plugin runs. The
[overview](transformer-plugins.md) describes all of them. Separate pages cover the
[utterance](utterance-transformers.md), [intent](intent-transformers.md),
[dialog](dialog-transformers.md), [audio](audio-transformers.md), and
[TTS](tts-transformers.md) transformers.

!!! warning "Alpha channel only"
    The typed-slots stage is in the prerelease `ovos-core` only.

---
**Read next:** [Writing a Pipeline Plugin](pipeline-plugin-authoring.md)
**Related:** [Building Your Pipeline](building-your-pipeline.md) · [Adapt Pipeline](adapt-pipeline.md) · [Padatious Pipeline](padatious-pipeline.md) · [Transformers Overview](transformer-plugins.md) · [Debugging Intent Matching](debugging-intent-matching.md)
