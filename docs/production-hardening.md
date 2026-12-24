# Production Hardening

<!-- agent-hint
covers: network exposure rules and reverse proxies for the HTTP servers
source: OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-messagebus:ovos_messagebus/__main__.py, OpenVoiceOS/ovos-stt-server:ovos_stt_http_server/__main__.py, OpenVoiceOS/ovos-tts-server:ovos_tts_server/__main__.py, OpenVoiceOS/ovos-translate-server:ovos_translate_server/__main__.py, OpenVoiceOS/ovos-translate-server:ovos_translate_server/mcp_server.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/__main__.py, OpenVoiceOS/ovos-persona-server:ovos_persona_server/__init__.py, OpenVoiceOS/ovos-control-panel:ovos_webui/service.py, OpenVoiceOS/ovos-control-panel:ovos_webui/auth.py, JarbasHiveMind/hivemind-core:hivemind_core/config.py, JarbasHiveMind/hivemind-http-protocol:hivemind_http_protocol/__init__.py, OscillateLabsLLC/ovos-skill-config-tool:ovos_skill_config/main.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/production-hardening.md
see: production-operations.md
-->

!!! abstract "In a nutshell"
    OVOS ships several network services. Only some bind to `127.0.0.1` by default. Many listen on
    all interfaces (`0.0.0.0`). The table below gives the port, the default bind, the
    authentication and the TLS support of each one. Rules for a shared network follow the table.

!!! tip "Looking for operations instead?"
    Looking for systemd units, readiness probes, log locations, backups, or staged upgrades
    instead? See [Production Operations](production-operations.md). The hardening rules
    below are the security slice of that material.

---

## Network hardening

OVOS ships several network services. The messagebus binds to `127.0.0.1` by default. Most HTTP
servers and the HiveMind listener bind to `0.0.0.0`, which accepts connections from the whole
network. Check each service before you start it on a shared network.

