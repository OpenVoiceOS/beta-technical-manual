# Satellites: One Brain, Many Speakers
<!-- agent-hint
covers: satellite topologies (raw shared bus, HiveMind satellites), per-satellite language, and thin clients with a shared speech backend.
source: OpenVoiceOS/ovos-messagebus:ovos_messagebus/event_handler.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, JarbasHiveMind/HiveMind-core:hivemind_core/scripts.py, JarbasHiveMind/HiveMind-core:hivemind_core/config.py, JarbasHiveMind/hivemind-websocket-client:hivemind_bus_client/scripts.py, JarbasHiveMind/hivemind-mic-satellite:hivemind_mic_sat/__init__.py, JarbasHiveMind/hivemind-audio-binary-protocol:hivemind_audio_binary_protocol/protocol.py, OpenVoiceOS/ovos-docker:compose/docker-compose.yml, OpenVoiceOS/ovos-docker:messagebus/Dockerfile
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: hivemind-agents.md
-->

!!! abstract "In a nutshell"
    A satellite deployment puts one capable server in the middle and several small
    devices around the house. The server runs the messagebus, `ovos-core`, and skills.
    Each satellite only listens and speaks. The build guide has two paths: a raw shared
    bus for a trusted LAN, and HiveMind for anything that needs auth or crosses an
    untrusted network. Terminology: this guide says *satellite*.
    HiveMind pages say *client* or *node* for the same thing: the device that
    connects to the central server.

```mermaid
flowchart TD
    subgraph Server
        BUS[messagebus]
        CORE[ovos-core<br/>+ skills]
    end
    subgraph Satellite
        LIS[listener<br/>STT client]
        AUD[audio<br/>TTS client]
    end
    LIS --> BUS
    AUD --> BUS
    CORE --> BUS
```

*Diagram: the server runs the messagebus and ovos-core with skills. Each satellite runs a
listener and an audio service, and both connect back to the server's messagebus.*

---

## Raw shared bus or HiveMind: pick one

| | Raw shared bus | HiveMind |
|---|---|---|
| Security | None. No login, no encryption. Anyone who reaches the port controls the assistant. | Access-key auth plus an encrypted protocol. |
| Isolation between clients | None. Every satellite sees every message on the bus. | Per-client credentials and a `PolicyChain` that can allow or block message types per client. |
| Session handling | One shared `ovos-core`. All satellites use the same session and conversation state. | One shared agent. Each client that is not an admin has its own session ID, so its conversation state stays separate. |
| Effort to set up | Low. Edit `websocket.host` in each service's config and start the services. | Higher. Provision a client, run [`hivemind-core`](https://github.com/JarbasHiveMind/HiveMind-core), set up identity on each satellite. |

Keep the raw shared bus on a trusted LAN only. Never forward its port to the internet.
Use HiveMind for anything off your own network, or when you need to tell satellites apart.

