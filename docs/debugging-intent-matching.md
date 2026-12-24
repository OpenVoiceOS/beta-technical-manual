# Debugging Intent Matching

<!-- agent-hint
covers: diagnosis of no match, wrong skill and wrong handler
source: OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/dispatcher.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/stop_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/fallback_service.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/opm.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/scripts.py, OpenVoiceOS/ovos-busmon:ovos_busmon/service.py, OpenVoiceOS/ovos-common-query-pipeline-plugin:ovos_commonqa/opm.py, OpenVoiceOS/ovos-adapt-pipeline-plugin:ovos_adapt/opm.py, OpenVoiceOS/ovos-hierarchical-knn-pipeline:ovos_hierarchical_knn_pipeline/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: intent-service.md
-->

!!! abstract "In a nutshell"
    Intent matching problems fall into four buckets: nothing matched at all, the wrong skill
    answered, matching is slow or seems to "wake up" after a while, or a match happened but the
    wrong handler ran. The sections below index, by symptom, the checks and gotchas from
    the pipeline pages, plus the bus events to watch for each one. Start with
    [Troubleshooting & Debugging](troubleshooting.md) until you confirm that the mic, wake
    word, and STT stages are healthy. The checks below assume the utterance reached the intent
    pipeline.

```mermaid
flowchart TD
    S[Symptom?] --> A["Nothing matched"]
    S --> B["Wrong skill answered"]
    S --> C["Slow or works only after a while"]
    S --> D["Matched but wrong handler ran"]
    A --> A1["#35;nothing-matched"]
    B --> B1["#35;the-wrong-skill-answered"]
    C --> C1["#35;matching-is-slow-or-works-only-after-a-while"]
    D --> D1["#35;it-matched-but-the-wrong-handler-ran"]
```

*Diagram: from the symptom question, four branches lead to the matching sections below: nothing matched, wrong skill answered, slow or works only after a while, and matched but wrong handler ran.*

!!! warning "Alpha channel only"
    The `ovos.intent.matched`, `ovos.intent.unmatched` and `ovos.intent.handler.*` topics need
    `ovos-core` 2.3.0a1 or later. The stable `ovos-core` 2.1.1 reports a failed match as
    `complete_intent_failure` and sends no match notification. It takes the utterance on
    `recognizer_loop:utterance`. On a stable system, find the match in the `match (<lang>)` line of
    `skills.log`. For the handler, watch `mycroft.skill.handler.start`, `.complete` and `.error`.

---

## Nothing matched

