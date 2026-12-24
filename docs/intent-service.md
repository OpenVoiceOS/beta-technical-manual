# Intent Service

<!-- agent-hint
covers: the intent service of ovos-core: utterance flow, language choice, sessions, match dispatch, handler lifecycle and bus topics
source: OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/dispatcher.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/manifest.py, OpenVoiceOS/ovos-core:ovos_core/transformers.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/handler.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/session.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-utils:ovos_utils/events.py, OpenVoiceOS/architecture:session-1.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: life-of-an-utterance.md
-->

!!! success "Maturity: Mature ⬤⬤⬤⬤⬤"
    Long-lived, well-tested, and actively maintained. You can depend on it. Rated by [repository health](maturity.md), not version. See also [Intent Design](intents.md) for how a skill defines the keyword and template intents this service matches.

!!! abstract "In a nutshell"
    The Intent Service is the part of OpenVoiceOS that figures out what you actually meant.
    Once the [Speech Service](speech-service.md) has turned your words into text, this
    service reads that text and decides which skill should handle it, much like a
    receptionist hearing your request and directing you to the right desk. It tries a series
    of matchers in order and stops at the first one confident enough to respond. New to the
    terms? See the [Glossary](glossary.md).

**Module:** `ovos_core.intent_services.service.IntentService`: [`ovos_core/intent_services/service.py`](https://github.com/OpenVoiceOS/ovos-core/blob/dev/ovos_core/intent_services/service.py)

??? info "📐 Formal specification"
    The utterance lifecycle, the `match(utterances, lang, session) → Match` contract (the third
    argument is the utterance `Message`, from which a plugin reads the session via
    `message.context["session"]`), **first-match-wins** ordering, and the
    dispatch/handler-lifecycle events are specified by
    **[OVOS-PIPELINE-1: Utterance Lifecycle & Pipeline](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**.
    What an intent *is* (keyword vs template) and the match-result shape come from
    **[OVOS-INTENT-3: Intent Definition](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-3.md)**.
    How skills declare intents and entities on the bus comes from
    **[OVOS-INTENT-4: Intent & Entity Registration](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-4.md)**.
    See also the [spec index](architecture-specs.md). `IntentService` is the reference
    **orchestrator** of this lifecycle. The spec topic names below are canonical.

`IntentService` is the component of [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) responsible for routing user utterances through the configured **Intent Pipeline** until a match is found.

**In plain terms:** this is the part that takes the words you said and figures out *which*
skill should answer. It runs each matcher in your pipeline in order, such as stop, converse,
padatious, and adapt, and stops at the first one confident enough to handle the request.

---

??? abstract "Technical Reference"

    - `IntentService.handle_utterance()`: [`ovos_core/intent_services/service.py`](https://github.com/OpenVoiceOS/ovos-core/blob/dev/ovos_core/intent_services/service.py). Main entry point for processing utterances.


    - `IntentService._emit_utterance_handled()`: [`ovos_core/intent_services/service.py`](https://github.com/OpenVoiceOS/ovos-core/blob/dev/ovos_core/intent_services/service.py). Terminal callback that emits the handled/complete message once a matcher's handler chain finishes.


    - `OVOSPipelineFactory.load_plugin()`: [`ovos_plugin_manager/pipeline.py`](https://github.com/OpenVoiceOS/ovos-plugin-manager/blob/dev/ovos_plugin_manager/pipeline.py). Factory that builds matcher pipeline plugins from config (`get_installed_pipeline_ids()` lists them).
    

!!! warning "Alpha channel only"
    This page describes the intent service of the `ovos-core` prereleases. The stable
    `ovos-core` 2.1.1 is different. For example:

    - It takes utterances from `recognizer_loop:utterance` only. It does not write
      `context.utterance_id`.
    - It emits the dispatch message directly. It does not emit `ovos.intent.matched` or the
      handler-lifecycle trio, and it does not wait for a done-signal.
    - With no match it emits `complete_intent_failure`, not `ovos.intent.unmatched`.
    - It writes the resolved language to `session.lang`.
    - It does not use `session.intent_context`. It has no intent manifest and no rule for
      reserved `intent_name` values.

## Utterance Handling Flow

When an `ovos.utterance.handle` message (legacy: `recognizer_loop:utterance`) arrives on the bus, it triggers the lifecycle entry point of [OVOS-PIPELINE-1 §9.1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md):

!!! warning "The orchestrator stamps its own `utterance_id`"

    At entry the orchestrator writes a fresh uuid into `context.utterance_id`, replacing whatever the entry message carried (OVOS-PIPELINE-1 §9.1.1). An id supplied by whatever produced the utterance is not the lifecycle identifier, so a bridge or satellite that sets one for its own tracing must not expect to see it again: everything downstream correlates on the orchestrator's value, which `Message.reply` and `Message.forward` propagate. Once stamped, no component overwrites it.


```mermaid
flowchart TD
    START(["ovos.utterance.handle<br/>(legacy: recognizer_loop:utterance) §9.1"])
    START --> UT["UtteranceTransformersService.transform()<br/>utterance-transformer chain, TRANSFORM-1 §3.2"]
    UT --> MT["MetadataTransformersService.transform()<br/>metadata-transformer chain, TRANSFORM-1 §3.3"]
    MT --> LANG["disambiguate_lang()<br/>pick the best language"]
    LANG --> SESS["_validate_session()<br/>get/create Session"]
    SESS --> MATCH{"for each pipeline plugin, in order<br/>match(utterances, lang, session) §4, §6.2"}
    MATCH -->|match found| MATCHED["ovos.intent.matched (§9.2) → dispatch → handler trio (§8)"]
    MATCH -->|no match| MATCH
    MATCH -->|no plugin matched| UNMATCHED["ovos.intent.unmatched (§9.3,<br/>legacy: complete_intent_failure)"]
```

*Diagram: an incoming ovos.utterance.handle message flows through utterance and metadata transformers, language and session resolution, and the ordered pipeline-plugin match loop, ending in either a dispatched ovos.intent.matched or, if the orchestrator accepts no match, ovos.intent.unmatched.*

Reading top to bottom: an incoming utterance is first reshaped by the utterance- and
metadata-transformer chains. Then the best language and a `Session` are resolved once, up
front. Every pipeline plugin after that point sees the same already-prepared utterance and
session. It also sees the same language, unless [multilingual matching](#multilingual-matching)
is on. The plugins themselves are then tried strictly in configured order.

The first match that the orchestrator accepts wins. The orchestrator refuses a match, and
continues with the next candidate, when:

- `match_type` is empty.
- The skill is in `session.blacklisted_skills`.
- The intent is in `session.blacklisted_intents`.
- A required slot that the intent declares is missing, and the intent context cannot fill it.
- The `requires_context` or `excludes_context` gate of the intent is not satisfied.

If no plugin gives an accepted match, the lifecycle ends in `ovos.intent.unmatched`.

!!! warning "Alpha channel only"
    The stable `ovos-core` 2.1.1 refuses a match only for the two blacklists. The other three
    checks need a prerelease.

The diagram does not show cancellation. If a transformer sets `context["canceled"]`, the
orchestrator plays the cancel sound (`sounds.cancel`). It emits `ovos.utterance.cancelled`
and then `ovos.utterance.handled`. No pipeline plugin runs.

!!! warning "Alpha channel only"
    **Typed slots.** After the session step and before the first matcher, one typed-slots
    transformer can write `message.data["typed_slots"]`. Its configuration section is
    `typed_slots_transformers`. See
    [Transformer Plugins](transformer-plugins.md#7-typed-slots-transformers).

    The orchestrator can also pass over a plugin:

    - Each `match` call has a time limit (`intents.match_timeout`, default 10 s). A call past
      the limit counts as a decline. See
      [Intent pipeline limits](core.md#intent-pipeline-limits) for the limit and worker settings.
    - A plugin in `intents.blacklisted_pipelines` is not loaded.
    - A plugin in `session.blacklisted_pipelines` is skipped for that session.

Every lifecycle terminates with exactly one `ovos.utterance.handled` (§9.5), the universal end-marker, whether or not anything matched.

## Language Disambiguation

The language for an utterance is chosen based on a priority list from message context keys:

1. `stt_lang`: language used by [STT](stt-plugins.md) to transcribe.


2. `request_lang`: volunteered by the source (e.g. a remote client).


3. `detected_lang`: detected by a transformer plugin.


4. If none of these applies: `message.data["lang"]`, then `message.context["lang"]`, then the `lang` of the session of the message, then `lang` from the configuration.

The orchestrator validates each of the three context signals against the enabled languages. These are `valid_langs` from the message context or, when the context has none, `lang` and `secondary_langs` from the configuration. The comparison uses `closest_lang()` from [`ovos_spec_tools`](https://github.com/OpenVoiceOS/ovos-spec-tools), which accepts near matches such as `en` and `en-US`. A signal that is not enabled is skipped. The fallback in step 4 is not validated.

The orchestrator writes the resolved tag to `message.data["lang"]`. It does not change `session.lang`, which stays the same for the full session (OVOS-SESSION-1 §3.2.1). The dispatch message and `ovos.intent.matched` carry the match language in `data["lang"]`.

!!! warning "`ovos-core` does not follow the order of the specification"
    [OVOS-SESSION-1 §3.2.7](https://github.com/OpenVoiceOS/architecture/blob/dev/session-1.md)
    makes this order mandatory: `data.lang`, `stt_lang`, `detected_lang`, `request_lang`, the
    session `lang`, the deployment default. The first value that is present and enabled wins.
    `ovos-core` is different in two points. It reads `request_lang` before `detected_lang`. It
    reads `data.lang` only after the three context keys.

## Multilingual Matching

When `intents.multilingual_matching` is enabled, the language fallback is **per pipeline
plugin**, not a second whole-pipeline pass. For each plugin in priority order, the
orchestrator first tries it in the primary language. If that plugin gives no accepted match,
it retries the *same* plugin in every other configured language, and only then advances to the
next plugin. A consequence is that a match of a higher-priority plugin in another language wins
over a lower-priority plugin that would match in the primary language. The orchestrator never
tries that lower-priority plugin. When the config is off, every plugin is tried in the primary
language only.

This option is off by default. It is an `ovos-core` extension: OVOS-SESSION-1 §3.2.7 does not
allow a match in a second language.

## Session Management

Each utterance is associated with a `Session`.

- The per-session `intent_context` (`session.intent_context`) decays: entries carry an
  `expires_at` computed from the `context.timeout` config (minutes, default 2), or a
  `turns_remaining` budget, and a re-set refreshes the expiry. This includes entries
  written through `set_context` (see [Conversational Context](context.md)). This is what
  "expires," not the session itself. The
  `"default"` session is persisted in-process by the orchestrator, not destroyed. See
  [Session Aware Skills](session.md).


- **Named sessions** have a `session_id` other than `"default"`, for example those from [HiveMind](hivemind-agents.md) clients (see the [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/)). The orchestrator reads the session of each utterance from the `context.session` of its message. The client keeps the returned `context.session` and sends it with its next utterance.

    !!! warning "Alpha channel only"
        The `ovos-core` prereleases keep no copy of a named session after the utterance
        (OVOS-SESSION-2 §2.2). The stable `ovos-core` 2.1.1 keeps the last copy of each named
        session in `SessionManager.sessions`.


- Session state (active skills, pipeline, blacklists) is serialized into every reply message under `context.session`.

## Intent Match Emission

When a pipeline plugin returns a match:

1. `IntentTransformersService.transform(match)`: the **intent-transformer chain** post-processes the match (OVOS-TRANSFORM-1 §3.4).


2. Build the dispatch message (`message.reply(match.match_type, …)`) with `match.match_type` as the message type.


3. Activate the skill in the session (`sess.activate_skill(skill_id)`) and emit `{skill_id}.activate` for the skill's callback. The orchestrator skips this step for a match without a `skill_id`, for a skill that deactivated itself during this utterance, and for the cases in the reserved `intent_name` note below.


4. Emit `ovos.intent.matched` (§9.2), a notification that a plugin claimed the utterance.


5. Wrap the dispatch in the **handler-lifecycle trio**. The orchestrator emits `ovos.intent.handler.start`, then exactly one of `ovos.intent.handler.complete` / `ovos.intent.handler.error` (§8). The skill's intent handler runs between them.

    !!! note "The trio is orchestrator-owned, but the handler has to signal done"
        The orchestrator emits `start` before the dispatch and exactly one of `complete`
        (normal return) or `error` (exception) after it, each `forward`-derived from the
        dispatch message so `context` and `session` are preserved. The payload is
        `{skill_id, intent_name}`, plus `exception` on the `error` leg. The dispatch is never
        re-emitted. A handler's own messages (a skill calling `self.speak()` emits
        `ovos.utterance.speak`) are not part of the trio's bookkeeping.

        What closes the trio, though, is the **framework done-signal**
        `mycroft.skill.handler.complete` / `.error`. Dispatch is a bus emit, not a function
        call, so there is no return for the orchestrator to observe. `OVOSSkill` (from
        [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop)) emits the
        done-signal for you. A handler that is not an `OVOSSkill` — a plugin-bundled handler,
        a bridge, a satellite — must emit it itself. If it does not, the dispatch stays
        in-flight until the backstop timer fires (`DEFAULT_HANDLER_TIMEOUT`, five minutes;
        `intents.handler_timeout`) and every one of its turns ends as a timeout `error`.

        Build the done-signal with `forward` from the dispatch message, so that
        `context.session`, `context.skill_id` and `context.utterance_id` stay. Put
        `intent_name` in `data`, and for `.error` also `exception`. A signal that carries
        another session does not close the dispatch.

        !!! warning "Alpha channel only"
            The `HandlerLifecycle` context manager in `ovos_bus_client.handler` emits these
            signals. Give it `data={"intent_name": ...}`. It is in
            [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client) 2.6.0a1 and
            later. The stable `ovos-bus-client` 1.5.0 does not have it.

## Threading and Failure Model

Skills run **in the same process** as `ovos-core`. The `SkillManager` thread loads and
supervises them, not a separate process per skill. Each skill talks to the bus either through
`ovos-core`'s single shared connection (`websocket.shared_connection: true`, the default), or,
if set to `false`, through its own private connection. See
[messagebus Configuration](bus-service.md#configuration).

Each skill's handlers (intents, converse, events) run inside `create_wrapper()` (from
[`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils)). The bus client runs each handler
call on a thread pool. Handlers therefore run concurrently, and this includes two handlers of
the same skill. If the handlers of a skill share state, protect that state with a lock.

With `websocket.shared_connection: true` (the default), `ovos-core` and the skills that it
loads use one bus connection, and thus one pool. The pool has the default size of the Python
`ThreadPoolExecutor`. A slow handler holds one worker. Other handlers wait only when all
workers are busy. With `false`, each skill has its own connection and its own pool.

`create_wrapper()` runs the
handler inside a `try`/`except`/`finally`. An uncaught exception is caught, logged, and
reported via the handler's `.error` message, and unless `speak_errors=False`, spoken back to
the user as a generic "I ran into an error" style dialog. It never crashes `ovos-core` or the
offending skill's process. A handler can also raise `AbortEvent` to end the current handler run
early and skip the `.error` path, treating it as a normal (early) completion instead of a
failure.

## Intent Query API

External tools can query the pipeline without triggering a skill action:

```text
intent.service.intent.get  {utterance: "...", lang: "..."}
  → intent.service.intent.reply  {intent: {...} | null, utterance: "..."}

```

`intent` in the reply holds the slots of the match and these fields:

| Field | Value |
|---|---|
| `intent_name` | The match type, for example `<skill_id>:<intent_name>` |
| `intent_service` | The pipeline entry that matched |
| `skill_id` | The skill of the match |
| `handler` | The name of the match method |

The query does not run the transformer chains, the multilingual retry, the match time limit,
or the checks that refuse a match (blacklisted skills and intents, required slots, context
gates). Its answer can thus be different from the result of a real utterance.

!!! warning "Alpha channel only"
    The optional `exclude_pipeline` key holds a list of substrings. The query skips each
    pipeline entry that contains one of them, for example `["converse"]`.

## Bus Events Handled

| Event | Handler |
|---|---|
| `ovos.utterance.handle` (legacy: `recognizer_loop:utterance`) | `handle_utterance` |
| `add_context` | `handle_add_context` |
| `remove_context` | `handle_remove_context` |
| `clear_context` | `handle_clear_context` |
| `intent.service.intent.get` | `handle_get_intent` |
| `intent.service.skills.deactivate` | `_handle_deactivate` |
| `intent.service.pipelines.reload` | `handle_reload_pipelines` |

!!! warning "Alpha channel only"
    `IntentService` also handles these topics, through its dispatcher and its intent manifest:

    | Event | Handled by |
    |---|---|
    | `mycroft.skill.handler.complete` / `.error` | `IntentDispatcher` |
    | `ovos.intent.register.keyword` / `.template`, `ovos.intent.deregister` | `IntentManifest` |
    | `ovos.intent.enable` / `.disable` | `IntentManifest` |
    | `ovos.skill.loaded`, `ovos.skill.deregister` | `IntentManifest` |
    | `ovos.intent.list`, `ovos.intent.describe`, `ovos.skills.list` | `IntentManifest` |

The `*_context` events (`add_context` / `remove_context` / `clear_context`) are **legacy-compat
input topics**:
[OVOS-CONTEXT-1](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-context.md) §5.0
defines no context-mutation topic — the session is the only context write path. Modern emitters
write `session.intent_context` directly; these handlers survive only so pre-§5.0 skill processes
whose `set_context()` wrapper emits the old messages keep working (a redundant idempotent
write-through). See [Session Aware Skills](session.md).

!!! note "INTENT-4 registration topics"
    Skills broadcast their intent and entity registrations on the canonical
    [OVOS-INTENT-4](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-4.md) topics:
    `ovos.intent.register.keyword`, `ovos.intent.register.template`, `ovos.intent.deregister`,
    `ovos.intent.enable` / `.disable`. They exist alongside the legacy `register_intent` /
    `register_vocab` events, so pipeline plugins can consume the spec topics while skills on
    the legacy events keep working. Registrations are broadcast, not addressed. Every
    interested plugin indexes them in parallel, and the orchestrator keeps a passive manifest
    it serves through `ovos.intent.list` and `ovos.intent.describe`.

!!! note "Reserved `intent_name` values"
    [OVOS-PIPELINE-1 §7.3](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)
    keeps a registry of `intent_name` values leased to a pipeline-plugin role: `converse`,
    `response`, `stop`, `fallback` and `common_query`. A skill or pipeline **must not** register
    a reserved name under INTENT-4. A skill subscribes to the reserved dispatch topic by
    framework convention instead. The spec reserves these names, but `ovos-core`'s intent
    manifest logs a reserved-name registration at WARN and does not index it.
    A reservation is a namespace lease, not a dispatch change. Reserved-name dispatches get
    context stamping, routing and the handler trio like any other dispatch. The one difference
    is the `session.active_handlers` push and its `{skill_id}.activate` message. `ovos-core`
    suppresses them for the reserved names `converse`, `response`, `stop` and `common_query`.
    It also suppresses them for every match from the converse and common-query pipeline
    plugins. A `fallback` dispatch pushes an activation. See
    [Life of an Utterance](life-of-an-utterance.md). See [Converse](converse.md) for how
    reserved names interact with converse and context handling.

---
**Read next:** [Skill Installer](skill-installer.md) · [Concepts Overview](concepts-overview.md)
**Related:** [Pipelines Overview](pipelines-overview.md) · [Life of an Utterance](life-of-an-utterance.md) · [Debugging Intent Matching](debugging-intent-matching.md) · [Language Selection](lang-selection.md) · [Transformer Plugins](transformer-plugins.md) · [Intent Transformers](intent-transformers.md) · [Bus Events](bus-events.md) · [Intent Design](intents.md) · [Formal Specifications](architecture-specs.md) · [Speech Service](speech-service.md)
