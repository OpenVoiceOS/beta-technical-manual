# Building Your Pipeline

<!-- agent-hint
covers: the intents.pipeline list, example pipelines, ordering rules
source: OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/fallback_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/stop_service.py, OpenVoiceOS/ovos-core:pyproject.toml, OpenVoiceOS/ovos-bus-client:ovos_bus_client/session.py, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-openai-plugin:ovos_openai_plugin/__init__.py, OpenVoiceOS/ovos-skill-fallback-unknown:ovos_skill_fallback_unknown/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: pipelines-overview.md
-->

!!! abstract "In a nutshell"
    The `intents.pipeline` list in [`mycroft.conf`](config.md) sets the arbitration order for
    intent matching. It is the default for each [session](session.md). A session that carries
    its own `pipeline`, for example one from a remote client, uses that list instead. OVOS tries
    each stage in order, and the first one that claims the utterance wins. Three fully worked
    pipeline configs follow, built only from stages documented elsewhere in this manual, so you
    can see how the ordering rules play out in practice. See the
    [Intent Pipeline Overview](pipelines-overview.md) for the full stage reference.

---

## How the pipeline list works

Every entry in `intents.pipeline` is a **pipeline ID** for a
[pipeline plugin](pipeline-plugin-authoring.md) already installed and initialized. OVOS walks
the list in order and hands the utterance to each stage until one returns a match. There is no cross-plugin score comparison. Each plugin's own `conf_high` /
`conf_med` / `conf_low` thresholds are its private accept gate, not a rank the orchestrator
compares between plugins.

Reordering the list changes which stage gets first refusal on an utterance. Removing an ID
from the list stops that stage from being *tried*, but the plugin still loads at startup. To
keep a plugin from loading, uninstall its package. OVOS skips an ID that no installed plugin
provides and writes a warning to the log. See [Pipelines Overview](pipelines-overview.md) for
the full list of available stage IDs and their confidence tiers.

The three configs below are complete: nothing is left as "add remaining stages as needed."
They need the pipeline plugins that they name.

!!! warning "Alpha channel only"
    A stable install of `ovos-core[plugins]` does not include `ovos_padatious`. To install all
    the plugins that these configs name, use the prerelease:

    ```bash
    pip install -U --pre "ovos-core[plugins]"
    ```

    The prerelease of `ovos-core` can also keep an installed plugin from loading: put its plugin
    ID (without `-high`, `-medium` or `-low`) in `intents.blacklisted_pipelines`. A session can
    skip a plugin with its own `blacklisted_pipelines` field.

    The prerelease of the OCP plugin claims "pause" only while media plays, and "resume" only
    while media is paused.

    The prerelease of `ovos-persona` keeps the summoned persona for each session. The stable
    release keeps one summoned persona for all sessions.

---

## Example A: the stock voice-assistant default

