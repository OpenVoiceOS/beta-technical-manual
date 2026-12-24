# Watching the Bus: `ovos-busmon`

<!-- agent-hint
covers: ovos-busmon install, configuration, authentication and a bus walkthrough
source: OpenVoiceOS/ovos-busmon:ovos_busmon/service.py, OpenVoiceOS/ovos-busmon:static/index.html, OpenVoiceOS/ovos-busmon:pyproject.toml, OpenVoiceOS/ovos-busmon:docker-compose.yaml, OpenVoiceOS/ovos-busmon:Dockerfile, OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/async_client.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: troubleshooting.md
-->

!!! abstract "In a nutshell"
    `ovos-busmon` is a small web app that streams every message on the OVOS messagebus live to a
    browser tab, so you can watch an utterance move through the pipeline without tailing several
    separate log files. The sections below cover install, config, and a walkthrough. For the
    staged decision tree that this tool supports, see [Troubleshooting &
    Debugging](troubleshooting.md).

All the stages in the troubleshooting guide talk to each other over the
[messagebus](bus-service.md): the listener emits an utterance message, the intent service emits a
match, the skill emits a `speak`, and so on. **[`ovos-busmon`](https://github.com/OpenVoiceOS/ovos-busmon)**
is a small web app that connects to the bus as a client and streams every one of those messages
live to a browser tab, in one filterable, searchable timeline.

!!! note "Bus messages, not logs"
    `ovos-busmon` shows **live bus messages only**. It does **not** parse the log files. It
    complements the log tooling ([`ovos-logs`](cli-tools.md#reading-the-logs-ovos-logs) and the
    per-service `*.log` files), it doesn't replace it. For a terminal client, use
    [`ovos-tui`](https://github.com/andlo/ovos-tui-client). It shows the service logs, the
    conversation and a plain-language feed of the bus, and it takes typed utterances.
    [`ovos-installer`](ovos-installer.md) adds it to virtualenv installs, except the satellite
    profile.

!!! tip "Zero-install demo"
    A hosted static build is available at
    [openvoiceos.github.io/ovos-busmon](https://openvoiceos.github.io/ovos-busmon/). No `pip
    install` needed. Because it's the **static-page** build (not the FastAPI-backed server), the
    browser connects straight to the bus itself. With the default bus address, it only works when
    the **browser runs on the same machine as OVOS**. For remote or multi-device use, run the
    `ovos-busmon` service below.

Internally, it is a FastAPI + Server-Sent Events service that opens an
[`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client) connection to the messagebus
and keeps an in-memory ring buffer of everything it sees. The browser UI lets you:

- filter the live stream by message type (glob patterns, e.g. `ovos.*` or `recognizer_loop:*`)
- full-text search across message type, data, context, and session
- filter by session ID, source, and destination
- hide high-frequency messages by default (`ovos.phal.sensor*`, `ovos.phal.nm.*`, `*.sync`,
  `enclosure.mouth.*`, `enclosure.eyes.*`, `mycroft.mic.*`, `ovos.ipc.*`). Click **Show noise** to
  see them, or filter by their type
- pause and resume the view (capture continues while the view is paused), and sort newest or oldest
  first
- export the captured buffer as JSON/JSONL for later inspection
- inject an arbitrary message onto the bus from the UI (the same trick as `ovos-say-to`, but visual)
- group the live stream into expandable traces (the **Group by session** button). The colour of the
  left border of each row shows the category of the message. A trace is keyed by `context.ident` or
  `context.utterance_id` when a message has one, and by session ID when it does not. On the alpha
  channel, `ovos-core` adds `utterance_id` when it receives the utterance. So the listener's
  `ovos.utterance.handle` message is in the session trace, and the messages that carry the ID are in a
  second trace. On the stable and testing channels, `ovos-core` does not add the ID, and the messages
  stay in the session trace
- type an utterance into the **chat panel** (`POST /api/chat`). It emits a `recognizer_loop:utterance`
  with a stable session ID (so multi-turn/converse works), letting you replay a failing interaction
  deterministically without speaking

There is also a zero-install mode: the UI is a single static page that opens a WebSocket to the
messagebus, by default `ws://localhost:8181/core`. This is useful for a one-off look without
installing anything. Set another target with `?host=<device>&port=8181` or in the connection panel.

The messagebus listens on `127.0.0.1` by default (`websocket.host` in `mycroft.conf`). From another
computer, forward the port first and keep `localhost` as the host:

```bash
ssh -L 8181:localhost:8181 <user>@<device>
```

If your browser blocks the connection from the hosted page, open `static/index.html` from a clone of
the repository in the browser. The chat panel needs the `ovos-busmon` service.

---

## Installing and running it

Install from a clone in editable mode:

```bash
git clone https://github.com/OpenVoiceOS/ovos-busmon
cd ovos-busmon
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
ovos-busmon
```

Do not use `pip install ovos-busmon` or `pip install .`. These commands install a package without
the web UI files, so `/` returns 404 while `/api/status` works
([ovos-busmon#65](https://github.com/OpenVoiceOS/ovos-busmon/issues/65)).

`ovos-busmon` needs `ovos-bus-client` 2.x, which has prereleases only, and `pip` installs one. The
separate virtual environment keeps that prerelease out of your OVOS install.

By default it binds to `http://127.0.0.1:8005` and connects outward to a messagebus at
`localhost:8181`. Both ends are configurable through environment variables. `ovos-busmon` also reads
a `.env` file. It searches from the directory of its own package upwards, not from the directory
where you run it. With the clone install, edit the `.env` file at the root of the clone.

| Variable | Default | Meaning |
|---|---|---|
| `OVOS_BUS_HOST` / `OVOS_BUS_PORT` | `localhost` / `8181` | Where the *target* OVOS messagebus is. |
| `BUSMON_HOST` / `BUSMON_PORT` | `127.0.0.1` / `8005` | Where busmon's own web UI listens. |
| `BUSMON_USERNAME` / `BUSMON_PASSWORD` | *(unset)* | HTTP Basic auth for the web UI. Auth is off unless set. |
| `BUSMON_TOKEN` | *(unset)* | Shared-secret token auth (works with the live SSE UI, unlike HTTP Basic). |
| `BUFFER_SIZE` | `2000` | How many messages the ring buffer keeps. |

The repository also has a `Dockerfile` and a compose file. On Linux, this route does not work with a
default OVOS install. The container cannot reach a messagebus that listens on `127.0.0.1`. The image
also does not serve the web UI (the packaging problem of
[ovos-busmon#65](https://github.com/OpenVoiceOS/ovos-busmon/issues/65)). The compose file sets the
user name and password to `ovos`/`ovos`, so change them if you use it.

!!! warning "Local debugging only: never expose this to the internet"
    `ovos-busmon` mirrors **every** message on the bus, including STT transcripts, intent matches,
    and skill responses. Authentication is off by default; a non-loopback bind refuses to start
    unless `BUSMON_TOKEN` or `BUSMON_USERNAME`/`BUSMON_PASSWORD` is set. Its message-injection
    feature also lets anyone who can reach it emit arbitrary commands onto your assistant's bus.
    Keep it bound to `127.0.0.1` or your local LAN, set a strong token or password before binding
    wider, and never port-forward it to the public internet.

---

## A concrete walkthrough

1. Start the messagebus first, then start `ovos-busmon`. The web page is not available until
   `ovos-busmon` connects to the bus. It retries every 5 seconds. If the messagebus restarts, restart
   `ovos-busmon` too. Its asynchronous client does not have the
   [reconnect behavior](bus-reconnect.md) of `MessageBusClient`.
2. Open `http://127.0.0.1:8005` in a browser. Authentication is off by default. If you set
   `BUSMON_TOKEN`, open `http://127.0.0.1:8005/?token=<your-token>` one time. The page stores the
   token.
3. Speak (or trigger) an utterance on the OVOS device.
4. Filter by `*utterance*`. The earliest hit for your utterance is the transcript that leaves the
   listener ([Stage 3](troubleshooting.md#stage-3-did-stt-produce-text) of Troubleshooting). On the
   alpha channel its name is `ovos.utterance.handle`, and the `ovos-busmon` service does not show
   the legacy copy of it. On the stable and testing channels its name is
   `recognizer_loop:utterance`. An utterance from the chat panel or from `ovos-say-to` always shows
   as `recognizer_loop:utterance`. To check the wake word
   ([Stage 2](troubleshooting.md#stage-2-did-the-micwake-word-fire)), filter by
   `recognizer_loop:wakeword`. If you speak and neither message appears, the problem is before the
   bus.
5. Filter by `ovos.intent.matched` and `ovos.utterance.handled`. These tell you which pipeline
   stage claimed the utterance and confirm the lifecycle actually closed (Stage 4/5 of
   [Troubleshooting](troubleshooting.md#stage-4-which-pipeline-stage-matched-or-didnt)).

    !!! warning "Alpha channel only"
        `ovos-core` emits `ovos.intent.matched` on the alpha channel only. On the stable and testing
        channels, use `ovos.utterance.handled` and `skills.log`.

6. Filter by `ovos.utterance.speak` on the alpha channel, or by `speak` on the stable and testing
   channels. Its absence, with everything else present, points at a silent skill handler. Its
   presence with no audio points at the TTS/playback stage (Stage 6).

Each stage of [Troubleshooting & Debugging](troubleshooting.md) cites the exact message type to
filter on, so this same walkthrough can be repeated stage-by-stage instead of glancing at the
whole stream at once.

---
**Read next:** [Troubleshooting & Debugging](troubleshooting.md)
**Related:** [Command-line Tools](cli-tools.md) · [Bus Service](bus-service.md) · [Debugging Intent Matching](debugging-intent-matching.md) · [Bus Events](bus-events.md) · [Bus Namespace Migration](bus-namespace-migration.md)