Both paths share one `ovos-core` brain across every satellite. If you instead
want each device to run its own independent `ovos-core` and only share the heavy STT/TTS
inference, see [Thin clients + a shared speech backend](#thin-clients-a-shared-speech-backend)
below.

---

## Build walkthrough A: raw shared bus

Run this only on a network you fully trust. Every service that joins this bus gets full
control of the assistant, with no login check.

### Services and placement

| Host | Services |
|---|---|
| Server | `ovos-messagebus`, `ovos-core` |
| Each satellite | [`ovos-dinkum-listener`](speech-service.md), [`ovos-audio`](audio-service.md), [`ovos-PHAL`](phal.md) |

### Server config

On the server, bind the bus to all interfaces so satellites can reach it:

```jsonc
{
  "websocket": {
    "host": "0.0.0.0",
    "port": 8181,
    "route": "/core"
  }
}
```

### Satellite config

On each satellite, point `websocket.host` at the server's LAN address:

```jsonc
{
  "websocket": {
    "host": "192.168.1.10",
    "port": 8181,
    "route": "/core"
  }
}
```

Replace `192.168.1.10` with the server's real address. Set this in every satellite's
`mycroft.conf`, and in the server's own file if any service other than the bus itself
also needs to find it.

Running this over containers instead of bare metal? See
[Running OVOS in Containers: Server/satellite split](docker-deployment.md#serversatellite-split)
for matching server and satellite `docker-compose.yml` files.

!!! warning "One shared session, not one per satellite"
    `ovos-core`, `ovos-audio`, and `ovos-dinkum-listener` each assume they are the only
    instance of that service on the bus. Two listeners on two satellites share the same
    `ovos-core` and the same converse/session state. A conversation started in the kitchen
    can carry into the bedroom's next utterance. Each reply plays on all satellites at the
    same time. This is not a bug to patch around with
    `session_id` filtering in a skill. It is a property of the shared bus. See
    [Composable Deployments: services are implicit singletons per bus](composable-deployments.md#services-are-implicit-singletons-per-bus).

    Language is the exception: it is **not** part of the shared state. The listener of each
    satellite sends the `lang` of its own `mycroft.conf` with each utterance (see
    [Per-satellite language](#per-satellite-language) below), so two rooms can listen in two
    languages while still sharing one `ovos-core`.

### Per-satellite language

To make one satellite use a different language, set `lang` in **that satellite's** own
`mycroft.conf` (its listener and STT plugin follow it). Also add the language to
`secondary_langs` in the server's `mycroft.conf`, and restart `ovos-core`. The server loads
skills and intents only for `lang` and `secondary_langs`.

A wake word with its own `stt_lang` does not select the language of the command, because the key
[does not reach the STT plugin](https://github.com/OpenVoiceOS/ovos-dinkum-listener/issues/292).
The listener sends the language with each utterance (see
[Language Selection](lang-selection.md)). So the server answers in
the language the satellite heard. If a satellite gets answers in the wrong language, check
`lang` in its own `mycroft.conf`, then `secondary_langs` on the server.

A HiveMind mic satellite (`hivemind-mic-satellite`) sends no language with the microphone
audio. The server transcribes all mic satellites in the language of its own STT plugin, so set
the STT language on the server.

!!! warning "Defaults assume localhost"
    `websocket.host` defaults to `127.0.0.1` everywhere. On a satellite left on the default,
    each service starts and logs `Connection Refused. Is Messagebus Service running?`.
    The listener waits for the bus and never becomes ready. `ovos-audio` and `ovos-PHAL`
    do not wait for the bus: they can report ready, but they receive no messages.
    Set the host explicitly on every satellite and check it after any config reset. See
    [Composable Deployments: defaults assume localhost](composable-deployments.md#defaults-assume-localhost).

---

## Build walkthrough B: HiveMind

Use HiveMind when satellites need auth, need to cross an untrusted network, or need to
be told apart from one another. This manual covers only the OVOS side. HiveMind is a
separate project with its own protocol and docs.

1. Install and run the server: `pip install -U --pre hivemind-core`, then `hivemind-core listen`.
    By default it bridges to a local `ovos-core` through `hivemind-ovos-agent-plugin`.

    !!! warning "Alpha channel only"
        Install both sides from the prerelease channel. The two sides negotiate a protocol
        version, and this page describes the prerelease line of both.
        [HiveMind agents](hivemind-agents.md) explains why.

2. Provision each satellite with its own access key: `hivemind-core add-client`. A new client's message-type whitelist is empty and denies every message type that the client injects, so grant the message types the satellite sends with `hivemind-core allow-msg`, or it will connect and stay mute. See [HiveMind agents](hivemind-agents.md) for the list.

    A mic satellite (step 5) needs two types. The server puts the transcript on the bus in the
    name of the satellite, and the satellite asks for the speech audio:

    ```bash
    hivemind-core allow-msg recognizer_loop:utterance speak:synth <client_id>
    ```

3. On each satellite, install the client and store the key. The distribution is
    `hivemind-bus-client`. The repository is
    [`hivemind-websocket-client`](https://github.com/JarbasHiveMind/hivemind-websocket-client).
    Each application has its own identity, which you select with `--app`. `hivemind-mic-sat`
    reads the identity `mic-satellite`, and HiveMind-voice-relay reads `voice-relay`.

    ```bash
    pip install -U --pre hivemind-bus-client
    hivemind-client --app mic-satellite set-identity --key <access_key> --password <password> --host <hostname-or-ip> --port 5678
    ```

    Without `--app` or `--shared`, `set-identity` does not create an identity. On a device with
    no shared identity file, it stops with an error. `set-identity` also stops with an error if you
    give it none of `--key`, `--password`, `--siteid`, `--host` or `--port`.

4. Verify with `hivemind-client --app mic-satellite test-identity` before you trust the link.
5. For a mic-only satellite that leaves STT/TTS to the server, use
    [`hivemind-mic-satellite`](https://github.com/JarbasHiveMind/hivemind-mic-satellite)
    ([docs](https://jarbashivemind.github.io/HiveMind-community-docs/satellites/mic-satellite/))
    instead of running a full listener/audio pair locally. What the package name does not
    tell you:

    - The package pulls in **no microphone or VAD plugin**. Install it on the satellite with
      both. The ALSA plugin needs a package that `pip` builds from source. On Debian and Ubuntu,
      first install the build tools and the ALSA headers:
      `sudo apt install build-essential python3-dev libasound2-dev`.

        ```bash
        pip install -U --pre hivemind-mic-satellite ovos-microphone-plugin-alsa ovos-vad-plugin-silero
        ```

        Silero runs on onnxruntime and needs no torch. PyPI has onnxruntime wheels for 64-bit ARM
        but not for 32-bit ARM. Thus this pair needs a 64-bit OS, for example on a Pi Zero 2 W. On a
        32-bit Pi Zero, replace `ovos-vad-plugin-silero` with `ovos-vad-plugin-webrtcvad` in that
        command, and set `listener.VAD.module` to `ovos-vad-plugin-webrtcvad` in the satellite's
        `mycroft.conf`.

    - The **server** needs
      [`hivemind-audio-binary-protocol`](https://github.com/JarbasHiveMind/hivemind-audio-binary-protocol)
      ([docs](https://jarbashivemind.github.io/HiveMind-community-docs/server/audio-binary-protocol/)).
      Run `pip install -U --pre hivemind-audio-binary-protocol`. The stable release of that
      package replaces a prerelease `hivemind-core` with 4.0.0. Then set
      `"binary_protocol": {"module": "hivemind-audio-binary-protocol-plugin"}` in
      `~/.config/hivemind-core/server.json`. The default is no binary protocol, so
      without both the server ignores the satellite's audio.
    - The server plugin does not install the speech engines. With the block above, it takes the
      STT, TTS, VAD and wake word plugins from the server's `mycroft.conf`. For the default
      configuration, install these on the server:

        ```bash
        pip install -U --pre ovos-stt-plugin-server ovos-tts-plugin-server ovos-vad-plugin-silero ovos-ww-plugin-precise-onnx
        ```

    - The satellite's run command is **`hivemind-mic-sat`** (after the same
      `set-identity` step as above, or pass `--key/--password/--host` directly).

    The device runs only a microphone and VAD plugin. Cheap hardware like a Pi Zero
    works for this shape, while wake word, STT and TTS all happen server-side. That is
    a satellite, not a full install: a Pi Zero cannot run the whole local stack, which
    [Installing raspOVOS](install-raspovos.md) covers. The trade-off: with no
    local wake word, every voice segment that the VAD detects streams to the server. This
    uses bandwidth, and the server runs wake word detection for each satellite. STT runs
    only after the server detects the wake word. This is fine for a homelab
    with a handful of devices. For a local wake word on slightly stronger hardware, use
    [HiveMind-voice-relay](https://github.com/JarbasHiveMind/HiveMind-voice-relay)
    ([docs](https://jarbashivemind.github.io/HiveMind-community-docs/satellites/voice-relay/))
    instead.

One firewall note for the OVOS host: `hivemind-core listen` binds websocket `5678` on
`0.0.0.0`. If `hivemind-http-protocol` is installed at the first run, `server.json` also gets
an HTTP listener on `0.0.0.0:5679`. Where that listener runs, a firewall rule that covers
only 5678 leaves the second port open.

The mDNS/UPnP presence announcements need the optional `presence` extra, which the prerelease
channel carries. mDNS also needs the `zeroconf` package:

```bash
pip install -U --pre "hivemind-core[presence]" zeroconf
```

UPnP is off until you set `presence.upnp` to `true` in `server.json`. Without these packages,
the server makes no announcement and logs no error. Changing hosts, ports, or those presence
announcements is HiveMind server configuration, covered by the upstream
[HiveMind community docs](https://jarbashivemind.github.io/HiveMind-community-docs/), along
with the identity/credential setup on the satellite side.

Full steps, permission model, and satellite/client packages: see
[Remote Agents with HiveMind](hivemind-agents.md).

---

## Thin clients + a shared speech backend

A common fleet topology is several low-power "thin" devices that each run a full
`ovos-core` (with the bus, listener and audio services), all pointed at one shared, more
capable machine that does the actual speech-to-text and text-to-speech work over HTTP (see
[STT server](stt-server.md) and [TTS server](tts-server.md)). Only the heavy STT/TTS
inference is centralized. Each device keeps its own core, its own session, and its own skills.
This is a sketch, based on the container images of
[`ovos-docker`](https://github.com/OpenVoiceOS/ovos-docker) for the thin client, and of
[`ovos-docker-stt`](https://github.com/OpenVoiceOS/ovos-docker-stt) and
[`ovos-docker-tts`](https://github.com/OpenVoiceOS/ovos-docker-tts) for the speech servers.
For the client-side config keys and a worked example on a single LAN IP, see
[privacy-security: point a device at your own LAN servers](privacy-security.md#point-a-device-at-your-own-lan-servers).

!!! note "Not the shared-brain pattern"
    This is not the shared-brain pattern described above. Every device here keeps its own
    `ovos-core`, so each room is an independent assistant that shares only speech inference.
    For one shared brain, use the raw shared bus or HiveMind walkthroughs above instead.

!!! danger "These ports are unauthenticated plain HTTP"
    `8080` and `9666` below serve unauthenticated plain HTTP. Never expose them to untrusted
    networks. Neither server checks an API key. Before these ports leave localhost, put a
    reverse proxy with its own authentication in front of them. See
    [stt-server: Tips & Caveats](stt-server.md#tips-caveats) for an NGINX server block.

```yaml title="docker-compose.yml — central speech backend"
services:
  ovos_stt_server:
    image: docker.io/smartgic/ovos-stt-server-onnx-asr:${VERSION}   # or your own build, see stt-server.md
    ports: ["8080:8080"]  # UNAUTHENTICATED — do not expose beyond localhost/VPN

  ovos_tts_server:
    image: docker.io/smartgic/ovos-tts-server-piper:${VERSION}      # or your own build, see tts-server.md
    ports: ["9666:9666"]  # UNAUTHENTICATED — do not expose beyond localhost/VPN
```

The speech-server image name encodes the engine baked into it: `ovos-stt-server-onnx-asr`,
`ovos-stt-server-onnx-asr-cuda`, `ovos-tts-server-piper`, `ovos-tts-server-kokoro`,
`ovos-tts-server-phoonnx` and so on. Pick the variant carrying the plugin you want. There is
no generic image that loads an arbitrary engine at runtime.

```yaml title="docker-compose.yml — thin client (per device)"
services:
  ovos_messagebus:
    image: docker.io/smartgic/ovos-messagebus:${VERSION}
    network_mode: host  # shares host loopback AND LAN interfaces with every container on this host

  ovos_listener:
    image: docker.io/smartgic/ovos-listener:${VERSION}
    network_mode: host
    depends_on: [ovos_messagebus]
    devices: ["/dev/snd"]                      # microphone passthrough
    environment:
      PULSE_SERVER: unix:${XDG_RUNTIME_DIR}/pulse/native
      PULSE_COOKIE: /home/${OVOS_USER}/.config/pulse/cookie
      XDG_RUNTIME_DIR: ${XDG_RUNTIME_DIR}
    volumes:
      - ${XDG_RUNTIME_DIR}/pulse:${XDG_RUNTIME_DIR}/pulse:ro
      - ~/.config/pulse/cookie:/home/${OVOS_USER}/.config/pulse/cookie:ro
      - ~/.config/mycroft:/home/${OVOS_USER}/.config/mycroft
    # set stt.module = ovos-stt-plugin-server and stt.ovos-stt-plugin-server.urls to the
    # central STT server above, in the mounted /home/${OVOS_USER}/.config/mycroft/mycroft.conf

  ovos_audio:
    image: docker.io/smartgic/ovos-audio:${VERSION}
    network_mode: host
    depends_on: [ovos_messagebus]
    devices: ["/dev/snd"]                      # speaker passthrough
    environment:
      PULSE_SERVER: unix:${XDG_RUNTIME_DIR}/pulse/native
      PULSE_COOKIE: /home/${OVOS_USER}/.config/pulse/cookie
      XDG_RUNTIME_DIR: ${XDG_RUNTIME_DIR}
    volumes:
      - ${XDG_RUNTIME_DIR}/pulse:${XDG_RUNTIME_DIR}/pulse:ro
      - ~/.config/pulse/cookie:/home/${OVOS_USER}/.config/pulse/cookie:ro
      - ~/.config/mycroft:/home/${OVOS_USER}/.config/mycroft
      - ovos_tts_cache:/home/${OVOS_USER}/.cache/mycroft
    # set tts.module = ovos-tts-plugin-server and tts.ovos-tts-plugin-server.host to the
    # central TTS server above, in the mounted /home/${OVOS_USER}/.config/mycroft/mycroft.conf

  ovos_core:
    image: docker.io/smartgic/ovos-core:${VERSION}
    network_mode: host
    depends_on: [ovos_messagebus]
    volumes:
      - ~/.config/mycroft:/home/${OVOS_USER}/.config/mycroft

volumes:
  ovos_tts_cache:
```

The core image contains no skills except `ovos-skill-boot-finished`. Add the skill containers
from [`compose/docker-compose.skills.yml`](https://github.com/OpenVoiceOS/ovos-docker/blob/dev/compose/docker-compose.skills.yml),
or list the skill packages in `~/.config/mycroft/skills.list`.

`depends_on` here only orders **container start**. It starts `ovos_messagebus` first, but does
not wait for it to actually accept WebSocket connections before starting the services listed
after it. If a dependent service needs a live bus, use `condition: service_healthy`. The
`ovos-messagebus` image has a healthcheck that sends a request to port `8181`:

```yaml
    depends_on:
      ovos_messagebus:
        condition: service_healthy
```

Use the [readiness probe](production-operations.md#knowing-when-the-assistant-is-actually-ready)
only to check the whole assistant. Do not use it as the healthcheck of the bus. It waits for
`mycroft.ready`, which a skill inside `ovos-core` sends.

Audio devices and sockets have to be handed to the containers that touch them: the listener
needs the microphone, the audio service needs the speaker, and both need the host's PulseAudio
or PipeWire socket. Anything you want to survive a container rebuild (downloaded models, the
TTS cache, listener recordings, local state) belongs in a named volume rather than the
container filesystem. The
[reference compose file](https://github.com/OpenVoiceOS/ovos-docker/blob/dev/compose/docker-compose.yml)
in `ovos-docker` is the fuller version of the sketch above, with every volume, device and
resource limit spelled out.

!!! danger "`network_mode: host` shares the loopback across every container on that host"
    With `network_mode: host`, `127.0.0.1` is the **host's** loopback, not a container-private
    one. Every container and process on that host shares it. A bus bound to `127.0.0.1` is
    reachable by any of them, not just `ovos_messagebus`.

    "Bound to localhost" does not mean "only reachable by this one process" once host
    networking is in play. Treat the whole host as the trust boundary, not the individual
    container.

    Host networking also exposes any service that binds `0.0.0.0` straight onto the LAN, not
    just the host's own loopback. `gui_websocket.host` is `0.0.0.0` (all interfaces) in the
    stable `ovos-config` 2.1.1, and `127.0.0.1` from 2.3.8a2. With the value `0.0.0.0` and
    `network_mode: host`, the GUI WebSocket is on the LAN. Set `127.0.0.1` in your
    configuration unless a remote display client needs LAN access.

Each thin client still runs its own bus, listener, audio and core. Only the heavy STT/TTS
inference is centralized. To share speech engines with Home Assistant and other Wyoming
clients, see [Wyoming bridges](wyoming-bridges.md). See
[Composable Deployments](composable-deployments.md) for the general principle of splitting
OVOS across machines.

---

## Troubleshooting

**Satellite can't connect to the server.**

- Check the server's firewall allows inbound traffic on port `8181` (raw bus) or port
  `5678` (the HiveMind websocket listener), plus `5679` where the HTTP listener is
  running, from the satellite's address.
- Confirm `websocket.host` on the satellite points at the server's real LAN address, not
  `127.0.0.1`.
- For HiveMind, run `hivemind-client --app mic-satellite test-identity` on the satellite.
  It stops by itself. With the default `--timeout` of 30, it can take about one minute when
  the server does not answer. `could not reach HiveMind` means that the server is not running
  or that the host or port is wrong. `HiveMind refused this identity` is followed by the
  reason. For a wrong key or password, check that both match what `hivemind-core add-client`
  printed. The reason can also say that the server key does not match the pinned key. If you
  reinstalled or replaced the server, run the `forget-server` command that the message shows.

**Audio plays on the wrong box.**

- On the raw shared bus, every satellite plays every reply. The bus sends each `speak`
  message to all clients, and all satellites use the `default` session. No `mycroft.conf`
  setting limits a reply to one satellite. To get an answer only on the satellite that
  asked, use [HiveMind](#build-walkthrough-b-hivemind).
- Confirm each satellite's own `websocket.host` points at the intended server, not at
  another satellite left on a stale config.

---
**Read next:** [HiveMind Agents](hivemind-agents.md)
**Related:** [Composable Deployments](composable-deployments.md) · [Production Operations](production-operations.md) · [messagebus Service](bus-service.md) · [Security Model](security-model.md)
