# Language Selection and Disambiguation

<!-- agent-hint
covers: how ovos-core resolves the language of an utterance, the language helpers, and multilingual intent matching
source: OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/util/__init__.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/language.py, OpenVoiceOS/ovos-config:ovos_config/locale.py, OpenVoiceOS/ovos-utils:ovos_utils/lang/__init__.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: lang-support.md
-->

!!! success "Maturity: Mature ⬤⬤⬤⬤⬤"
    Long-lived, well-tested, and actively maintained. This is `ovos-core` internals. You can depend on it. Rated by [repository health](maturity.md), not version.

!!! tip "Just want to change your language?"
    See [Language Support](lang-support.md) instead. The sections below cover internals: how
    `ovos-core` picks a language for a given utterance internally, not how to configure one.

!!! abstract "In a nutshell"
    Every utterance has a language. `ovos-core` resolves it from the signals on the message
    `context`, before it tries to match an intent. If no signal is valid, it uses the language
    of the message or of its session, and then your configured default. If you only ever use
    one language, the default `lang` in `mycroft.conf` is all that matters, and you can skip
    the details below.

OpenVoiceOS is designed to be multi-language from the ground up. `ovos-core` uses the logic below to determine which language should be used for a given user utterance.

To switch your assistant's language, set `lang` in `mycroft.conf` to the new default. To
understand a second language as well, without replacing the primary one, list it under
`secondary_langs`. See [Make It Yours](personalize.md#change-your-language) for the config
snippet. Everything below explains how `ovos-core` picks a language per utterance once
those keys are set.

`ovos-core` makes that decision from the message. It reads `stt_lang`, `request_lang` and
`detected_lang` from the message `context`. For the fallback it reads `data.lang`, then
`context["lang"]`, then the `lang` of the session. It does not read `stt_lang`,
`request_lang`, `detected_lang`, `secondary_langs` or `output_lang` from the session object.
A client that sends `stt_lang`, `request_lang` or `detected_lang` must put it directly in
`context`. For the definition of each session language field, see
[Session Aware Skills — Language signals](session.md#language-signals).

---

## The Disambiguation Logic

When an `ovos.utterance.handle` message (legacy: `recognizer_loop:utterance`) arrives on the
[messagebus](bus-service.md), `ovos-core` (specifically the `IntentService`) runs a
disambiguation routine to decide which language to use for intent matching.

```mermaid
flowchart TD
    A[ovos.utterance.handle arrives] --> B{context has stt_lang?}
    B -- yes, valid --> V[Use it]
    B -- no / invalid --> C{context has request_lang?}
    C -- yes, valid --> V
    C -- no / invalid --> D{context has detected_lang?}
    D -- yes, valid --> V
    D -- no / invalid --> F["Fall back to the message language: data.lang, context lang, session lang, then configured default"]
    V --> M[Match intent in resolved language]
    F --> M
```

*Diagram:* The flow starts when the utterance message arrives. It checks `stt_lang`, `request_lang` and `detected_lang` in that order. If none is valid, it uses the message language. It ends when the intent is matched in the resolved language.

*"Valid"* means the candidate passes against `valid_langs` via `closest_lang` (see below).
The service inspects the message's `context` dict and picks the **first** of these keys that
is present *and* resolves to a valid language:

| Priority | Context Key | Source |
|---|---|---|
| **1** | `stt_lang` | Set by an [audio transformer](audio-transformers.md) that detects the language of the speech. The listener transcribes in that language. A [wake word](wake-word-plugins.md) with a fixed `utterance` also sets it. |
| **2** | `request_lang` | Volunteered by the source (e.g., a remote client). |
| **3** | `detected_lang` | Set by a [Transformer](transformer-plugins.md) plugin. One example is the [bidirectional translation](bidirectional-translation.md) [utterance transformer](utterance-transformers.md) with its `verify_lang` option on. |

For a voice command, [`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener) checks the `stt_lang` of an audio transformer before `ovos-core` gets it. It compares the primary language subtag with `lang` and `secondary_langs`. If the language is not enabled, or has the same primary subtag as `lang`, the listener writes the configured `lang` into `stt_lang`. That value is valid, so `ovos-core` uses it and does not read `request_lang` or `detected_lang`.

The message language itself is resolved by `get_message_lang()`, which checks `message.data["lang"]` first and then `message.context["lang"]`. If neither is present, it looks for a session on the message (`context["session_id"]` or `context["session"]`) and uses that session's `lang`. Only a message with no session at all falls back to the system `lang` from `mycroft.conf`. `ovos-dinkum-listener` puts `data.lang` on each utterance that it sends, so for voice input `data.lang` is the message language.

The intent message that the intent service dispatches has the language of the match in `message.data["lang"]`. Skills read the language of the turn from that message. A pipeline plugin receives the language to match as the `lang` argument of its match method.

!!! warning "Alpha channel only"
    - The intent service does not change `session.lang`, which keeps the user's language for the whole session. A stable `ovos-core` writes the resolved tag to `session.lang` too.
    - A wake word with a fixed `utterance` sets `stt_lang`. A stable `ovos-dinkum-listener` sets only `context["lang"]` and `data.lang` for it.
    - The utterance topic is `ovos.utterance.handle`. A stable `ovos-core` listens for `recognizer_loop:utterance`.

### Validation against `valid_langs`

Each candidate above is validated against the enabled-language list before it is accepted. That list is taken from `message.context["valid_langs"]` if the source provided one, otherwise from `get_valid_languages()` (i.e. `lang` + `secondary_langs` in `mycroft.conf`). OVOS uses the `closest_lang` helper (from `ovos_spec_tools`) to find the closest match:

*   If a candidate matches an enabled language within a "distance" of `10` (standard regional difference, e.g. `en-au` ↔ `en-us`), the candidate is accepted. OVOS keeps the candidate tag itself (for example `en-AU`), not the enabled tag it matched.
*   If a candidate does not match, it is **skipped** (a warning is logged) and the next priority key is tried.

The fallback message language is not validated. `ovos-core` uses a `data.lang` that is not in the enabled list.

---

## Language Helper Utilities

Developers should use the language helpers from **[`ovos-spec-tools`](https://github.com/OpenVoiceOS/ovos-spec-tools)**
(see [Spec Tools library](spec-tools-lib.md)). `standardize_lang()` normalizes a tag, e.g.
`"en-us"` → `"en-US"`. `closest_lang()` picks the closest enabled language. These are what
`ovos-core` itself uses.

!!! warning "Alpha channel only"
    `ovos-spec-tools` has prereleases only: `pip install -U --pre ovos-spec-tools`. A stable
    `ovos-core` uses `standardize_lang_tag` from `ovos_utils.lang`, and a stable `ovos-utils`
    does not mark the helpers below as deprecated.

!!! note
    The legacy [`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils) `ovos_utils.lang`
    helpers below (`standardize_lang_tag`, `get_language_dir`) are **deprecated** in favor of
    the `ovos_spec_tools` helpers above. They are documented here because existing skills
    reference them.

### `standardize_lang_tag(lang_code, macro=True)`
Normalizes a language tag to a canonical form (e.g., `"en-us"` -> `"en-US"`). With `macro=True`, the default, it also replaces a member language with its macrolanguage (e.g., `cmn` -> `zh`).

### `get_language_dir(base_path, lang="en-US")`
It scans a directory (like `locale/`) and returns the best matching subdirectory for the requested language, and tolerates regional variations. It returns `None` when no subdirectory is close enough. For new code, use `closest_lang()` or `ovos_spec_tools.LocaleResources`.

---

## Configuration Helpers

The [`ovos-config`](https://github.com/OpenVoiceOS/ovos-config) library (`ovos_config.locale`) provides helpers to retrieve language settings from `mycroft.conf`.

### `get_default_lang(config=None)`
Returns the primary language tag for the system (the `lang` key).

!!! warning "Alpha channel only"
    `get_default_lang()` and `get_primary_lang_code()` are deprecated. A stable `ovos-config` does not mark them as deprecated. Reading the configuration directly works on each channel.

Read the configuration directly:

```python
from ovos_config import Configuration

lang = Configuration().get("lang", "en-us")
```

### `get_primary_lang_code(config=None)`
**Deprecated**, with no replacement. Returns the primary subtag of the `lang` key (e.g. `en`) rather than the full BCP-47 tag.

### `get_valid_languages()`
Returns the set of all enabled language tags (`lang` plus `secondary_langs`). This is what the Intent Service validates candidate languages against.

---

## Multilingual Intent Matching

If `multilingual_matching` is enabled under the `"intents"` section of `mycroft.conf`, the retry is **per pipeline stage**, not a second whole-pipeline pass. A stage is one entry of the pipeline, so a plugin with `-high`, `-medium` and `-low` entries has three stages. For each stage in priority order, the orchestrator first tries it in the primary disambiguated language. If that stage gives no accepted match, the orchestrator retries the *same* stage in the other enabled languages until one matches, and only then advances to the next stage.

```json
{
  "intents": {
    "multilingual_matching": true
  }
}
```

This allows switching between languages without manual reconfiguration. The option is off by default. When it is on, each pipeline stage that gives no accepted match in the primary language runs again for each other enabled language. A match in a secondary language at an earlier stage wins over a match in the primary language at a later stage. The dispatched intent message has the matched language in `data["lang"]`.

---

*Source code: [OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core).*

---
**Read next:** [Customizing Language Resources](lang-customization.md)
**Related:** [Language Support Overview](lang-support.md) (incl. [switching an install's language](lang-support.md#auto-configuration)) · [Sessions (multi-user state)](session.md) · [Intent Service](intent-service.md)
