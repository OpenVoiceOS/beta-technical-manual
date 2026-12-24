# Remote Agents with HiveMind
<!-- agent-hint
covers: how HiveMind exposes an OVOS install or a persona, the server quickstart, client identity, agent choice, permissions, and the solver and pipeline forms
source: JarbasHiveMind/HiveMind-core:hivemind_core/config.py, JarbasHiveMind/HiveMind-core:hivemind_core/protocol.py, JarbasHiveMind/HiveMind-core:hivemind_core/scripts.py, JarbasHiveMind/hivemind-websocket-client:hivemind_bus_client/identity.py, JarbasHiveMind/hivemind-websocket-client:hivemind_bus_client/scripts.py, JarbasHiveMind/hivemind-plugin-manager:hivemind_plugin_manager/__init__.py, JarbasHiveMind/hivemind-ovos-agent-plugin:hivemind_ovos_agent_plugin/__init__.py, JarbasHiveMind/ovos-solver-hivemind-plugin:ovos_hivemind_solver/__init__.py, JarbasHiveMind/ovos-hivemind-pipeline-plugin:ovos_hivemind_pipeline/__init__.py, JarbasHiveMind/hivemind-audio-binary-protocol:hivemind_audio_binary_protocol/protocol.py, JarbasHiveMind/architecture:hivemind-bridge-1.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: satellites.md
-->

!!! abstract "In a nutshell"
    OpenVoiceOS runs **local-first**. Sometimes you want one capable machine to do the
    thinking while several small devices ("[satellites](https://jarbashivemind.github.io/HiveMind-community-docs/satellites/)")
    listen and speak. Or you want to reach your assistant securely from off-device.
    **HiveMind** is the companion project that makes this possible. It exposes an OVOS
    install, or a single persona, over an authenticated, encrypted protocol that satellites
    and clients connect to.