The utterance reached the [intent service](intent-service.md) and every pipeline stage passed on
it. The assistant speaks no reply and plays the error sound (`sounds.error`, default
`snd/error.mp3`). A fallback skill such as
[`ovos-skill-fallback-unknown`](https://github.com/OpenVoiceOS/ovos-skill-fallback-unknown) can
speak an "I do not understand" reply. In that case, a [fallback stage](fallback-pipeline.md)
claimed the utterance. The bus then shows `ovos.intent.matched`, not `ovos.intent.unmatched`.

- Reproduce it deterministically without speaking, using
  [`ovos-say-to`](cli-tools.md) `"the phrase"`. The miss lines are `DEBUG` records, and the default
  log level is `INFO`. Set [`log_level` to `DEBUG`](troubleshooting.md#turning-up-log-detail), then
  search `skills.log` for the utterance. After the `Parsing utterance` line, each matcher that
  passed logs `no match from <bound method ...>`. The line names the Python function of the matcher.
  See [Troubleshooting: Stage 4](troubleshooting.md#stage-4-which-pipeline-stage-matched-or-didnt).
- Check `intents.pipeline` in your config. A stage that is not listed is never tried, even if it
  is installed. Confirm the intent you expect is actually in an enabled matcher's confidence
  range. See [Pipelines Overview](pipelines-overview.md#customizing-the-pipeline) and
  [Building Your Pipeline](building-your-pipeline.md).
- A listed stage with no installed plugin is skipped. `skills.log` shows an
  `Unknown pipeline matcher` message with the stage ID.
- The intent service can refuse a match, for example when the session blacklists the skill or the
  intent. At `DEBUG` level, `skills.log` shows an `ignoring match` line with the reason.
- A client can send its own session with a `pipeline` list. The intent service then uses that
  list, not `intents.pipeline`. See [Session](session.md).
- If the missing intent is a Padatious `.intent` file, remember that Padatious must train first.
  With the stable `ovos-padatious` 1.4.3, the match call waits for that training, so the answer is
  late and not missing. Set `instant_train` if you need deterministic behavior while testing. See
  [Padatious Pipeline: gotcha](padatious-pipeline.md#advanced).
- If you expect Adapt to catch it, confirm both the vocabulary and the rule are registered by
  checking `bus.log` for `register_vocab` / `register_intent` traffic. The messagebus daemon
  only logs individual topics when `websocket.filter: true` is set (off by default). With
  `websocket.filter` on and `log_level` set to `DEBUG`, `bus.log` shows every topic except the
  `filter_logs` exclusions (see [Bus Service](bus-service.md)). The pipeline plugin itself logs
  nothing on the success path, so `skills.log` stays silent either way. Adapt has no training step and
  should match immediately once registered. See [Adapt Pipeline](adapt-pipeline.md).

!!! warning "Alpha channel only"
    The intent service also refuses a match that lacks a required slot (`ovos-core` 2.5.0a1 and
    later). It refuses a match with an unmet [context](context.md) gate (3.0.0a1 and later). A
    plugin in `intents.blacklisted_pipelines` does not load (2.6.0a1 and later).

    With `ovos-padatious` 2.0.16a1 and later, training is asynchronous. A match call waits for the
    first training pass of a language for a maximum of 3 seconds for each candidate utterance, and
    does not wait for a later pass. An intent that has no trained model does not match until a
    training pass ends.

**Bus events to watch** (with `ovos-busmon` or by grepping the logs): `ovos.utterance.handle`
(legacy `recognizer_loop:utterance`, confirms the utterance entered the pipeline at all),
`ovos.intent.matched` (absent means nothing claimed it), and the terminal
`ovos.intent.unmatched` (legacy `complete_intent_failure`), the definitive "no pipeline stage
claimed the utterance" marker. An utterance that no stage claims gets `ovos.utterance.handled`
immediately. For a matched utterance, `ovos.utterance.handled` comes after the handler ends, so it
is absent while the handler runs. An unmatched utterance with no `ovos.utterance.handled` means
that the intent service crashed or stopped responding. That is a different problem than a genuine
miss. See [Bus Events Reference](bus-events.md#intent-matching-context)
and [Troubleshooting: Stage 4](troubleshooting.md#stage-4-which-pipeline-stage-matched-or-didnt).

!!! warning "Alpha channel only"
    `ovos-core` 2.3.0a1 and later limits the wait for a handler. A handler can fail to report its
    end within `intents.handler_timeout` seconds (300 by default). The intent service then sends
    `ovos.intent.handler.error` and `ovos.utterance.handled`.

---

## The wrong skill answered

The pipeline claimed the utterance, and something spoke, but it was not the skill you expected.

- **Adapt collisions are silent.** Two skills that require overlapping vocabulary can shadow
  each other. The higher-scoring match wins with no warning logged. Make each skill's required
  keywords as specific as possible, or prefer the domain/hierarchical Adapt entry points
  (`ovos-adapt-domain-pipeline-plugin`, `ovos-adapt-hierarchical-pipeline-plugin`) when running
  many skills together. See [Adapt Pipeline: gotcha](adapt-pipeline.md#advanced).
- **Check ordering, not just thresholds.** First-match-wins means an earlier stage's loose match
  can beat a later stage's precise one. If a semantic matcher like Model2Vec or Hierarchical KNN
  sits ahead of Padatious/Adapt's high tiers, it can claim an utterance a more precise parser
  would have nailed. The usual fix is to place the semantic matcher's high tier after the
  deterministic engines' high tiers, or interleave by confidence. See
  [Model2Vec Pipeline: gotcha](m2v-pipeline.md#gotcha-ordering-against-the-deterministic-engines)
  and [Building Your Pipeline: ordering rules of thumb](building-your-pipeline.md#ordering-rules-of-thumb).
- **Inspect which stage actually claimed it.** `skills.log` logs the winning matcher by name,
  for example `ovos-adapt-pipeline-plugin-high match (en-US): IntentHandlerMatch(...)`. The service
  can still refuse a match after this line. It then logs an `ignoring match` line at `DEBUG` level,
  and matching continues. The service sends `ovos.intent.matched` only for a match that it accepts.
  The payload names the plugin of that stage in `pipeline_id`.
  Reproduce with `ovos-say-to` first so the utterance is fixed while you inspect. See
  [Troubleshooting: Stage 4](troubleshooting.md#stage-4-which-pipeline-stage-matched-or-didnt).
- **An intent parser is not the only stage that can give an utterance to a skill.** These stages
  use their own dispatch topics:
    - [Converse](converse-pipeline.md): `converse:skill`. An active skill can take the utterance
      before an intent parser sees it.
    - A skill that waits in `get_response`: `<skill_id>.converse.get_response`.
    - [Fallback](fallback-pipeline.md): `ovos.skills.fallback.<skill_id>.request`.
    - [Common Query](cq-pipeline.md): `question:action.<skill_id>`, or plain `question:action` for
      a skill that uses the classic Common Query class.

!!! warning "Alpha channel only"
    The domain and hierarchical Adapt plugins need `ovos-adapt-parser` 1.3.0a1 or later. To
    install it, run `pip install -U --pre "ovos-adapt-parser>=1.3.0a1"`.

**Bus events to watch**: `ovos.intent.matched` (its payload names the skill and intent that
claimed the utterance, so filter on this first). For an intent parser match, also watch
`<skill_id>:<intent_name>`, the dispatch topic that invoked the handler. It confirms which skill
ran. See [Bus Events Reference](bus-events.md#intent-matching-context).

---

## Matching is slow or works only after a while

The assistant eventually responds, or responds correctly only after the system has been running
a while, but the first attempt (or every attempt) feels sluggish.

- **Padatious must train before it can match.** Training occurs on a first start and after you
  install a skill. With the stable `ovos-padatious` 1.4.3, a match call that finds untrained
  intents trains them first, and the utterance waits until the training ends. Set
  `intents.ovos-padatious-pipeline-plugin.instant_train` to `true` to train at each intent
  registration, also before the first training pass. See
  [Padatious Pipeline: gotcha](padatious-pipeline.md#advanced).
- **Converse waits up to 0.5 s** for the active skills to answer a ping, with one shared window
  for all of them. A skill process that answers slowly adds latency to each turn while the skill is
  active. The stop stage waits in the same way only for an utterance that matches its stop words.
  See [Converse Pipeline](converse-pipeline.md#how-it-works) and
  [Stop Pipeline](stop-pipeline.md#how-it-works).
- **Each fallback tier polls the fallback skills.** A fallback stage pings the skills in its
  priority range and waits for their answers, for a maximum of 0.5 s. See
  [Fallback Pipeline](fallback-pipeline.md).
- **Common Query can add several seconds.** It is not in the default pipeline. When you add it, it
  asks the skills about an utterance that looks like a question. It stops early only when each Common
  Query skill returns an answer. A skill that has no answer does not end the wait early. The first
  limit is `max_response_wait` (4 s by default, 6 s in the bundled config). With the stable
  `ovos-common-query-pipeline-plugin` 1.1.9, each skill that reports that it is searching moves the
  limit to `extension_time` seconds after that report (1 s by default, 3 s in the bundled config).
  To shorten the wait, lower `max_response_wait` and `extension_time` in
  `intents.ovos-common-query-pipeline-plugin`. A reranker plugin, if installed, adds more latency.
  See [Common Query Pipeline: Configuration](cq-pipeline.md#configuration) and
  [Performance](cq-pipeline.md#performance).
- **Hierarchical KNN matches a newly registered intent only after a sync, and only if its
  pre-built index contains the intent.** The pipeline reads the registered intents from the Adapt
  and Padatious manifests on the bus. A manifest is the list of intents that an engine knows. The
  pipeline does this when it loads, and again 3 seconds after a skill registers an intent. A sync
  does not add an intent to the index. Another stage, such as Adapt or Padatious, must match an
  intent that is not in the index. See
  [Hierarchical KNN Pipeline: Worked example](knn-pipeline.md#worked-example).
- **The Hierarchical KNN `timeout` is the wait for each manifest, not a limit on the match.** The
  default is 1 second. If a manifest does not arrive in time, the intents that are in both the
  manifest and the index can stay unmatched. Raise `timeout` on slow hardware, for example to `3`.
  A lower `timeout` does not make the match faster. See
  [Hierarchical KNN Pipeline: Configuration](knn-pipeline.md#configuration).

!!! warning "Alpha channel only"
    With `ovos-padatious` 2.0.16a1 and later, Padatious trains in the background. A match call
    waits for the first training pass of a language for a maximum of 3 seconds for each candidate
    utterance. An intent with no trained model does not match until a training pass ends. This can
    look like "it started working after a minute." Intents that have a trained model continue to
    match during a later pass.

    With `ovos-core` 3.7.24a1 and later, `skills.fallbacks.poll_timeout` sets the fallback poll
    limit. `skills.fallbacks.stage_poll_timeouts.<high|medium|low>` sets it for one tier.

    With `ovos-common-query-pipeline-plugin` 1.1.16a1 and later, `max_response_wait` is a fixed limit
    and `extension_time` has no effect. One skill that has no answer makes the stage take the full
    `max_response_wait`. See [Common Query Pipeline](cq-pipeline.md).

    With `ovos-padatious` 2.0.1a1 and later, release 0.0.1 of the Hierarchical KNN plugin matches
    nothing from its published index, because the label names do not agree with the registered
    names. See [Hierarchical KNN Pipeline: Worked example](knn-pipeline.md#worked-example).

    A match call that is too slow counts as no match. The intent service in `ovos-core` 3.7.0a1 and
    later stops the wait after 10 seconds and continues with the next stage. `skills.log` then shows
    `match call timed out after 10s`. To change the limit for one plugin, set
    `intents.<pipe_id>.match_timeout`, for example
    `intents.ovos-hierarchical-knn-pipeline.match_timeout`. To change it for all plugins, set
    `intents.match_timeout`. A higher limit also means a longer wait before the next stage starts.
    The stable `ovos-core` 2.1.1 has no such limit and waits until the call returns. See
    [Core: Intent pipeline limits](core.md#intent-pipeline-limits).

**Bus events to watch**: the time between `ovos.utterance.handle` and `ovos.intent.matched` (or
`ovos.intent.unmatched`) in `ovos-busmon`'s timeline view is the total match time. To find the
slow stage, set `log_level` to `DEBUG` and compare the timestamps of the `no match from` lines in
`skills.log`. For Common Query, watch `question:query` and `question:query.response` to see how
long the skills take to reply. See [Bus Events Reference](bus-events.md) and
[Watching the Bus: ovos-busmon](troubleshooting-bus.md).

---

## It matched but the wrong handler ran

`ovos.intent.matched` fired, the correct skill and intent even look right in the log, but the
behavior that ran was not what the intent should do.

- **Confirm the dispatch topic actually reached the skill.** An intent parser match dispatches on
  `<skill_id>:<intent_name>`. If the skill process never received it, check the skill actually
  loaded and that its registered `skill_id` matches the one in the match payload; a mismatch
  here means "no traceback, no speak, handler simply never runs." See
  [Troubleshooting: Stage 5](troubleshooting.md#stage-5-did-the-skill-handler-raise).
  If a handler ran but raised, `skills.log` shows the traceback after the
  `<stage_id> match (<lang>): ...` line of that utterance. The fix is then in the handler code of
  the skill, not in the pipeline.
- **Reserved intent names cannot be reused by skills.** `converse`, `response`, `stop`,
  `common_query`, and `fallback` are reserved `intent_name` values leased to the converse, stop,
  common-query, and fallback stages. A skill that accidentally registers an intent under one of
  these names will collide with the reserved stage's own dispatch. See
  [Pipelines Overview: spec vocabulary](pipelines-overview.md#matcher-taxonomy).
- **For Adapt, revisit the silent-collision gotcha above.** A match with the right-looking skill
  ID but the wrong intent inside that skill is often two overlapping `IntentBuilder` rules in
  the same skill, or another skill's vocabulary bleeding into this one's rule. See
  [Adapt Pipeline: gotcha](adapt-pipeline.md#advanced).

**Bus events to watch**: `<skill_id>:<intent_name>` (confirms exactly which handler was
dispatched), and the handler-lifecycle trio `ovos.intent.handler.start` →
`ovos.intent.handler.complete` / `ovos.intent.handler.error` to see whether the handler ran to
completion or raised. Filter `ovos-busmon` by the specific skill's ID to isolate its traffic.
See [Bus Events Reference](bus-events.md#intent-matching-context) and
[Troubleshooting: Stage 5](troubleshooting.md#stage-5-did-the-skill-handler-raise).

---

*Source code: [ovos-core](https://github.com/OpenVoiceOS/ovos-core),
[ovos-padatious-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-padatious-pipeline-plugin),
[ovos-adapt-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-adapt-pipeline-plugin),
[ovos-m2v-pipeline](https://github.com/OpenVoiceOS/ovos-m2v-pipeline),
[ovos-hierarchical-knn-pipeline](https://github.com/OpenVoiceOS/ovos-hierarchical-knn-pipeline),
[ovos-common-query-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin),
[ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client),
[ovos-busmon](https://github.com/OpenVoiceOS/ovos-busmon).*

---
**Read next:** [Adapt Pipeline](adapt-pipeline.md) · [Padatious Pipeline](padatious-pipeline.md)
**Related:** [Troubleshooting & Debugging](troubleshooting.md) · [Building Your Pipeline](building-your-pipeline.md) · [Pipelines Overview](pipelines-overview.md) · [Bus Events Reference](bus-events.md)
