# Padatious Pipeline

<!-- agent-hint
covers: Padatious pipeline stages, thresholds, config keys, .intent and .entity files, bus topics and training behavior
source: OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/opm.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/intent_container.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/intent.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/padaos.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/training_manager.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:pyproject.toml, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: intents-padatious.md
-->

!!! info "Maturity — Stable ⬤⬤⬤⬤◯"
    Established and production-ready. Rated by [repository health](maturity.md), not version.

!!! warning "Padatious is legacy"
    The Padatious plugin has limited maintenance. For a new deployment, its maintainers recommend [Model2Vec](m2v-pipeline.md) or [Nebulento](nebulento.md).

!!! abstract "In a nutshell"
    Padatious is one of the tools that helps the assistant work out what you want. Instead of matching fixed keywords, a skill gives it a handful of example sentences (like "what is the weather" and "what's the weather like"), and Padatious learns the pattern so it can recognize new phrasings of the same request. It is the "learns from examples" companion to the keyword-based [Adapt](adapt-pipeline.md) tool. See the [Glossary](glossary.md) for unfamiliar terms.

Shipped in the default [pipeline](pipelines-overview.md).

The sections below are for people who deploy or customize OVOS.

??? info "📐 Formal specification"
    Padatious is a **pipeline plugin** under **[OVOS-PIPELINE-1 — Utterance Lifecycle & Pipeline](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**. It is a **template-intent** engine in the sense of **[OVOS-INTENT-3 — Intent Definition §5](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-3.md)**: the `.intent` example sentences are *training data*, written in the **[OVOS-INTENT-1 — Sentence Template Grammar](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-1.md)** with `{slot}` placeholders the engine fills at match time. See the [spec index](architecture-specs.md).

The **[Padatious Pipeline Plugin](https://github.com/OpenVoiceOS/ovos-padatious-pipeline-plugin)** brings example-based intent recognition to the **OpenVoiceOS (OVOS)** pipeline. You define each intent by listing a few example sentences in a plain-text `.intent` file. Padatious trains a small neural network (numpy backend) on those examples and scores incoming utterances against them.

The plugin is the `ovos_padatious` package.

!!! warning "Alpha channel only"
    The numpy backend is in the `ovos_padatious` 2.x releases, which are all prereleases. A plain `pip install ovos_padatious` installs a 1.x release, which needs the `fann2` library. This page describes the 2.x plugin. The `plugins` extra of an `ovos-core` prerelease installs it. To install it alone:

    ```bash
    pip install -U --pre "ovos_padatious>=2.3.9a1"
    ```

In OVOS-PIPELINE-1 terms Padatious is a pipeline plugin exposing `match(utterances, lang, session) → Match | None`. The orchestrator iterates `session.pipeline` and takes the first match. The `conf_high`, `conf_med` and `conf_low` thresholds are Padatious's own per-stage accept gate, not a cross-plugin ranking. INTENT-1 §4 and INTENT-3 §1.1 leave generalization and scoring entirely engine-specific. This is exactly why a capable engine recognizes phrasings beyond its training samples.

**When it runs:** Padatious sits early in the pipeline. Its high-confidence stage runs before Adapt, so a strong example match wins over a keyword rule. The medium stage runs later in the default pipeline. The low stage is not in the default pipeline. To use it, add `ovos-padatious-pipeline-plugin-low` to `intents.pipeline`.

!!! warning "Alpha channel only"
    The default pipeline of a prerelease `ovos-config` has the medium stage. The default pipeline of the stable release has only the high stage. There, add `ovos-padatious-pipeline-plugin-medium` to `intents.pipeline` to use the medium stage.

**Minimal example**: drop a `weather.intent` file in your skill's `locale/en-us/` folder:

```text
what is the weather
tell me the weather
what's the weather like
```

and wire it up:

```python
from ovos_workshop.decorators import intent_handler

@intent_handler("weather.intent")
def handle_weather(self, message):
    ...
```

---

## How it works

```mermaid
flowchart TD
    F[.intent example files] --> TR[Train neural model]
    TR --> MO[Trained model, cached]
    U[Utterance] --> SC[Score against model]
    MO --> SC
    SC --> C{Best score clears\nstage threshold?}
    C -->|yes| I[Intent + confidence + slots]
    C -->|no| N[No match, try next stage]
```

*Diagram: example sentences train a small neural model ahead of time, then an incoming utterance is scored against that model, and the best-scoring intent is returned only if it clears the current stage's confidence threshold.*

## Pipeline Stages

The plugin ships a single OPM entry point, `ovos-padatious-pipeline-plugin`, mapped to the `PadatiousPipeline` class. That class is a `ConfidenceMatcherPipeline`, so OVOS exposes three matcher stages from it. You select these in your [pipeline config](building-your-pipeline.md) by the IDs below (the short `padatious_*` aliases still work but are deprecated):

| Pipeline ID        | Legacy alias       | Matcher       | Recommended Use                       |
| ------------------ | ------------------ | ------------- | ------------------------------------- |
| `ovos-padatious-pipeline-plugin-high`   | `padatious_high`   | `match_high`  | Primary stage for Padatious use       |
| `ovos-padatious-pipeline-plugin-medium` | `padatious_medium` | `match_medium`| Backup, if confidence tuning allows   |
| `ovos-padatious-pipeline-plugin-low`    | `padatious_low`    | `match_low`   | Not recommended (often inaccurate)    |

Each stage runs at a different point in the pipeline and applies a different confidence threshold to the same scored result.

---

## Configuration

Configure Padatious in your `mycroft.conf` under `intents` → `ovos-padatious-pipeline-plugin`. The plugin reads an `intents.padatious` section only when this section is absent or empty.

!!! warning "Alpha channel only"
    The default `mycroft.conf` of a prerelease `ovos-config` defines `intents.ovos-padatious-pipeline-plugin`. Values that you put in `intents.padatious` have no effect there.

The default thresholds are:

```json
{
  "intents": {
    "ovos-padatious-pipeline-plugin": {
      "conf_high": 0.95,
      "conf_med": 0.8,
      "conf_low": 0.5
    }
  }
}
```

These thresholds gate which matcher stage accepts a given result.

Other useful config keys read by the plugin:

| Key | Default | Effect |
|---|---|---|
| `cast_to_ascii` | `false` | Strip accents and punctuation before matching |
| `stem` | `false` | Apply Snowball stemming to examples and utterances |
| `disable_padaos` | `false` | Disable the bundled regex fast-path and use only the neural matcher. **Affects tier placement**: for an intent without slots, an exact trained utterance scores `conf=1.0` with padaos. The neural matcher alone gives it at most about 0.71, which is below the medium threshold. Only the low stage can then accept it, and the default pipeline does not have that stage. |
| `intent_cache` | XDG data dir | Where trained intent models are cached |
| `domain_engine` | `false` | Train a separate model per skill domain instead of one flat model |
| `instant_train` | `false` | Train on the calling thread for each intent registration or removal, so the call returns after training. An entity registration still trains in the background |
| `persistent_intent_cache` | `true` | `false` keeps trained models in a temporary directory that shutdown removes, so each start trains all intents again |
| `intent_cache_max_mb` | `512` | Size limit of the model cache in megabytes, applied at start. The plugin first removes the models that were not used for the longest time. `0` means no limit |
| `inference_workers` | Python default | Maximum number of inference threads for each intent container. A positive integer |
| `blacklisted_labels` | `[]` | Intent IDs (`<skill_id>:<intent_name>`) or glob patterns that the plugin never trains or matches |

---

## Multilingual Support

Padatious is **excellent for multilingual environments** because intents are defined in plain text `.intent` files, not in code. This allows translators and non-developers to contribute new languages easily without touching Python.

To add another language, create an `.intent` file in the folder of that language, such as:

```text
locale/pt-pt/weather.intent
locale/fr-fr/weather.intent

```

A skill registers its `.intent` files only for the configured languages, `lang` and `secondary_langs`. Padatious ignores a registration for any other language. Add each extra language to `mycroft.conf`:

```json
{
  "secondary_langs": ["pt-PT", "fr-FR"]
}
```

---

## Defining Intents

Intent examples are written line-by-line in `.intent` files:

```text
what is the weather
tell me the weather
what's the weather like

```

Skills can also capture free-form values with `.entity` files, one example value per
line — training hints that score a slot fill, not a closed vocabulary (see
[Padatious Intents](intents-padatious.md) for what happens to values outside the file) — referenced from an `.intent` file with `{filename}` braces (the entity file's
basename becomes the placeholder name). For example, a `location.entity` file:

```text
london
new york
tokyo
```

referenced from `weather.intent`:

```text
what is the weather in {location}
tell me the weather in {location}
```

The matched value is delivered to the intent handler as `message.data["location"]`.

In your skill:

```python
from ovos_workshop.decorators import intent_handler

@intent_handler("weather.intent")
def handle_weather(self, message):
    # Your code here
    pass

```

---

## Limitations

Padatious is reliable in terms of **not misclassifying**. It rarely picks the wrong intent. However, it has key limitations:

* **Weak paraphrase handling**: If the user speaks a sentence that doesn't closely match an example, Padatious will often fail to match anything at all.


* **Rigid phrasing required**: You may end up in a "train the user to speak correctly" scenario, instead of training the system to understand variations.


* **Maintenance burden for sentence diversity**: Adding more phrasing requires adding more sentence examples per intent, increasing effort and clutter.


* **Word limit**: Padatious does not match an utterance of 50 words or more. No config key changes this limit.

[Nebulento](nebulento.md) (fuzzy matching) uses the same `.intent` registrations and tolerates small differences in wording. From the utterance, it fills a slot only with a value that an entity lists, and it gives the value as a list. [Padacioso](padacioso.md) uses them too, but it matches the templates literally unless you set its `fuzz` option. Neither is in the default pipeline. To use one, add its stage IDs to `intents.pipeline`.

---

## When to Use

Padatious is a good choice in OVOS when:

* You want **easy localization/multilingual support**.


* You're creating **simple, personal, or demo skills**.


* You can **control or guide user phrasing**, such as in kiosk or assistant environments.

Avoid Padatious for complex conversational use cases, skills with overlapping intents, or scenarios requiring broad paraphrasing support.

---

## Advanced

**Entry point and class.** The plugin registers one `opm.pipeline` entry point:

```toml
[project.entry-points."opm.pipeline"]
"ovos-padatious-pipeline-plugin" = "ovos_padatious.opm:PadatiousPipeline"
```

`PadatiousPipeline` subclasses `ConfidenceMatcherPipeline`, exposing `match_high`, `match_medium`, and `match_low`. OVOS derives the `-high`, `-medium` and `-low` pipeline IDs from that single plugin at runtime. They are not separate entry points.

**Files.** Skills register `.intent` files (example sentences) and `.entity` files (entity value lists). Registration uses the OVOS-INTENT-4 topics `ovos.intent.register.template` and `ovos.entity.register`, and the legacy topics `padatious:register_intent` and `padatious:register_entity`. `mycroft.skills.train` requests a training pass, and `mycroft.skills.trained` announces that training is complete. See the [Bus Events Reference](bus-events.md) for the wider intent-matching event set these fit into.

**Removal and disable.** The plugin removes registrations on `ovos.intent.deregister`, `ovos.entity.deregister`, `ovos.skill.deregister`, `detach_intent` and `detach_skill`. `ovos.intent.disable` and `ovos.intent.enable` turn an intent off and on for one session.

**Queries.** The plugin answers three query topics:

| Query topic | Reply topic | Reply payload |
|---|---|---|
| `intent.service.padatious.get` (payload `utterance`, `lang`) | `intent.service.padatious.reply` | `intent`: the best match |
| `intent.service.padatious.manifest.get` | `intent.service.padatious.manifest` | `intents`: the registered intents |
| `intent.service.padatious.entities.manifest.get` | `intent.service.padatious.entities.manifest` | `entities`: the registered entities |

**Gotcha: training is asynchronous.** Padatious must train its model before it can match. An intent without a cached model does not match until a training pass compiles it. This occurs on a first start and after you install a skill. Set `instant_train` to train intent registrations on the calling thread when you need deterministic behavior in tests. A harness that probes matching should wait on `mycroft.skills.trained` first.

By default, each registration schedules a background training pass off the utterance-handling thread, except a repeat of an unchanged intent. A query does not wait for a retrain. During a retrain:

* An intent that did not change keeps matching.
* An added or replaced intent gets its exact match after the training pass compiles it. Until then, a replaced intent answers from its previous model.
* A removed or disabled intent stops matching at once.

With the default flat model, a query can wait for a training pass only before the first pass of a language, for at most 3 seconds for each candidate utterance. With `domain_engine`, a query can also wait for the first pass of a skill. For each candidate utterance, this wait is at most 3 seconds for each skill model that the query consults. The manifest reply lists the registered intents, and this includes intents that are not trained yet.

Re-registering an intent with unchanged content is a no-op. Re-registering an unchanged entity does not retrain its neural model, but it rebuilds the exact-match layer and emits `mycroft.skills.trained` again.

The background trainer combines a burst of registrations into one retrain. Each registration resets a 2-second quiet timer. The retrain starts when no registration arrives within that window. The trainer waits 60 seconds at most, so a slow, steady stream of registrations still trains.

`mycroft.skills.trained` only fires once every container a training pass touched is fully compiled, both the neural model and the padaos regex layer. A registration that lands mid-pass defers the signal to the next pass instead of firing early, so a caller waiting on this event can rely on exact matches being live when it fires.

**Per-domain training.** Setting `domain_engine: true` in the plugin's config trains a separate model per skill domain (using the same `ovos-padatious-pipeline-plugin` entry point) instead of one flat model across all skills, reducing cross-skill collisions at the cost of extra memory.

---
**Read next:** [Model2Vec Pipeline](m2v-pipeline.md)
**Related:** [Nebulento](nebulento.md) · [Padatious Intents](intents-padatious.md) · [Adapt Pipeline](adapt-pipeline.md) · [Debugging Intent Matching](debugging-intent-matching.md)