This is the bundled default pipeline shipped in `mycroft.conf`, reproduced exactly as listed in
the [Pipelines Overview](pipelines-overview.md#available-pipeline-components):

!!! warning "Alpha channel only"
    This is the default pipeline of the `ovos-config` prerelease. The default pipeline of the
    stable `ovos-config` does not have `ovos-padatious-pipeline-plugin-medium`.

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
      "ovos-fallback-pipeline-plugin-medium",
      "ovos-fallback-pipeline-plugin-low"
    ]
  }
}
```

Why each stage sits where it does:

- **`ovos-stop-pipeline-plugin-high`**: stop is a dedicated, always-on pipeline plugin, not a
  skill. It must sit first so that an exact stop phrase, such as "stop", "stop that" or "stop
  everything", is intercepted before any other stage sees it. See
  [Stop Pipeline](stop-pipeline.md).
- **`ovos-converse-pipeline-plugin`**: converse depends on session state (which skills are
  active, who is awaiting a reply), so it must run before the general matchers so a skill mid
  conversation can claim "yes" or "the kitchen" before a generic parser would. A bare "stop"
  does not reach this stage, because the stop stage is before it. See
  [Converse Pipeline](converse-pipeline.md).
- **`ovos-ocp-pipeline-plugin-high`**: OCP's high tier claims explicit media intents. It claims
  the control words "next", "pause" and "resume" only while media plays or is paused. It needs
  to run early for the same session-aware reason as converse. See
  [OCP Pipeline](ocp-pipeline.md).
- **`ovos-padatious-pipeline-plugin-high`**: Padatious's high tier runs before Adapt's, so a
  strong example-sentence match wins over a keyword rule. See
  [Padatious Pipeline](padatious-pipeline.md).
- **`ovos-adapt-pipeline-plugin-high`**: Adapt's high tier runs right after Padatious's, so a
  strong keyword match still beats most fallbacks even when no example sentence matched. See
  [Adapt Pipeline](adapt-pipeline.md).
- **`ovos-m2v-pipeline-high`**: placed after the high tiers of Padatious and Adapt, so exact and
  keyword matches win first and Model2Vec only catches the paraphrases the deterministic engines
  miss. See [Model2Vec Pipeline](m2v-pipeline.md).
- **`ovos-ocp-pipeline-plugin-medium`**: catches utterances classified as media queries by
  keyword rather than an explicit intent, once the higher-confidence stages have passed. See
  [OCP Pipeline](ocp-pipeline.md).
- **`ovos-fallback-pipeline-plugin-high`**: the fallback plugin's high-priority range
  (`0 < p ≤ 5`) is reserved for critical fallback handlers, tried before medium-confidence
  matchers get another pass. See [Fallback Pipeline](fallback-pipeline.md).
- **`ovos-stop-pipeline-plugin-medium`**: a fuzzy stop match, for an utterance that contains a
  stop phrase but is not exactly one. See [Stop Pipeline](stop-pipeline.md).
- **`ovos-padatious-pipeline-plugin-medium`** (in the default list): catches template matches that score below `conf_high`, most importantly
  utterances whose auto-registered `.entity` slot values are out-of-list and therefore cap
  below the high threshold. Without this stage those utterances go unmatched on a default
  install.
- **`ovos-adapt-pipeline-plugin-medium`**: Adapt's medium tier, a second, looser pass over
  keyword rules.
- **`ovos-fallback-pipeline-plugin-medium`** and **`ovos-fallback-pipeline-plugin-low`**: general
  and catch-all fallback skills, tried last, in ascending priority order, only once every regular
  matcher has passed.

Note what is deliberately absent: Padatious/Adapt's low tier, Model2Vec's medium/low tiers,
OCP's low tier, [Common Query](cq-pipeline.md), Persona, and stop/padatious's low tiers are not
in the default list. You add them yourself if you want them.

---

## Example B: a media-focused device

A device used mainly for music or podcasts can afford to add the low tier of OCP, which the
[OCP Pipeline](ocp-pipeline.md) page warns should only run "on devices used mainly for media
playback" because it can fire on any phrase containing a known artist or show
name.

```json
{
  "intents": {
    "ovos-ocp-pipeline-plugin": {
      "min_score": 50
    },
    "pipeline": [
      "ovos-stop-pipeline-plugin-high",
      "ovos-converse-pipeline-plugin",
      "ovos-ocp-pipeline-plugin-high",
      "ovos-padatious-pipeline-plugin-high",
      "ovos-adapt-pipeline-plugin-high",
      "ovos-ocp-pipeline-plugin-medium",
      "ovos-fallback-pipeline-plugin-medium",
      "ovos-ocp-pipeline-plugin-low"
    ]
  }
}
```

Why each stage sits where it does:

- **`ovos-stop-pipeline-plugin-high`** and **`ovos-converse-pipeline-plugin`**: stop and
  converse stay first for the same session-state reasons as Example A. A media device still
  needs "stop" and an in-progress conversation to win before playback control does.
- **`ovos-ocp-pipeline-plugin-high`**: directly after converse and ahead of Padatious and Adapt,
  as in the default pipeline, so that playback commands and the "resume" and "next" control words
  match first.
- **`ovos-padatious-pipeline-plugin-high`** and **`ovos-adapt-pipeline-plugin-high`**: regular
  skill intents (setting timers, asking the weather, and so on) still get their normal
  high-confidence pass.
- **`ovos-ocp-pipeline-plugin-medium`**: catches keyword-classified media queries that the
  explicit-intent high tier missed, per the [OCP Pipeline](ocp-pipeline.md) quick-start example.
- **`ovos-fallback-pipeline-plugin-medium`**: a general fallback pass before the most permissive
  OCP tier gets a turn, so a misheard non-media utterance is not swallowed by a loose media
  keyword hit.
- **`ovos-ocp-pipeline-plugin-low`**: last, and only justified on a media-focused device, exactly
  as the OCP page recommends. It keys off any skill-registered media keyword, so placing it last
  limits the damage from a false positive.

Compared with Example A, this list also removes Model2Vec, the medium stop, Padatious and Adapt
stages, and the high and low fallback stages. Catch-all fallback skills such as
[`ovos-skill-fallback-unknown`](https://github.com/OpenVoiceOS/ovos-skill-fallback-unknown) do
not run, so they give no spoken reply to an utterance that nothing matches. `min_score: 50`
makes OCP drop search results with a confidence below 50. The value in the default
`mycroft.conf` is 40.

---

## Example C: a persona/chatbot-first assistant

This is the **Hybrid Mode** of the
[Persona Pipeline](persona-pipeline.md#2-hybrid-mode-skills-first) page: skills get first refusal,
and the default persona (an LLM-backed conversational agent) answers what no earlier stage claims.
Compared with Example A, this list removes the OCP stages, Model2Vec, the medium stop stage and the
low fallback stage. Without the OCP stages, a media request such as "play some jazz" can go to the
default persona. To keep media playback, add `ovos-ocp-pipeline-plugin-high` after
`ovos-converse-pipeline-plugin`, and `ovos-ocp-pipeline-plugin-medium` after
`ovos-persona-pipeline-plugin-high`.

!!! danger "`Remote Llama` sends text to a third-party public server"
    The `Remote Llama` persona comes from [`ovos-openai-plugin`](openai-plugin.md) and points at
    a public server that a third party runs. With this config, each utterance that no earlier
    stage claims goes to that server. For privacy, create a [persona](personas.md) that points at
    your own server and set its name in `default_persona`.

```json
{
  "intents": {
    "persona": {
      "handle_fallback": true,
      "default_persona": "Remote Llama"
    },
    "pipeline": [
      "ovos-stop-pipeline-plugin-high",
      "ovos-converse-pipeline-plugin",
      "ovos-padatious-pipeline-plugin-high",
      "ovos-adapt-pipeline-plugin-high",
      "ovos-persona-pipeline-plugin-high",
      "ovos-padatious-pipeline-plugin-medium",
      "ovos-adapt-pipeline-plugin-medium",
      "ovos-fallback-pipeline-plugin-high",
      "ovos-fallback-pipeline-plugin-medium",
      "ovos-persona-pipeline-plugin-low"
    ]
  }
}
```

Why each stage sits where it does:

- **`ovos-stop-pipeline-plugin-high`** and **`ovos-converse-pipeline-plugin`**: unchanged from
  Examples A and B. Stop must always win over a chatty persona, and an in-progress skill
  conversation still gets priority.
- **`ovos-padatious-pipeline-plugin-high`** and **`ovos-adapt-pipeline-plugin-high`**: regular
  skills get first refusal, which is the point of Hybrid Mode: "preserves traditional voice
  assistant behavior" while the persona "fills in where skills fall short."
  See [Persona Pipeline](persona-pipeline.md).
- **`ovos-persona-pipeline-plugin-high`**: placed after the deterministic high tiers but before
  their medium tiers. It handles the summon, list and ask-persona intents, and answers for a
  persona that is already summoned. It never consults `default_persona`.
- **`ovos-padatious-pipeline-plugin-medium`** and **`ovos-adapt-pipeline-plugin-medium`**: a
  second, looser skill-matching pass before the fallback skills and the default persona.
- **`ovos-fallback-pipeline-plugin-high`** and **`-medium`**: fallback skills with a priority of
  90 or less run before the default persona. `ovos-fallback-pipeline-plugin-low` is not in the
  list: with `handle_fallback: true` and a loaded default persona,
  `ovos-persona-pipeline-plugin-low` claims every utterance, so no later stage runs.
- **`ovos-persona-pipeline-plugin-low`**: the last stage, and the one where
  `handle_fallback: true` and `default_persona` take effect. Without it, a session with no
  summoned persona does not fall back to the default persona. This stage catches open-ended chat
  and unmatched questions.

For a persona-first deployment where the chatbot should override skills entirely, see
[Persona Pipeline: Full Control mode](persona-pipeline.md#1-full-control-persona-first) instead.

---

## Ordering rules of thumb

- **Stop goes first.** STOP-1 only works because a high-confidence stop stage placed first in
  the pipeline can intercept the bare word "stop" before any other plugin claims it. See
  [Stop Pipeline](stop-pipeline.md).
- **Converse goes early, before the general matchers.** It depends on session state (is a skill
  still active, is someone awaiting a reply), so it needs first refusal on utterances that
  continue an existing exchange. See [Converse Pipeline](converse-pipeline.md).
- **List order is the only priority.** OVOS does not sort stages by tier. As a rule, put the
  high tier of an engine before the medium and low tiers of any engine, because a looser stage
  that comes first takes the utterance. A stage can be out of tier order for a reason: the
  default pipeline runs `ovos-ocp-pipeline-plugin-medium` before
  `ovos-fallback-pipeline-plugin-high`. See [Pipelines Overview](pipelines-overview.md).
- **Statistical/semantic stages (Model2Vec, Hierarchical KNN) go after the deterministic
  engines' high tiers.** They generalize well, which also means they can claim an utterance a
  more precise parser would have nailed if placed too early. See
  [Model2Vec Pipeline](m2v-pipeline.md) and [Hierarchical KNN Pipeline](knn-pipeline.md).
- **Fallback goes late.** A fallback stage gets an utterance only when no stage before it
  claimed it. Its high/medium/low tiers order fallback skills by priority range. See
  [Fallback Pipeline](fallback-pipeline.md).
- **A persona's placement encodes its strategy.** For a full-control chatbot, put
  `ovos-persona-pipeline-plugin-high` directly after the stop stage and ahead of skills. Before a
  summon it claims only persona commands, and after a summon it takes every utterance. If you
  put it ahead of the stop stage, "stop" dismisses an active persona and does not reach the stop
  stage. For a hybrid assistant, put it after the high tiers of the skill engines. For a
  "default persona when nothing else matched" setup, put `ovos-persona-pipeline-plugin-low`
  before `ovos-fallback-pipeline-plugin-low`: a catch-all fallback skill such as
  `ovos-skill-fallback-unknown` claims every utterance in that stage. See
  [Persona Pipeline](persona-pipeline.md).

---

---
**Source:** [ovos-core](https://github.com/OpenVoiceOS/ovos-core) (stop, converse, fallback) · [ovos-config](https://github.com/OpenVoiceOS/ovos-config) (default list) · [ovos-adapt-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-adapt-pipeline-plugin) · [ovos-padatious-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-padatious-pipeline-plugin) · [ovos-m2v-pipeline](https://github.com/OpenVoiceOS/ovos-m2v-pipeline) · [ovos-ocp-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin) · [ovos-persona](https://github.com/OpenVoiceOS/ovos-persona)

**Read next:** [Debugging Intent Matching](debugging-intent-matching.md)
**Related:** [Pipelines Overview](pipelines-overview.md) · [Adapt Pipeline](adapt-pipeline.md) · [Padatious Pipeline](padatious-pipeline.md) · [OCP Pipeline](ocp-pipeline.md)