| Service | Port | Default bind | Auth? | TLS? |
|---|---|---|---|---|
| [Messagebus](bus-service.md) | 8181 | `127.0.0.1`, but `0.0.0.0` in a `containers` install of `ovos-installer` | None | Optional (`websocket.ssl`), in prereleases only. The stable release has none |
| [GUI WebSocket](gui-service.md#configuration) | 18181 | `0.0.0.0` in the stable `ovos-config`, `127.0.0.1` in its prereleases | None | None |
| [Skill Settings web UI](skill-settings.md) | 8000 | `0.0.0.0` (all interfaces) | Basic auth, default `ovos`/`ovos` | None (put a proxy in front for TLS) |
| [STT server](stt-server.md) | 8080 | `0.0.0.0` | None | None (put a proxy in front for TLS) |
| [TTS server](tts-server.md) | 9666 | `0.0.0.0` | None | None (put a proxy in front for TLS) |
| [Translate server](translate-server.md) HTTP API | 9686 | `0.0.0.0` | None | None (put a proxy in front for TLS) |
| [Translate server](translate-server.md) standalone MCP process (`python -m ovos_translate_server.mcp_server`) | 9687 | `127.0.0.1` | None | None |
| [Persona server](persona-server.md) | 8337 | `0.0.0.0` | None | None (put a proxy in front for TLS) |
| [OVOS Control Panel](https://github.com/OpenVoiceOS/ovos-control-panel) | 8500 | `127.0.0.1` | Optional token (`webui.access_token`, 8 characters or more). With no token, the pages and the configuration API are open. Installs, speaking and device controls are refused | None (put a proxy in front for TLS) |
| [HiveMind](hivemind-agents.md) listener | 5678 | `0.0.0.0` | Access key + password (Noise handshake) | Optional (`ssl` + `cert_dir`/`cert_name` in server config) |
| [HiveMind](hivemind-agents.md) HTTP listener (needs [`hivemind-http-protocol`](https://github.com/JarbasHiveMind/hivemind-http-protocol)) | 5679 | `0.0.0.0` | Access key + password | Optional (`ssl` in server config) |

The STT, TTS, translate and persona servers accept `--mcp`. That flag adds an `/mcp` endpoint on
the server's own port and bind address, with no authentication. It needs the `mcp` extra of the
server. The TTS and persona servers also accept requests from every web origin (CORS `*`).

The HiveMind HTTP listener runs when `network_protocol` in the server config names it. On a first
run, `hivemind-core` names it when `hivemind-http-protocol` is installed.

!!! warning "Alpha channel only"
    The OVOS Control Panel has prereleases only (`pip install -U --pre ovos-control-panel`). The
    `--mcp` flag of the STT, translate and persona servers is in prereleases only. So is the
    standalone translate MCP process. The stable TTS server has `--mcp`. The STT and translate
    server prereleases also accept requests from every web origin.

    HiveMind needs prereleases on both sides (`pip install -U --pre hivemind-core` on the server).
    The Noise handshake and the first-run rule for the HTTP listener describe that channel.
    Messagebus TLS (`websocket.ssl`) needs `pip install -U --pre ovos-messagebus`. With no
    `websocket.ssl_cert` and `websocket.ssl_key`, the messagebus makes a self-signed certificate.
    That step needs `pip install -U --pre "ovos-messagebus[ssl]"`.

    The `127.0.0.1` default of the GUI WebSocket is in the `ovos-config` prereleases only. The
    stable `ovos-gui` accepts only `ovos-config` versions below 3.0.0, and the stable
    `ovos-messagebus` accepts only versions below 2.0.0. On a stable install, keep the stable
    `ovos-config` and set `gui_websocket.host` to `127.0.0.1` in `mycroft.conf`. The GUI
    WebSocket itself belongs to the stable `ovos-gui`: the prereleases from `1.6.0a1` start no
    WebSocket server themselves. If you install the adapter `ovos-legacy-mycroft-gui-plugin`,
    it opens this WebSocket on port 18181 and reads the same `gui_websocket.host`. The `uvicorn` translate server needs
    `pip install -U --pre ovos-translate-server`. The `/openai/v1/models` route of the persona
    server needs `pip install -U --pre ovos-persona-server`.

!!! warning "The GUI WebSocket has no authentication, origin check, or TLS"
    The GUI WebSocket has no authentication, no origin check, and no TLS option at all, and
    a client can send messages that the service puts on the core bus, with a dotted message type
    and data that the client chooses. The stable `ovos-config` binds it to `0.0.0.0`. Set
    `gui_websocket.host` to `127.0.0.1` in `mycroft.conf`. The `ovos-config` prereleases bind it
    to `127.0.0.1` by default. Use `0.0.0.0` only if a remote display genuinely needs network
    access. See
    [GUI Service: Configuration](gui-service.md#configuration) for the full warning and the
    VPN/reverse-proxy alternative.

### Set the bind address

| Service | Setting |
|---|---|
| Messagebus | `websocket.host` in `mycroft.conf` |
| GUI WebSocket | `gui_websocket.host` in `mycroft.conf` |
| Skill Settings web UI | `CONFIG_HOST=127.0.0.1` (port: `CONFIG_PORT`). Change the login with `OVOS_CONFIG_USERNAME` and `OVOS_CONFIG_PASSWORD` |
| STT, TTS, translate and persona servers | `--host 127.0.0.1` |
| OVOS Control Panel | `--host` or `OVOS_WEBUI_HOST` |
| HiveMind listener | `network_protocol.hivemind-websocket-plugin.host` in `~/.config/hivemind-core/server.json` |
| HiveMind HTTP listener | `network_protocol.hivemind-http-plugin.host` in the same file |

### Rules to follow

- Keep every service on `127.0.0.1` unless you have a specific reason to open it. The HiveMind
  listener is the usual exception, because satellites must reach it.
- Never expose the messagebus or the GUI WebSocket to the internet. Neither one has
  authentication, and either one gives a client control of the assistant (see
  [Security & Trust Model: The bus has no authentication](security-model.md#the-bus-has-no-authentication)).
- If satellite devices need to reach the bus directly (uncommon; most setups should use
  HiveMind instead, see below), bind it to `0.0.0.0` only on a network you control, and
  firewall the port to that network's subnet. For example, with `ufw`, allow only a trusted
  LAN:

  ```bash
  ufw allow from 192.168.1.0/24 to any port 8181 proto tcp
  ufw deny 8181/tcp
  ```

  Replace `192.168.1.0/24` with your actual LAN subnet.
- For anything beyond a single trusted LAN (a phone on mobile data, a satellite in another
  building, a device you don't administer), use [HiveMind](hivemind-agents.md) instead of
  opening the bus. HiveMind gives satellites an authenticated, encrypted channel without
  widening the bus itself. The server is
  [`hivemind-core`](https://github.com/JarbasHiveMind/hivemind-core). See the
  [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/), and
  [Composable Deployments: Satellites](satellites.md) for how a satellite fits into a wider
  topology.
- Serving the bus itself over TLS (for the cases above where it does need to leave localhost)
  is covered in [Bus restart / reconnect behavior: Serving the bus over TLS](bus-reconnect.md#bus-restart-reconnect-behavior).

### Reverse-proxying the HTTP servers

The [STT](stt-server.md), [TTS](tts-server-deployment.md), [persona](persona-server.md) and
prerelease [translate](translate-server.md) servers are all plain `uvicorn` apps with no built-in
TLS, so fronting them with a reverse proxy for HTTPS is the normal deployment shape. The stable
translate server is a Flask app, and the `uvicorn` steps below do not apply to it.

A proxy in front of a `uvicorn` app has one sharp edge: `uvicorn` only honors the proxy's
`X-Forwarded-Proto` header from an address it already trusts, and by default it trusts only the
loopback addresses (`127.0.0.1` and `::1`). A proxy that connects from another address — a
container on a bridge network, another host — is untrusted, so `uvicorn` ignores the header and
reports the request as plain `http://`. If the app or the proxy then redirects based on that (a
common HTTPS-enforcement pattern), the redirect's `Location` comes back `http://` instead of `https://`. A client that follows it leaves HTTPS. If a
`301` or `302` answers on the way, many clients send the next request as a `GET` with no body.
That drops whatever the original `POST` carried.

The symptom is an opaque `400` partway through a request sequence, and it shows up only with
clients that follow redirects; driving the same endpoint directly with `curl` succeeds, which
sends the search in the wrong direction (the proxy, not `uvicorn`'s trust list).

Fix it by telling `uvicorn` which address to trust, via the `FORWARDED_ALLOW_IPS` environment
variable (none of these four servers has a CLI flag for it). Trust the address that the server
sees the proxy connect from:

- A proxy on the same host that connects to the server on `127.0.0.1` is trusted by default.
- For a proxy container on the same Docker network as the server, it is the proxy container's
  own address.
- For a proxy on the Docker host that connects to a published port, it is usually the gateway of
  that network.

Read the addresses with `docker network inspect <network>`. A container address can change when
Docker makes the container again. Give the proxy a fixed address, or trust the subnet of a network
that holds only the proxy and the server:

```bash
FORWARDED_ALLOW_IPS=172.20.0.0/24 ovos-tts-server --engine {YOUR_TTS_PLUGIN}
```

[Running OVOS in Containers: Networking](docker-deployment.md#networking) covers host and bridge
networks.

A wildcard (`FORWARDED_ALLOW_IPS=*`) makes `uvicorn` trust the header from any source, which
defeats the point of the check on a server reachable from more than one network.

To confirm this is the bug, request an existing route with one more slash through the proxy. The
server answers with a `307` to the route without the slash. The scheme in `Location` is the scheme
that `uvicorn` believes. On the STT and TTS servers, and on the translate server prereleases:

```bash
curl -s -D - -o /dev/null https://tts.example.com/status/
```

On the persona server, use `/api/tags/` for the stable release and `/openai/v1/models/` for the
prereleases. A `Location` that starts with `https://` means the trust list is right. `http://`
means that `uvicorn` does not trust the proxy's address, or that the proxy does not send
`X-Forwarded-Proto`.

---
**Read next:** [Production Operations](production-operations.md)
**Related:** [Security Model](security-model.md) · [Privacy & Security](privacy-security.md) · [Public Server Stack](public-server-stack.md) · [Satellites](satellites.md) · [HiveMind Agents](hivemind-agents.md)

**Source code:** [ovos-messagebus](https://github.com/OpenVoiceOS/ovos-messagebus) · [ovos-gui](https://github.com/OpenVoiceOS/ovos-gui) · [ovos-config](https://github.com/OpenVoiceOS/ovos-config) · [ovos-stt-server](https://github.com/OpenVoiceOS/ovos-stt-server) · [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server) · [ovos-translate-server](https://github.com/OpenVoiceOS/ovos-translate-server) · [ovos-persona-server](https://github.com/OpenVoiceOS/ovos-persona-server) · [ovos-skill-config-tool](https://github.com/OscillateLabsLLC/ovos-skill-config-tool) · [hivemind-core](https://github.com/JarbasHiveMind/hivemind-core)
