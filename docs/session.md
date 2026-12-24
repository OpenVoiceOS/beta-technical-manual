# Session Aware Skills
<!-- agent-hint
covers: the session carrier, SessionManager, language signals, presentation preferences and per-session state in skills
source: OpenVoiceOS/ovos-bus-client:ovos_bus_client/session.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/session.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-skill-parrot:__init__.py, JarbasHiveMind/HiveMind-core:hivemind_core/protocol.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: lang-selection.md
-->

!!! success "Maturity — Mature ⬤⬤⬤⬤⬤"
    Long-lived and actively maintained. Depend on it freely. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    One OVOS device can talk to several people at once: your phone, a kitchen speaker, and other connected devices may all be asking it things at the same time. A *session* is simply the information that says who is asking and in what language. If your skill remembers anything between requests, like a running game or a chat history, it needs to keep each person's information separate so two users don't get each other's answers, much like separate tables at a restaurant. Key that state by `session_id` instead of stashing it in a single instance variable. The sections below show how to make a skill session aware. New terms are explained in the [Glossary](glossary.md).

??? info "Formal specification"
    **SESSION-1 is the field registry.** Other specs *claim* fields into it (e.g. `intent_context` → CONTEXT-1, the transformer-chain lists → OVOS-TRANSFORM-1). See also the [spec index](architecture-specs.md).

    - **[OVOS-SESSION-1 — Session Carrier](https://github.com/OpenVoiceOS/architecture/blob/dev/session-1.md)**: the session's wire shape and field registry.
    - **[OVOS-SESSION-2 — Session Lifecycle & State Ownership](https://github.com/OpenVoiceOS/architecture/blob/dev/session-2.md)**: who owns and may mutate session state, and the reserved `"default"` device-local session.
    - **[OVOS-CONTEXT-1 — Intent Context](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-context.md)**: the decaying per-session `intent_context` that gates which intents may match across turns.

    ```mermaid
    flowchart LR
        Sat["Voice satellite / HiveMind node"] -->|Message + Session| Bus["Messagebus"]
        Bus --> SM["SessionManager"]
        SM -->|"default" session, device-local| Core["ovos-core orchestrator"]
        SM -->|named session_id, external client| Core
        Core -->|SessionManager.get message| Skill["Skill"]
    ```

    *Diagram:* The flow starts at the voice satellite or HiveMind node, passes through the messagebus and SessionManager, and ends at the skill, branching on whether the session is the device-local "default" session or a named external session_id.

If you want your skills to handle simultaneous users, make them **Session** aware.

Each remote client, usually a [voice satellite](https://jarbashivemind.github.io/HiveMind-community-docs/satellites/), sends a `Session` with the `Message`.

Your skill should keep track of any session-specific state separately, for example a chat history.

> **WARNING**: Stateful Skills need to be Session Aware to play well with [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/)

## SessionManager

`SessionManager` is part of [ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client).
[ovos-core](https://github.com/OpenVoiceOS/ovos-core) stores the default session, and
[ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop) gives skills the session properties.
You can access the `Session` in a `Message` object through the `SessionManager` class.

```python
from ovos_bus_client.session import SessionManager
from ovos_workshop.skills import OVOSSkill


class MySkill(OVOSSkill):

    def on_something(self, message):
        sess = SessionManager.get(message)
        print(sess.session_id)

```

!!! warning "Alpha channel only"
    The session behavior on this page needs prerelease packages:
    `pip install -U --pre ovos-bus-client ovos-core ovos-dinkum-listener`, and `pip install -U --pre hivemind-core` on a
    HiveMind server. The stable `ovos-bus-client` 1.5.0 has no `SessionManager.fold_inbound`.
    Its `SessionManager.get(message)` stores each named session in `SessionManager.sessions`.
    Its session holds the nested `location` of `mycroft.conf`, `city` included, when the
    message carries no `location`. The stable `hivemind-core` 4.0.0 adds no prefix to the
        `session_id` of a client. The stable `ovos-dinkum-listener` 0.5.0 does not write
    `context.stt_lang` for a wake word. It writes only `context.lang`.

A message that originates on the device itself normally carries the reserved `session_id` `"default"`. An external client chooses its own `session_id`. It is an opaque string, not necessarily a UUID. For a non-admin client, [`hivemind-core`](https://github.com/JarbasHiveMind/HiveMind-core) adds a prefix that identifies the client (`<namespace>:<session_id>`), so two clients that declare the same id do not share a session. An admin client keeps the id that it declares. The `"default"` session is special: it is the device-local session whose state the orchestrator holds and persists in-process, rather than receiving it from a client on every message (OVOS-SESSION-2 §5).

A `session_id` that cannot serve as an identity, absent, `null`, empty, or any non-string value, resolves to `"default"` rather than minting a fresh session. This applies wherever OVOS reads a session carrier. `hivemind-core` instead gives a client message with no `session_id` the session id of the connection.

`SessionManager.get(message)` is a pure read. It never writes the store. The default session is folded into the store exactly once per utterance, at intake, by `SessionManager.fold_inbound`. This happens before any handler runs. `SessionManager.get` only returns the live object; it never re-triggers a write. Call it anywhere in a component.

!!! warning "Always pass the message when you read a session"
    That intake fold happens in the **orchestrator's** process (`ovos-core`). A separate
    process (an out-of-process skill container, the GUI, a satellite) does not copy the
    sessions of the messages that it receives into its own store. The legacy
    `ovos.session.update_default` message updates its default session.

    For a named session, `SessionManager.get(message)` builds the session from the carrier
    of the message. A non-admin HiveMind satellite always has a named session. For the
    `"default"` session, `get` returns the local store of the process and ignores the
    carrier. In a separate process, use
    `Session.deserialize(message.context.get("session"))` to read a default-session field
    that arrived on a message.

    `SessionManager.get()` with no argument finds the message that the handler processes.
    Outside a handler it returns the local default session. Pass the message explicitly,
    `SessionManager.get(message)`, wherever you have one.
    [dig_for_message](dig-for-message.md) explains how that dig finds the message, and why
    a handler that runs off the dispatch thread can find the wrong one or none at all.

For a named session, repeated calls to `SessionManager.get(message)` for the same message return the same bound `Session` object. A message derived from it, `message.forward(...)`, `message.reply(...)`, or a bus response, carries that bound object's current state, not a stale copy of the carrier the original message arrived with. Mutate the `Session` object `get` returned. Do not edit `message.context["session"]` directly after calling `get`: the bound object wins when a derived message is stamped.

!!! info "One microphone, one conversation"
    Because everything the on-device microphone hears lands in the single `"default"`
    session, two people in the same room cannot hold independent multi-turn conversations
    with the same device: their turns interleave in one shared context. Separate
    conversations require separate clients (a HiveMind satellite, a phone app), each of
    which gets its own `session_id`.

!!! warning "A bare `session_id` does not carry state — replay the whole session"
    A client owns its named session (OVOS-SESSION-2 §2.5). `ovos-core` keeps no state for a
    named `session_id` between utterances: it builds the session from the carrier of each
    message alone. So a client must send the **complete serialized session** on each
    message, not only the `session_id` string. From Python that is `Session.serialize()`.
    From any other language it is the JSON object in `context.session` of the frames that
    the server sends you. The OVOS-SESSION-1 spec defines its fields, see the
    [JSON round trip](bus-recipes.md#from-a-non-python-client-the-json-round-trip). A
    message that carries only `session_id` gets the deployment defaults and an empty
    `intent_context`.

    Through HiveMind, `hivemind-core` lays the fields of each message over the session that
    the client declared in its HELLO. So a declared field stays when a message omits it,
    except `pipeline`. `hivemind-core` does not add the `intent_context` that OVOS writes
    during a turn to that declared session, so the client must send it back.

    No topic is dedicated to sending an updated **named** session to a client. The client
    keeps the session from each reply and sends it back. For the `"default"` session only, `ovos-core` emits
    the legacy `ovos.session.update_default` message after it processes an utterance, and
    when a skill changes the activation or response state of that session. The Python bus
    client copies that payload into its own default session.

    `ovos.session.sync` runs the other way: a client emits it with its own session in
    `data.session` or `context.session`, and `ovos-core` listens for it. For the
    `"default"` session, the receiver merges every carried field into its default session.
    For a named session, only a process whose bus client was built with that `session_id`
    merges the `intent_context` (OVOS-CONTEXT-1 §5.3). `ovos-core` ignores it. A bare
    `ovos.session.sync` with no session carrier is a legacy request for the current default
    session. The answer is an `ovos.session.update_default` message.

    Connecting to the bus does not announce anything either: a client derives its own
    default session from local configuration (OVOS-SESSION-2 §2.7). The Python bus client
    does not copy the sessions of observed messages into that default session.

!!! note "A present-but-malformed session never crashes the bus client"
    `Session.from_message` treats an *absent* `session` key (or an explicit
    `null`) as "use the default session," which is completely normal. A `session`
    key that *is* present but is not a JSON object (a bare string, a number)
    is a different case: a producer bug. Rather than raising and tearing
    down the whole bus connection, the client discards just that one
    malformed message and logs a warning, so one badly-behaved emitter can't
    force every other client into a reconnect loop.

## Language signals

`lang` is one of **six** BCP-47 language fields a session may carry (SESSION-1 §3.2). Each
names a different *kind* of signal. Each is optional and written independently, by
different components or different stages of the pipeline. Their meanings are fixed.
OVOS-SESSION-1 §3.2.7 fixes the order that resolves the one language of an utterance. A stage
that needs a language for a narrower purpose of its own chooses which signal serves that purpose.

| Field | Meaning | Typically written by |
|---|---|---|
| `lang` | The participant's **preferred language**: the stable base signal for the session, and the fallback when nothing per-utterance is available | The client or bridge that opened the session, or the deployment default otherwise |
| `secondary_langs` | Additional languages the participant also speaks, most-preferred first. Never contains `lang` itself | The client or bridge that opened the session |
| `output_lang` | The language the participant wants **replies rendered in**, independently of what they speak | The client, or a user preference. OVOS-SESSION-1 reserves it for reply rendering. The OVOS skill framework and [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio) do not read it |
| `stt_lang` | The language the **speech-to-text stage was configured to assume** for the audio. Diverges from the transcript's language when a speech-translation model is used | The audio input service, before or at STT invocation |
| `request_lang` | The language the **emitter reported** for this utterance: a hint, never authoritative (e.g. the language bound to the wake word that fired) | The emitter: listener, UI selector, or a routing layer |
| `detected_lang` | The language a **detection component** classified the utterance as. May disagree with both `stt_lang` and `lang`. Disagreement is normal | A language-detection plugin or transformer |

Rough guidance on which to read: a component that renders new text can prefer
`output_lang`. Skill dialogs do not read it and use the message language. Constrain a
detector's candidate set with `lang` plus `secondary_langs`.

For intent matching, `ovos-core` reads only `lang` of these session fields, as a fallback.
It reads the keys `stt_lang`, `request_lang` and `detected_lang` at the top level of
`message.context`, not in `context.session`. It takes the first one that matches an enabled
language. If none matches, it uses the message language: `data.lang`, then `context.lang`,
then `session.lang`, then the configured `lang`.

[`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener) writes
`stt_lang` there on the wake word event, and on the utterance of a wake word that has a
configured `utterance`. The value is the `stt_lang` of the wake word, or the configured
`lang` when the wake word sets none. On the utterance of a recorded command, only an audio
transformer plugin writes `stt_lang`. Never assume that a field is present,
and never assume that one equals another.

!!! warning "`data.lang` is per-payload, not session state"
    Many bus topics carry a `data.lang` describing the language of the content *in that
    message*, the utterance just transcribed, the dialog just rendered. It is owned by the
    spec defining the topic, is not a session field, and is not propagated with the session
    (SESSION-1 §3.2.8). A consumer that needs a payload's content language reads `data.lang`
    directly and **must not** assume it equals `session.lang` or any other session signal.
    TTS voice selection keys on `data.lang` for exactly this reason.

See [Language Selection and Disambiguation](lang-selection.md) for how `ovos-core` resolves
these signals into the language it matches an utterance in.

## Intent context

A session also carries `intent_context`: a per-key decaying context store that gates which
intents may match across turns (e.g. "book a flight" setting context so a follow-up "to
Paris" is understood without repeating "flight"). It is a session field claimed into the
SESSION-1 registry by **OVOS-CONTEXT-1**, holding `{value, expires_at}` per key. Each entry
decays via its `expires_at` (computed from the `context.timeout` config value, minutes,
default `2`) or a `turns_remaining` budget, and a re-set refreshes the expiry. This includes
entries written through `set_context` (see [Conversational Context](context.md)). See
[Intent Service](intent-service.md) for how context is set, read, and consumed during
pipeline matching.

## Deployment-owned fields

A [pipeline plugin](pipeline-plugin-authoring.md) that returns `updated_session` may mutate the
session, but not every field is the plugin's to change. `pipeline`, the six transformer-chain
lists (OVOS-TRANSFORM-1 §5), the three blacklist denylists (`blacklisted_skills`,
`blacklisted_intents`, `blacklisted_pipelines`), and `site_id` belong to the deployment, not to a
match round (SESSION-1 §3 / OVOS-PIPELINE-1 §5.5). A plugin must not change these fields in the
session that it returns. To change a deployment-owned field, change it at the deployment. A plugin
can change the fields that the round owns, such as `active_handlers` and `converse_handlers`.

## Presentation preferences

Beyond `session_id` and the language signals, a session carries **presentation
preferences** that follow the session's originator rather than the device.
This is useful when a remote participant (a HiveMind satellite, a different-locale
caller) wants times, dates, units, and place-relative answers rendered for
*their* locale: `location`, `system_unit` (`"metric"` / `"imperial"`), `time_format`
(`"full"` for 24-hour, `"half"` for 12-hour), and `date_format` (e.g. `"DMY"` / `"MDY"`).
All four are optional. An absence falls back to the deployment default.

`location` backs the `location` and `location_timezone` magic properties below.
`self.location` returns the nested `mycroft.conf` shape (`city`, `coordinate`,
`timezone`).

The coordinates and the time zone come from the session, but `city` comes
from the configuration of the process that runs the skill. So `self.location_pretty` names
the city of that device, not the city of a remote client.

`location` (OVOS-SESSION-1 §3.5) recognizes exactly three optional keys: `lat` and `lon`
(decimal degrees, WGS84), and `tz` (an IANA zone name). Everything else, city, country,
offsets, daylight-saving state, is derived out of band and has no wire shape. The one
normative consumer rule: when `location.tz` is present, a consumer must use it to
resolve wall-clock time for that session, and fall back to the deployment timezone
otherwise. `location` is client-owned: a session's originator, not the consumer that
reads it, is the only party allowed to stamp it, and doing so is the sole conformant way
to declare it (OVOS-SESSION-1 §4.1 governs a component deriving *someone else's* session,
not a session's own origin).

Every key in `location` is optional under §3.5, and an object with none of them is the
same as an omitted field. A session that carries no `location` therefore resolves at each
consumer against that consumer's own deployment default.

Across a HiveMind link the
consumer is on the server side. So a satellite that declares nothing reads as the server's
timezone, whatever its own configuration says. The omission is conformant, so the way to
keep the satellite's own timezone is to declare it, not to file a specification defect.

!!! warning "Alpha channel only"
    `ovos-bus-client` 2.11.19a1 or later stamps the field
    (`pip install -U --pre ovos-bus-client`). A process that creates a session and passes no
    `location` declares the `lat`, `lon` and `tz` of its configuration. The default
    `mycroft.conf` sets a location (Lawrence, Kansas, `America/Chicago`). A satellite that
    creates its session with this library and the stock configuration declares that
    position, and it replaces the time zone of the server. Set `location.coordinate` and
    `location.timezone.code` on each satellite. A session that is rebuilt from a received
    carrier keeps what the carrier held. So a component that derives a session that it did
    not originate synthesizes nothing, which is what §4.1 requires.

## Magic Properties

Skills have some "magic properties." Most of them reflect the value of the current
`Session`, and fall back to the configuration. `self.lang` is different: it reads
`data.lang` of the message first, then `context.lang`, then `session.lang`, then the
configured `lang` (see [Language Selection](lang-selection.md)). `self.resources` and
`self.dialog_renderer` follow `self.lang`.

```python
    # magic properties -> depend on message.context / Session
    @property
    def lang(self) -> str:
        """
        Get the current language as a BCP-47 language code. This will consider
        current session data if available, else Configuration.
        """
        
    @property
    def system_unit(self) -> str:
        """
        "metric" or "imperial", from the current Session
        """

    @property
    def date_format(self) -> str:
        """
        Date format (DMY/MDY/YMD), from the current Session
        """

    @property
    def time_format(self) -> str:
        """
        "half" or "full", from the current Session
        """

    @property
    def location(self) -> dict:
        """
        Get the JSON data structure holding location information.
        This info can come from Session
        """

    @property
    def location_pretty(self) -> Optional[str]:
        """
        Get a speakable city name from the configuration of this device.
        The session does not carry a city.
        """

    @property
    def location_timezone(self) -> Optional[str]:
        """
        Get the timezone code, such as 'America/Los_Angeles'
        This info can come from Session
        """
        
    @property
    def dialog_renderer(self) -> Optional[MustacheDialogRenderer]:
        """
        Get a dialog renderer for this skill. Language will be determined by
        message context to match the language associated with the current
        session or else from Configuration.
        """

    @property
    def resources(self) -> SkillResources:
        """
        Get a SkillResources object for the current language. Objects are
        initialized for the current Session language as needed.
        """

```

!!! note "The default session merges field by field; a named session does not"
    The inbound fold onto the `"default"` session, `SessionManager.fold_inbound`, is a
    field-by-field merge. A field that the message carries replaces the stored value. A field
    that it omits keeps the stored value. `intent_context` merges entry by entry: a carried
    entry replaces that key, a `null` entry removes it, and the other keys stay. This is why a device that only declares
    `intent_context` on one turn keeps its other fields, such as `blacklisted_skills` and
    presentation preferences, across turns instead of losing them the moment any message
    omits them.

    A named `session_id` gets no such treatment. The orchestrator holds no state for it
    between utterances (OVOS-SESSION-2 §2.2). Its session is built fresh from whatever
    that one message's carrier contains. This is why the warning above
    insists a client replay the **complete** session on every message for a named
    session: there is nothing stored to fill in what it omits.

## Per User Interactions

Let's consider a skill that keeps track of a chat history, how would such a skill keep track of `Sessions`?

```python
from ovos_bus_client.session import SessionManager, Session
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills import OVOSSkill


class UtteranceRepeaterSkill(OVOSSkill):

    def initialize(self):
        self.chat_sessions = {}
        self.add_event('recognizer_loop:utterance', self.on_utterance)

    # keep chat history per session
    def on_utterance(self, message):
        utt = message.data['utterances'][0]
        sess = SessionManager.get(message)
        if sess.session_id not in self.chat_sessions:
            self.chat_sessions[sess.session_id] = {"current_stt": ""}
        self.chat_sessions[sess.session_id]["prev_stt"] = self.chat_sessions[sess.session_id]["current_stt"]
        self.chat_sessions[sess.session_id]["current_stt"] = utt

    # retrieve previous STT per session
    @intent_handler('repeat.stt.intent')
    def handle_repeat_stt(self, message):
        sess = SessionManager.get(message)
        if sess.session_id not in self.chat_sessions:
            utt = self.resources.render_dialog('nothing')
        else:
            utt = self.chat_sessions[sess.session_id]["prev_stt"]
        self.speak_dialog('repeat.stt', {"stt": utt})
            
    # required when the skill defines stop_session() or stop()
    def can_stop(self, message) -> bool:
        return SessionManager.get(message).session_id in self.chat_sessions

    # session specific stop event
    # if this method returns True then self.stop will NOT be called
    def stop_session(self, session: Session):
        if session.session_id in self.chat_sessions:
            self.chat_sessions.pop(session.session_id)
            return True
        return False

```

A skill that defines `stop_session()` or `stop()` must also define `can_stop()`. OVOS calls
`can_stop()` to ask an active skill whether it has something to stop (see
[Stop Pipeline](stop-pipeline.md)).

A full example can be found in the [parrot skill](https://github.com/OpenVoiceOS/ovos-skill-parrot)

---
**Read next:** [Statements](statements.md)
**Related:** [Converse](converse.md) · [Context](context.md) · [Configuration Management](config.md) · [Skill Settings](skill-settings.md)