!!! info "A separate project, under its own org"
    HiveMind is maintained in the **[JarbasHiveMind](https://github.com/JarbasHiveMind)**
    GitHub organization (not `OpenVoiceOS`), with its own
    [community docs](https://jarbashivemind.github.io/HiveMind-community-docs/). The OVOS
    [Maturity Scale](maturity.md), which rates OVOS-org repository health, does not apply to
    it. This manual covers only how HiveMind relates to OVOS.

    HiveMind has its own documentation site. This manual covers only the OVOS-side
    integration. See the [community docs](https://jarbashivemind.github.io/HiveMind-community-docs/)
    for HiveMind itself.

    HiveMind is the **voice-satellite transport**: how a mic/speaker device or remote client
    reaches an OVOS brain. MCP and A2A (see [AI Agents](ai-agents.md)) are different:
    LLM/agent tool protocols that let AI systems call each other's tools. The two meet in one
    place: `hivemind-a2a-agent-plugin` lets a HiveMind master send satellite queries to an
    A2A agent. See [Connect a HiveMind satellite to an A2A agent](ai-agent-hivemind-a2a.md).

    If you are writing a remote or native (non-Python) client that connects over HiveMind,
    this manual is **not** the place to look for the wire details. HiveMind defines its own
    protocol: the connect URL, the access-key auth handshake, the message envelope, and the
    reconnect/backoff behavior a client must implement. That protocol is documented in the
    [HiveMind community docs](https://jarbashivemind.github.io/HiveMind-community-docs/).

---

## The pieces

| Piece | Role |
|---|---|
| [**`hivemind-core`**](https://github.com/JarbasHiveMind/HiveMind-core) | The server. Listens for connections, authenticates clients, enforces permissions, and routes messages to an **agent**. |
| **Agent** | What actually answers: a full [ovos-core](core.md) install ([`hivemind-ovos-agent-plugin`](https://github.com/JarbasHiveMind/hivemind-ovos-agent-plugin)), a single [persona](personas.md) ([`hivemind-persona-agent-plugin`](https://github.com/JarbasHiveMind/hivemind-persona-agent-plugin)), or a remote media renderer (`hivemind-player-agent-plugin`, which installs as `hivemind-player-protocol`). |
| **Satellites / clients** | The devices and apps that connect to `hivemind-core` (mic satellites, CLI clients, your own code). |

`hivemind-core` is **pluggable** through the [**HiveMind Plugin Manager (HPM)**](https://github.com/JarbasHiveMind/hivemind-plugin-manager), with five plugin types.
You can swap implementations without touching the rest:

- **Agent protocol**: what brain answers (OVOS / persona / others).
- **Network protocol**: how clients connect (WebSocket is the reference implementation).
- **Database**: where client credentials live (JSON / SQLite / Redis).
- **Binary data handler**: how binary payloads (e.g. audio) move over the mesh.
- **Policy**: which messages from a client the server admits, and what it adds to them.

```mermaid
flowchart TD
    Kitchen["Kitchen<br/>satellite"] -- HiveMind protocol --> Listener["hivemind_listener<br/>:5678"]
    Bedroom["Bedroom<br/>satellite"] -- HiveMind protocol --> Listener
    Restroom["Restroom<br/>satellite"] -- HiveMind protocol --> Listener
    Listener --> Core["hivemind-core<br/>(auth + permissions)"]
    Core --> Agent["ovos-core<br/>(hivemind-ovos-<br/>agent-plugin)"]
```

*Diagram:* The flow starts at the kitchen, bedroom, and restroom satellites and ends at ovos-core, and all three satellites branch into the shared hivemind_listener before converging through hivemind-core.

![Diagram of a server running ovos-core and hivemind-core, exposing a hivemind_listener on port 5678 that three satellite clients (Kitchen, Bedroom, Restroom) connect to, each relaying its own spoken request back to the server](img/satellites.png)

---

## Quickstart: expose an OVOS install

The server needs Python 3.11 or later.

```bash
pip install -U --pre hivemind-core
```

!!! warning "Alpha channel only"

    Install with `--pre`. The stable `hivemind-plugin-manager` release reads plugins
    through `pkg_resources`, which current setuptools does not ship, so an install that
    resolves it cannot load plugins.

    The satellite is installed with `--pre` as well, further down. Use the same
    form on both: the server and the satellite negotiate a protocol, and
    installing one from prereleases and the other without them can pair two
    generations that do not speak to each other.

**1. Provision a client.** Every satellite or client needs an access key issued by the server:

```bash
hivemind-core add-client       # prints an access key + password for one client
```

This writes the client to the server's credentials database (under
`xdg_data_home()/hivemind-core`), separate from the server config at
`~/.config/hivemind-core/server.json`. The
[community docs](https://jarbashivemind.github.io/HiveMind-community-docs/) cover the rest
of the admin CLI.

??? question "That command ended in a `KeyError` naming a database plugin"

    The server chooses its database backend from configuration, so this message
    means the machine's configuration selects a backend that is not installed.
    Install that backend, or set the configured one back to the SQLite backend
    that ships with the server. A fresh install selects the SQLite backend and
    does not raise this.

!!! warning "A new client can inject no message until you say otherwise"

    `add-client` leaves the client's message-type whitelist empty, and an empty
    whitelist denies every message type. Administrator status does not exempt a client
    from it. The command prints a note saying so; the failure it prevents is a
    satellite that authenticates, connects, and is mute.

    Grant the types the client needs. One call takes several types, and the
    last argument is the client id:

    ```bash
    hivemind-core allow-msg recognizer_loop:utterance ovos.utterance.handle <client_id>
    ```

    The server admits a client on the exact topic that it sends. It treats both
    utterance topics as an utterance, and a satellite sends one of them. Grant
    both, so that the server admits an older and a newer satellite.

    A mic satellite requests the speech audio with `speak:synth`. Grant it too:

    ```bash
    hivemind-core allow-msg speak:synth <client_id>
    ```

    The whitelist gates only what a client sends: it lists the message types the
    client may inject onto the agent bus (`MessageTypeACLPolicy`). Replies such as
    `speak` are not filtered; the agent sends each one to the peer that the
    message's `context.destination` names.

**2. Start the server:**

```bash
hivemind-core listen           # start listening for HiveMind connections
```

This listens on `0.0.0.0:5678` (websocket) on all interfaces. On the first run, the server
writes to `server.json` only the network transports that are installed. The HTTP transport
(`hivemind-http-plugin`, port 5679) is in the separate package `hivemind-http-protocol`,
which `hivemind-core` does not depend on. To bind the listeners to one local address, run
`hivemind-core set-bind-host <ip-address>` and restart the server. Firewall the open ports
if the machine faces an untrusted network. Connections still require the per-client access
key and password.

By default it serves the local `ovos-core` via `hivemind-ovos-agent-plugin` (configured under
`agent_protocol` in `server.json`), over the [OVOS messagebus](bus-service.md) on `127.0.0.1:8181`.
Start `ovos-messagebus` and `ovos-core` before this step. Without them the server still
accepts pairings and satellites still connect. If the messagebus is not reachable, the server
logs an error and answers each admitted utterance with `hive.policy.denied`, code
`backend_unavailable`. If the messagebus runs but `ovos-core` does not, nothing answers the
utterance.

**3. Give a client its identity, then connect.** On the *client* device, save the access key
issued in step 1. This step makes everything else work:

```bash
pip install -U --pre hivemind-bus-client   # repo name is hivemind-websocket-client;
# --pre is required: the satellite and the server must speak the same protocol
hivemind-client --shared set-identity --key <access_key> --password <password> --host <hostname-or-ip> --port 5678
```

`--shared` writes `~/.config/hivemind/_identity.json`. A HiveMind application of this user
reads this file when it has no identity of its own. Give `--shared` before `set-identity`.
To give one application its own identity, use `--app <name>` in its place, also with
`test-identity`. Without `--shared` or `--app`, the command on a new device stops with an
error and saves nothing.

Use the access key and password printed by `add-client` in step 1. `set-identity` needs at
least one of `--key`, `--password`, `--siteid`, `--host` or `--port`. Give `--host` a bare hostname or IP address, not a URL. The port is stored separately, so a `ws://host:port` value is accepted without complaint and then builds a malformed address at connect time.

After `set-identity`, clients (and the [solver](#using-hivemind-as-a-solver) below) can connect
without being handed connection details each time.

**4. Verify the satellite actually connected.** Run this on the client after `set-identity`:

```bash
hivemind-client test-identity
```

On success it prints:

```text
== Identity successfully connected to HiveMind!
```

If it hangs or errors, check that the server is running (`hivemind-core listen`) and reachable
on the configured host and port. Also check that the access key matches one printed by
`hivemind-core add-client`.

---

## Choosing the agent: full OVOS, a single persona, or a media renderer

The agent is selected by the `agent_protocol.module` key in `~/.config/hivemind-core/server.json`.

### Full OVOS: `hivemind-ovos-agent-plugin`

The default. Bridges HiveMind to a running [ovos-core](core.md) over its messagebus. Remote
clients get the whole assistant: skills, pipelines, OCP, and more.

### A single persona: `hivemind-persona-agent-plugin`

Exposes just one [persona](personas.md), with no `ovos-core` and no messagebus, so the attack
surface stays minimal. It answers straight from the configured persona.

Pointing the persona at an OpenAI-compatible endpoint, as in the example below, is a working
LLM-fallback deployment: the remote node just forwards chat to that endpoint.

!!! warning "Alpha channel only"
    The `ovos-chat-openai-plugin` engine in this example is in the prerelease of
    `ovos-openai-plugin`. Install it and the persona agent on the server:

    ```bash
    pip install -U --pre hivemind-persona-agent-plugin ovos-openai-plugin
    ```

```json
{
  "agent_protocol": {
    "module": "hivemind-persona-agent-plugin",
    "hivemind-persona-agent-plugin": {
      "persona": {
        "name": "Llama",
        "solvers": ["ovos-chat-openai-plugin"],
        "ovos-chat-openai-plugin": {
          "api_url": "https://llama.smartgic.io/v1",
          "key": "sk-xxxx",
          "system_prompt": "You are helpful, creative, clever, and very friendly."
        }
      }
    }
  }
}
```

The `persona` value may be an inline config dict, as above, or a path to an
[ovos-persona](https://github.com/OpenVoiceOS/ovos-persona) JSON file (`~` is expanded). The
`"module"` value must equal the plugin's entry-point name. That same string is reused as the
key holding its config.

### A remote media renderer: `hivemind-player-agent-plugin`

Installs as `hivemind-player-protocol` from the
[`hivemind-media-player`](https://github.com/JarbasHiveMind/hivemind-media-player) repo, and
registers the `hivemind-player-agent-plugin` entry point under the `hivemind.agent.protocol`
group. The package name, the repo name and the plugin id all differ, so
`pip install hivemind-player-agent-plugin` finds nothing. Set `agent_protocol.module` to it and the node runs [`ovos-media`](ovos-media.md) for playback (and [`ovos-audio`](audio-service.md) for TTS only) as a remote
media renderer. Any OCP-speaking client can send it play/pause/seek commands over HiveMind. It
answers no natural-language queries; a `natural_language_query` yields only the end-of-query
sentinel.

!!! warning "Alpha channel only"
    `hivemind-player-protocol` has prereleases only. Install it on the node with `--pre`:

    ```bash
    pip install -U --pre hivemind-player-protocol
    ```

---

## Satellites & clients

For a step-by-step build of a server-plus-satellites deployment, see [Satellites](satellites.md).

A server is only useful once something connects to it. On the client side:

- **[`hivemind-websocket-client`](https://github.com/JarbasHiveMind/hivemind-websocket-client)**: the client library and the `hivemind-client` CLI (`set-identity`, send utterances, and more). It installs as `hivemind-bus-client`. The repository and the distribution have different names.
- **[`hivemind-mic-satellite`](https://github.com/JarbasHiveMind/hivemind-mic-satellite)**: the thinnest device. Only microphone and VAD run locally. Wake word, STT and TTS all run server-side. Run it with the `hivemind-mic-sat` command, and note the server must have `hivemind-audio-binary-protocol` installed (see below).
- **[`hivemind-audio-binary-protocol`](https://github.com/JarbasHiveMind/hivemind-audio-binary-protocol)**: the server-side audio entry point that performs wake word/STT/TTS for audio satellites, with binary audio moving over the mesh. Plain `hivemind-core` does no audio processing without it.

Install the audio protocol on the server and select it.

!!! warning "Alpha channel only"
    Install with `--pre`. The stable `hivemind-audio-binary-protocol` release requires a
    `hivemind-core` version below 5.

    ```bash
    pip install -U --pre hivemind-audio-binary-protocol
    ```

Set this key in `~/.config/hivemind-core/server.json`, then restart `hivemind-core`. The
first run of the server writes the key with the module `null`, so change the existing key and
do not add a second one:

```json
{
  "binary_protocol": {"module": "hivemind-audio-binary-protocol-plugin"}
}
```

Without this key the server loads no binary protocol and does no audio processing. The
package installs no speech engines, so install the STT, TTS, VAD and wake word plugins on
the server. With only the `module` key, the audio protocol reads the plugin selection from
`mycroft.conf`.

This split is how a voice satellite deployment works: cheap devices listen and speak, and the server thinks.

HiveMind also ships bridges into existing chat and telephony surfaces.
Matrix, Mattermost, Telegram, HackChat, and Twitch each have one, and so does VOIP through [HiveMind-baresip-bridge](https://github.com/JarbasHiveMind/HiveMind-baresip-bridge).
Each bridge is a client like any other, addressing a different end-user surface.
The community docs list the [integrations](https://github.com/JarbasHiveMind/HiveMind-community-docs/blob/master/docs/integrations/index.md).

---

## Session isolation between clients

A `session_id` (see [Sessions](session.md)) names an OVOS-side conversation. HiveMind never
routes on it: a client is addressed by its own connection identity, not by its session. Two
clients may declare the same `session_id`. The server translates each connection's declared
`session_id` into its own private identity before the utterance reaches the orchestrator, and
translates it back on the way out. A client sees a stable id, its own name, never another
client's, per
`HIVEMIND-BRIDGE-1 §4`, "Session fidelity".

!!! note "HiveMind and OVOS bridge specifications"
    The session rules of this section are in
    [HIVEMIND-BRIDGE-1](https://github.com/JarbasHiveMind/architecture/blob/dev/hivemind-bridge-1.md),
    [§4 Session fidelity](https://github.com/JarbasHiveMind/architecture/blob/dev/hivemind-bridge-1.md#4-session-fidelity).
    This is a different specification from OVOS-BRIDGE-1, which covers the OVOS-side bus
    bridge; see [Bus Bridges](bus-bridge.md).

A non-admin client may also declare OVOS's reserved device-local `"default"` — it's translated
the same way as any other name, so it stays isolated and never reaches the orchestrator's actual
device-local session. An **admin** connection is the one exception: it's exempt from
translation, so its declared `session_id`, `"default"` included, is stamped onto the OVOS bus
unchanged. Reaching the orchestrator's real sessions by name is what admin standing means here
(`HIVEMIND-BRIDGE-1 §4.1`, "The reserved default session and the translation exemption").

A client multiplexes several conversations over one connection by declaring a distinct
`session_id` per message. A chat-room or telephony bridge does this per end-user
conversation. Each declared name maps to its own isolated session.

The server puts the session fields of each message over the baseline that the connection set
in its `HELLO`. A field that a message omits takes the baseline value. The `pipeline` field is
the exception: the server never takes it from the baseline. The server does not keep a value
from an earlier message. A bridge must therefore send, in each message, every field that
differs from the baseline.

---

## Permissions & access control

The message type whitelist is **deny-by-default**: a client can inject only the message types
that you grant. The mesh routing types are different. A new client can send `ESCALATE` and
`PROPAGATE`. Remove these with `hivemind-core blacklist-escalate` and
`hivemind-core blacklist-propagate`. `BROADCAST` needs an administrator client. The
[Security & Permissions community docs](https://github.com/JarbasHiveMind/HiveMind-community-docs/blob/master/docs/concepts/security.md)
cover the model and the admin CLI. One OVOS-side caveat: the skill/intent blacklist verbs
(`blacklist-skill`, `blacklist-intent`, and their allow counterparts) only write client
metadata. The `OVOSAgentPolicy` plugin (from `hivemind-ovos-agent-plugin`) enforces them.
The default `policy.chain` in `server.json` contains it. A `chain` that you set yourself
must keep the `hivemind-ovos-agent-policy` entry, or the verbs block nothing.

This is what makes HiveMind safe to expose to satellites or other users, unlike the plain
[persona-server](persona-server.md), which is HTTP with no auth.

!!! tip "Web admin UI"
    [`hivemind-admin-panel`](https://github.com/JarbasHiveMind/hivemind-admin-panel) is a web UI
    for managing clients, permissions, plugins and personas instead of the CLI.

---

## Using HiveMind as a solver

Your local assistant can ask a remote HiveMind agent when it's stuck. Install the
**[`ovos-solver-hivemind-plugin`](https://github.com/JarbasHiveMind/ovos-solver-hivemind-plugin)**
(class `HiveMindSolver`, import `ovos_hivemind_solver`) and add it to a persona. It is a normal
[solver](agent-plugins.md), so it slots into a mixture-of-solvers chain. This helps when
delegating hard questions or surviving local outages.

!!! warning "Alpha channel only"
    Install the solver with `--pre`. The stable release does not read the identity of the
    app `ovos-solver-hivemind-plugin`.

    ```bash
    pip install -U --pre ovos-solver-hivemind-plugin
    ```

The solver reads the identity of the app `ovos-solver-hivemind-plugin`. It reads the shared
identity only when that app has none. Give the solver its identity on the device that runs it:

```bash
hivemind-client --app ovos-solver-hivemind-plugin set-identity --key <access_key> --password <password> --host <hostname-or-ip> --port 5678
```

On the server, grant this client `recognizer_loop:utterance` with `hivemind-core allow-msg`,
as in the [Quickstart](#quickstart-expose-an-ovos-install). Then add the solver to the persona:

```json
{
  "name": "HiveMind Agent",
  "solvers": ["ovos-solver-hivemind-plugin"],
  "ovos-solver-hivemind-plugin": {"autoconnect": true}
}
```

Or from your own code, with the same identity:

```python
from ovos_hivemind_solver import HiveMindSolver

bot = HiveMindSolver()          # reads the identity of the app ovos-solver-hivemind-plugin
bot.connect()
print(bot.spoken_answer("what is the speed of light?"))
```

!!! warning "`connect()` retries forever if the server is unreachable"
    If the server is unreachable, `connect()` blocks: the underlying client reconnects with no
    default limit on the number of attempts. The delay between attempts starts at 5 seconds and
    doubles up to 60 seconds, and each delay varies at random by up to half. Wrap the call in
    your own timeout/watchdog if that matters. A **refused access key** is a different failure:
    the client detects the server's auth-rejection close frame and raises
    `ConnectionRefusedError` instead of retrying. A **wrong password** does not raise at once:
    the client closes the connection and tries again. By default, the server refuses an access
    key after 5 failed handshakes in 60 seconds, and then `connect()` raises
    `ConnectionRefusedError`. A server can turn this limit off, so keep the timeout for this
    case too. `hivemind-client --app ovos-solver-hivemind-plugin test-identity` checks the
    identity ahead of time.

### As an intent-pipeline stage

There is also a pipeline-plugin form,
**[`ovos-hivemind-pipeline-plugin`](https://github.com/JarbasHiveMind/ovos-hivemind-pipeline-plugin)**
(entry point `opm.pipeline`, class `HiveMindPipeline`). Instead of living inside a persona, it
slots directly into the [intent pipeline](pipelines-overview.md). The idea: when in doubt, ask
a smarter OVOS install.

On the OpenVoiceOS device, install the plugin in the environment of `ovos-core`.

!!! warning "Alpha channel only"
    Install with `--pre`. The stable release does not read the identity of the app
    `ovos-hivemind-pipeline-plugin`.

    ```bash
    pip install -U --pre ovos-hivemind-pipeline-plugin
    ```

The plugin reads the identity of the app `ovos-hivemind-pipeline-plugin`. It reads the shared
identity only when that app has none. Give the plugin its identity:

```bash
hivemind-client --app ovos-hivemind-pipeline-plugin set-identity --key <access_key> --password <password> --host <hostname-or-ip> --port 5678
```

On the server, grant this client `recognizer_loop:utterance` with `hivemind-core allow-msg`.

The plugin matches every utterance, so a stage that you list after it never runs. Put it
after all the stages that must answer on the device. Add it to `intents.pipeline` and
configure it in `mycroft.conf`:

```json
{
  "intents": {
    "pipeline": ["...", "ovos-hivemind-pipeline-plugin"],
    "ovos-hivemind-pipeline-plugin": {
      "name": "Hive Mind",
      "confirmation": true,
      "slave_mode": false
    }
  }
}
```

Use the **solver** form to delegate inside a persona's reasoning. Use the **pipeline** form to
delegate at the intent-matching stage, for example as a late, catch-all matcher.

---

## Deployment patterns

HiveMind and the [persona-server](persona-server.md) cover different trust boundaries:

| Deployment | Tools | Secure? | Notes |
|---|---|---|---|
| Local interface + persona | `ovos-persona-server` + `persona.json` | ❌ | OpenAI-compatible HTTP, no auth, quick setups only |
| Local interface + OpenVoiceOS | `ovos-persona-server` + the `ovos-messagebus` handler | ❌ | Exposes the OVOS bus to the persona server; HTTP, no auth |
| Local interface + remote HiveMind agent | `ovos-persona-server` + `ovos-solver-hivemind-plugin` | ❌ | HTTP front, but the agent itself is remote |
| Secure remote OpenVoiceOS agent | `hivemind-core` + `hivemind-ovos-agent-plugin` + `ovos-core` | ✅ | Auth, encryption, granular permissions |
| Secure remote persona agent | `hivemind-core` + `hivemind-persona-agent-plugin` + `persona.json` | ✅ | Same, persona-only (minimal surface) |

The HTTP rows are useful for wiring a persona into local tools, such as Home Assistant's Ollama
integration or OpenWebUI, on a trusted network. The HiveMind rows are what you expose to
satellites or untrusted networks.

> ⚠️ The plain [`persona-server`](persona-server.md) is **HTTP only, not encrypted or
> authenticated**. Keep it on a trusted local network. Use HiveMind for anything remote.

---

## Further reading

- [HiveMind community docs](https://jarbashivemind.github.io/HiveMind-community-docs/)
- [A real use case with OVOS and Hivemind](https://blog.openvoiceos.org/posts/2025-07-25-A-real-use-case-with-OVOS-and-Hivemind) (OVOS blog)
- [OVOS & HiveMind in the Manufacturing Industry](https://blog.openvoiceos.org/posts/2026-01-14-OVOS-hivemind-industry) (OVOS blog)

---
**Read next:** [Home Assistant](home-assistant.md)
**Related:** [Privacy & Security](privacy-security.md) · [Persona Server](persona-server.md) · [AI Agents](ai-agents.md) · [Production Operations](production-operations.md)
