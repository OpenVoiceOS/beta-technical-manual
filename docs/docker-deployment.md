# Running OVOS in Containers

<!-- agent-hint
covers: The ovos-docker images and compose files, sound and network setup, the server and satellite split, speech containers, and HiveMind containers.
source: OpenVoiceOS/ovos-docker:compose/docker-compose.yml, OpenVoiceOS/ovos-docker:docker-bake.hcl, OpenVoiceOS/ovos-docker-stt:docker-compose.cuda.yml, OpenVoiceOS/ovos-docker-tts:docker-compose.cuda.yml, OpenVoiceOS/ovos-installer:ansible/roles/ovos_containers/defaults/main.yml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: composable-deployments.md
-->

!!! abstract "In a nutshell"
    [`ovos-docker`](https://github.com/OpenVoiceOS/ovos-docker) publishes one container image
    per OVOS service, plus reference `docker-compose.yml` files that wire them together. Every
    compose service uses `network_mode: host`, so containers reach each other and the bus over
    the host's own loopback and network interfaces, not a private bridge network. The sections below
    cover the compose layout, audio device passthrough, networking, and the headless-server
    pattern for STT/TTS.

## What ovos-docker ships

`ovos-docker` builds one image per service, published under `docker.io/smartgic`:

- `ovos-messagebus`, `ovos-core`, `ovos-audio`, `ovos-listener`, `ovos-cli`
- `ovos-phal`, `ovos-phal-admin`
- `ovos-gui-websocket`
- `ovos-skill-base` and default skill images, e.g. `ovos-skill-ggwave`

There is no single "OVOS in one container" image. Each image runs one service, built from
one main package plus the plugins that service needs. This mirrors the split described in
[Composable Deployments](composable-deployments.md): scale, restart, or relocate any one
service without touching the rest.

`ovos-docker` builds its images with Docker Buildx Bake for `linux/amd64` and `linux/arm64`
(the hardcoded `platforms` list in `docker-bake.hcl`'s common target), which covers a 64-bit Raspberry Pi OS
install. Check the actual tags on Docker Hub for the image and version you plan to run before
deploying to a Pi: not every image or channel is guaranteed to carry both architectures.

## A working compose file

This is a trimmed version of the reference
[`compose/docker-compose.yml`](https://github.com/OpenVoiceOS/ovos-docker/blob/dev/compose/docker-compose.yml).
It covers the messagebus, core, listener, and audio services, with the config, tmp, and
IPC volume mounts the upstream file uses.

```yaml title="docker-compose.yml"
services:
  ovos_messagebus:
    image: docker.io/smartgic/ovos-messagebus:${VERSION}
    network_mode: host
    volumes:
      - ${OVOS_CONFIG_FOLDER}:/home/${OVOS_USER}/.config/mycroft:ro
      - ovos_local_state:/home/${OVOS_USER}/.local/state/mycroft
      - ${TMP_FOLDER}:/tmp/mycroft

  ovos_listener:
    image: docker.io/smartgic/ovos-listener:${VERSION}
    network_mode: host
    devices:
      - /dev/snd
    environment:
      PULSE_SERVER: unix:${XDG_RUNTIME_DIR}/pulse/native
      PULSE_COOKIE: /home/${OVOS_USER}/.config/pulse/cookie
      XDG_RUNTIME_DIR: ${XDG_RUNTIME_DIR}
    volumes:
      - ~/.config/pulse/cookie:/home/${OVOS_USER}/.config/pulse/cookie:ro
      - ${OVOS_CONFIG_FOLDER}:/home/${OVOS_USER}/.config/mycroft:ro
      - ovos_local_state:/home/${OVOS_USER}/.local/state/mycroft
      - ${TMP_FOLDER}:/tmp/mycroft
      - ${XDG_RUNTIME_DIR}/pulse:${XDG_RUNTIME_DIR}/pulse:ro
    depends_on:
      - ovos_messagebus

  ovos_audio:
    image: docker.io/smartgic/ovos-audio:${VERSION}
    network_mode: host
    devices:
      - /dev/snd
    environment:
      PULSE_SERVER: unix:${XDG_RUNTIME_DIR}/pulse/native
      PULSE_COOKIE: /home/${OVOS_USER}/.config/pulse/cookie
      XDG_RUNTIME_DIR: ${XDG_RUNTIME_DIR}
    volumes:
      - ~/.config/pulse/cookie:/home/${OVOS_USER}/.config/pulse/cookie:ro
      - ${OVOS_CONFIG_FOLDER}:/home/${OVOS_USER}/.config/mycroft
      - ovos_tts_cache:/home/${OVOS_USER}/.cache/mycroft
      - ${TMP_FOLDER}:/tmp/mycroft
      - ${XDG_RUNTIME_DIR}/pulse:${XDG_RUNTIME_DIR}/pulse:ro
    depends_on:
      - ovos_messagebus

  ovos_core:
    image: docker.io/smartgic/ovos-core:${VERSION}
    network_mode: host
    volumes:
      - ${OVOS_CONFIG_FOLDER}:/home/${OVOS_USER}/.config/mycroft
      - ovos_local_state:/home/${OVOS_USER}/.local/state/mycroft
      - ${TMP_FOLDER}:/tmp/mycroft
    depends_on:
      - ovos_messagebus

volumes:
  ovos_local_state:
  ovos_tts_cache:
```

The compose file reads these variables: `VERSION`, `OVOS_USER`, `OVOS_CONFIG_FOLDER`, `TMP_FOLDER`,
and `XDG_RUNTIME_DIR`. Copy
[`compose/.env.example`](https://github.com/OpenVoiceOS/ovos-docker/blob/dev/compose/.env.example)
to `.env` beside the compose file, then edit the values:

- `VERSION` is the image tag: `alpha`, `testing`, or `stable`. The `latest` tag is the same
  image as `stable`.
- `OVOS_USER` stays `ovos`, the user inside the images.
- The containers in this file run as user ID 1000. Give that user read and write access to the
  host folders.

Then start the stack:

```bash
docker compose --env-file .env up -d
```

The core image installs only one skill, `ovos-skill-boot-finished`. The other skill images
each run one skill in its own container. To add them, save the upstream
[`docker-compose.skills.yml`](https://github.com/OpenVoiceOS/ovos-docker/blob/dev/compose/docker-compose.skills.yml)
beside your file. For more skills, add
[`docker-compose.skills-extra.yml`](https://github.com/OpenVoiceOS/ovos-docker/blob/dev/compose/docker-compose.skills-extra.yml)
in the same way. Then start the files together:

```bash
docker compose --env-file .env -f docker-compose.yml -f docker-compose.skills.yml up -d
```

To add your own skill, mount `OVOS_SHARE_FOLDER` in the `ovos_core` service, as the full
reference file does: `${OVOS_SHARE_FOLDER}:/home/${OVOS_USER}/.local/share/mycroft`. The
`ovos_core` container installs each skill folder in `skills/` under `OVOS_SHARE_FOLDER` with
`uv pip install .` when it starts. Copy the folder of your skill there and restart the
container.

`OVOS_CONFIG_FOLDER` mounts the host's `mycroft.conf` directory into every container's
`~/.config/mycroft`. Every service reads the same file this way, so a single edit on the host
reaches all of them. `TMP_FOLDER` mounts one host directory at `/tmp/mycroft` in every
container, so the services share their temporary files.

The listener runs the speech-to-text (STT) plugin itself and sends the text on the bus. It can
also save recordings, when `listener.save_utterances` or `listener.record_wake_words` is
`true`. It writes them under `listener.save_path`. The default is
`~/.local/share/mycroft/listener`, where the full reference file mounts the
`ovos_listener_records` volume.

Named volumes (`ovos_local_state`, `ovos_tts_cache`, and in the full reference file also
`ovos_models`, `ovos_vosk`, `ovos_listener_records`, `ovos_nltk`) hold anything that must
survive a container rebuild: downloaded models, the TTS cache, and local runtime state.
Persona definitions are different: the full reference file bind-mounts a host directory
(`${OVOS_PERSONA_FOLDER}`) rather than using a named volume, so that data persists only as
the host path you manage yourself.

The [full reference file](https://github.com/OpenVoiceOS/ovos-docker/blob/dev/compose/docker-compose.yml)
also runs `ovos_phal` and `ovos_phal_admin` with `privileged: true` and `cap_add: [SYS_ADMIN,
DAC_OVERRIDE]` for hardware access, and `ovos_phal_admin` also mounts `/dev` and `/sys` read-only (LEDs, buttons, power
control). Add those only for the services that need direct hardware access.

## Audio device passthrough

The listener and audio containers both need `/dev/snd` passed through with `devices:
["/dev/snd"]`, plus access to the host's sound server. Upstream mounts PulseAudio's or
PipeWire's runtime socket read-only:

```yaml
volumes:
  - ${XDG_RUNTIME_DIR}/pulse:${XDG_RUNTIME_DIR}/pulse:ro
  - ${XDG_RUNTIME_DIR}/pipewire-0:${XDG_RUNTIME_DIR}/pipewire-0:ro
  - ~/.config/pulse/cookie:/home/${OVOS_USER}/.config/pulse/cookie:ro
environment:
  PULSE_SERVER: unix:${XDG_RUNTIME_DIR}/pulse/native
  PULSE_COOKIE: /home/${OVOS_USER}/.config/pulse/cookie
  XDG_RUNTIME_DIR: ${XDG_RUNTIME_DIR}
```

Without the PulseAudio cookie, the containers cannot authenticate against the host's sound
server even with the socket mounted. `ovos-docker` ships separate compose files for macOS
and Windows (`docker-compose.macos.yml`, `docker-compose.windows.yml`). Use one of them in
place of `docker-compose.yml`, because neither host exposes a native PulseAudio/PipeWire
socket the same way Linux does.

## Networking

Every service in the reference compose files runs with `network_mode: host`. There is no
private bridge network and no inter-container DNS: a container reaches the bus at
`localhost:8181`, same as a bare-metal process would.

!!! danger "Host networking shares the loopback across every container"
    With `network_mode: host`, `127.0.0.1` inside a container is the **host's** loopback, not
    a container-private one. Any process on that host, containerized or not, can reach a bus
    bound to `127.0.0.1`. Treat the whole host as the trust boundary, not the individual
    container. See [Satellites](satellites.md#thin-clients-a-shared-speech-backend)
    for the same warning applied to a thin-client fleet.

The bus listens on port `8181`. The `ovos-config` default binds it to `127.0.0.1`, but a
`containers` install of [`ovos-installer`](ovos-installer.md) binds it to `0.0.0.0`, which puts
the unauthenticated bus on the whole LAN (see
[Privacy & Security](privacy-security.md#the-messagebus-is-a-trust-boundary-not-a-security-boundary)).
In the `testing` and `stable` images, the GUI service listens on a separate port, `18181` by default (config key
`gui_websocket.base_port`, see [Bus Service](bus-service.md)). The `ovos-config` version in
those images binds the GUI socket to `0.0.0.0`. With host networking, this puts the
unauthenticated GUI socket on the whole LAN, not just the device. Set `gui_websocket.host` to
`127.0.0.1` in `mycroft.conf`, unless a remote display client needs the socket.

!!! warning "Alpha channel only"
    In the `alpha` images, `gui_websocket.host` is `127.0.0.1` by default, and `ovos-gui`
    itself starts no WebSocket server. A GUI adapter plugin supplies the connection to the
    display.

If you run these images on a private bridge network instead, the messagebus and its clients
need different values. Give the messagebus container its own config folder, with
`websocket.host` set to `0.0.0.0`, because the image health check connects to `127.0.0.1`. In
the other containers, set `websocket.host` to the name of the messagebus container (see
[Composable Deployments](composable-deployments.md)). The upstream compose files do not do
this: they rely on host networking and `localhost`.

## Server/satellite split

For the one-brain-many-speakers pattern described in
[Satellites](satellites.md#build-walkthrough-a-raw-shared-bus), split the compose file above
into a server stack and a satellite stack. The server runs the messagebus and `ovos-core`
(plus skills); each satellite runs only a listener and an audio service, with PHAL added only
if the device needs direct hardware access. Both stacks use the same images and volume layout
as [the reference compose file](#a-working-compose-file); only which services run where
changes.

The bus listens on `127.0.0.1` by default. In the server's `mycroft.conf`, set it to listen on
the network, as in [Satellites: Server config](satellites.md#server-config):

```jsonc
{
  "websocket": {
    "host": "0.0.0.0",
    "port": 8181,
    "route": "/core"
  }
}
```

!!! danger "The bus has no authentication"
    Anyone who reaches port `8181` controls the assistant. Use this layout only on a network
    that you trust. For access control, use
    [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/).

```yaml title="docker-compose.yml — server"
services:
  ovos_messagebus:
    image: docker.io/smartgic/ovos-messagebus:${VERSION}
    network_mode: host
    volumes:
      - ${OVOS_CONFIG_FOLDER}:/home/${OVOS_USER}/.config/mycroft:ro
      - ovos_local_state:/home/${OVOS_USER}/.local/state/mycroft
      - ${TMP_FOLDER}:/tmp/mycroft

  ovos_core:
    image: docker.io/smartgic/ovos-core:${VERSION}
    network_mode: host
    volumes:
      - ${OVOS_CONFIG_FOLDER}:/home/${OVOS_USER}/.config/mycroft
      - ovos_local_state:/home/${OVOS_USER}/.local/state/mycroft
      - ${TMP_FOLDER}:/tmp/mycroft
    depends_on:
      - ovos_messagebus

volumes:
  ovos_local_state:
```

```yaml title="docker-compose.yml — satellite (per device)"
services:
  ovos_listener:
    image: docker.io/smartgic/ovos-listener:${VERSION}
    network_mode: host
    devices:
      - /dev/snd
    environment:
      PULSE_SERVER: unix:${XDG_RUNTIME_DIR}/pulse/native
      PULSE_COOKIE: /home/${OVOS_USER}/.config/pulse/cookie
      XDG_RUNTIME_DIR: ${XDG_RUNTIME_DIR}
    volumes:
      - ~/.config/pulse/cookie:/home/${OVOS_USER}/.config/pulse/cookie:ro
      - ${OVOS_CONFIG_FOLDER}:/home/${OVOS_USER}/.config/mycroft:ro
      - ${TMP_FOLDER}:/tmp/mycroft
      - ${XDG_RUNTIME_DIR}/pulse:${XDG_RUNTIME_DIR}/pulse:ro

  ovos_audio:
    image: docker.io/smartgic/ovos-audio:${VERSION}
    network_mode: host
    devices:
      - /dev/snd
    environment:
      PULSE_SERVER: unix:${XDG_RUNTIME_DIR}/pulse/native
      PULSE_COOKIE: /home/${OVOS_USER}/.config/pulse/cookie
      XDG_RUNTIME_DIR: ${XDG_RUNTIME_DIR}
    volumes:
      - ~/.config/pulse/cookie:/home/${OVOS_USER}/.config/pulse/cookie:ro
      - ${OVOS_CONFIG_FOLDER}:/home/${OVOS_USER}/.config/mycroft
      - ovos_tts_cache:/home/${OVOS_USER}/.cache/mycroft
      - ${TMP_FOLDER}:/tmp/mycroft
      - ${XDG_RUNTIME_DIR}/pulse:${XDG_RUNTIME_DIR}/pulse:ro

  # Add only if this satellite needs direct hardware access (LEDs, buttons, power).
  # Set OVOS_CONFIG_PHAL_FOLDER in .env too.
  # ovos_phal:
  #   image: docker.io/smartgic/ovos-phal:${VERSION}
  #   network_mode: host
  #   privileged: true
  #   cap_add: [SYS_ADMIN, DAC_OVERRIDE]
  #   volumes:
  #     - ${OVOS_CONFIG_FOLDER}:/home/${OVOS_USER}/.config/mycroft
  #     - ${OVOS_CONFIG_PHAL_FOLDER}:/home/${OVOS_USER}/.config/OpenVoiceOS
  #     - ${TMP_FOLDER}:/tmp/mycroft

volumes:
  ovos_tts_cache:
```

Point each satellite's mounted `mycroft.conf` at the server, since `network_mode: host`
puts every container on the satellite behind the satellite host's own IP, not a container
name:

```jsonc
{
  "websocket": {
    "host": "192.168.1.10",
    "port": 8181,
    "route": "/core"
  }
}
```

Replace `192.168.1.10` with the server host's real LAN address. With `network_mode: host`
this must be a real IP or hostname, never a container or service name: host networking has
no inter-container DNS (see [Networking](#networking) above). See
[Satellites: Satellite config](satellites.md#satellite-config) for the same setting applied
to a bare-metal deployment, and the warnings there about the shared-session and
localhost-default pitfalls.

## Headless: STT/TTS servers as containers

Two sibling repositories,
[`ovos-docker-stt`](https://github.com/OpenVoiceOS/ovos-docker-stt) and
[`ovos-docker-tts`](https://github.com/OpenVoiceOS/ovos-docker-tts), build standalone STT
and TTS server images, one per baked-in engine:
`ovos-stt-server-onnx-asr`, `ovos-stt-server-onnx-asr-cuda`, `ovos-tts-server-piper`,
`ovos-tts-server-kokoro`, `ovos-tts-server-phoonnx`, and others. The two `onnx-asr` images
are for `linux/amd64` only, so they do not run on a Raspberry Pi. These servers serve plain
HTTP and have no bus dependency, so they work as a shared backend for bare-metal or
thin-client satellites that only run the bus, listener, and audio locally. See
[Self-hosted STT Server](stt-server.md) and [Self-hosted TTS Server](tts-server.md) for the
HTTP contract and plugin-side config keys, and
[Satellites: thin clients + a shared speech backend](satellites.md#thin-clients-a-shared-speech-backend)
for a worked compose example splitting the speech backend from the thin client.

### Memory limits and OOM kills

Two traps when you cap a speech container's memory (`mem_limit` / `deploy.resources`):

- **Size the limit above any application cache budget, with real headroom.** A model or
  voice cache setting bounds what the application *tries* to keep, not what the process
  actually holds; the only hard ceiling is the cgroup limit, which the kernel enforces by
  killing the process. If a service is being OOM-killed, raising its cache budget keeps
  *more* resident and makes the kills more frequent, not less.
- **`docker inspect` cannot tell you it happened.** `State.ExitCode`, `State.OOMKilled`,
  and `docker ps` all describe the currently running instance, so they read `0`/`false`/`Up`
  no matter how many earlier instances died, and `RestartCount` misses worker-process kills
  inside the container entirely. The truthful instrument is the kernel log on the host:

```bash
journalctl -k | grep -iE "oom-kill|Killed process"
```

A container that "keeps getting slow" while showing `Up` in `docker ps` is the classic
presentation of this failure mode.

## Speech on the device

The listener image can run speech recognition on the device, and the audio image can run the
voice on the device. Neither then needs an STT or TTS server. The image channel decides whether
an image has that function.

!!! warning "Alpha channel only"
    Only the `alpha` listener image installs
    [`ovos-stt-plugin-onnx-asr`](https://github.com/OpenVoiceOS/ovos-stt-plugin-onnx-asr). That
    plugin needs `ovos-plugin-manager` 2.1.1 or later. This version does not fit the other
    packages of the `testing` and `stable` images, so those images skip the plugin.

The `stable` audio image installs no on-device voice: its `ovos-audio` 0.4 extras include
neither `phoonnx` nor Piper. For the voice on the device, use the `testing` or `alpha` image.

The compose files declare two volumes for the models, so an image update does not download
them again:

| Volume | Service | Path in the container |
|---|---|---|
| `ovos_stt_models` | listener | `~/.local/share/ovos_stt_plugin_onnxasr` |
| `ovos_tts_models` | audio | `~/.cache/phoonnx` |

The recognition model needs more memory than the standard limit. Set the limit for each service
with these variables. Each one falls back to `STANDARD_MEMORY_LIMIT` when you do not set it:

| Variable | Service |
|---|---|
| `LISTENER_MEMORY_LIMIT` | listener |
| `AUDIO_MEMORY_LIMIT` | audio |

`STANDARD_MEMORY_LIMIT` is `1G` by default, and `512M` with the Raspberry Pi overrides in
`docker-compose.raspberrypi.yml`.

When you choose [`local` speech](ovos-installer-scenarios.md#speech-if-applicable) with the
[`containers` method](ovos-installer.md#non-interactive-scenario-install), the
[`ovos-installer`](https://github.com/OpenVoiceOS/ovos-installer) sets both limits. By default,
it sets `LISTENER_MEMORY_LIMIT` to `4G` and `AUDIO_MEMORY_LIMIT` to `1G`.

## Containerized HiveMind

`ovos-docker` does not build or push a HiveMind image itself, but its own
`compose/docker-compose.hivemind.yml` already ships a ready-made stack: `hivemind_listener`
and `hivemind_cli` services (pulling the `docker.io/smartgic` images) wired to the
`ovos_core` dependency chain — start there before reaching for the separate project.
The images themselves come from HiveMind's own project,
[HiveMind-Docker](https://github.com/JarbasHiveMind/hivemind-docker), with its own images
(published under `docker.io/smartgic`, built with Docker Buildx Bake for `linux/amd64` and
`linux/arm64`) and compose files for a HiveMind server (`hivemind-core`), satellite, and
chatroom components. Check the HiveMind-Docker repository for the image tags and compose usage.

For HiveMind installation, clients, and permissions, see the
[HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/). For the
OVOS side of the integration, see [Remote Agents with HiveMind](hivemind-agents.md).

## Limitations

- **Wake word and mic latency.** The listener still runs continuous audio capture and wake
  word detection inside the container. Passing `/dev/snd` and the sound-server socket through
  adds a layer compared to a bare-metal process; on constrained hardware, measure wake word
  latency before committing to a containerized listener rather than assuming it matches
  bare metal.
- **GPU access.** The CUDA images need an NVIDIA GPU. First configure your container engine for
  GPUs, for example with the NVIDIA Container Toolkit. The `docker-compose.cuda.yml` files of
  [`ovos-docker-stt`](https://github.com/OpenVoiceOS/ovos-docker-stt) and
  [`ovos-docker-tts`](https://github.com/OpenVoiceOS/ovos-docker-tts) reserve the GPU. For
  example, in `ovos-docker-stt`, run
  `docker compose -f docker-compose.cuda.yml up -d ovos_stt_onnx_asr`.
- **Privileged containers.** PHAL and PHAL-admin need `privileged: true` for hardware access
  (LEDs, buttons, power). That is a real, not cosmetic, trust boundary: a privileged
  container has the same access to the host as a root process would.

---
**Read next:** [Production Operations](production-operations.md)
**Related:** [Composable Deployments](composable-deployments.md) · [Self-hosted STT Server](stt-server.md) · [Self-hosted TTS Server](tts-server.md) · [TTS Server Deployment](tts-server-deployment.md)
