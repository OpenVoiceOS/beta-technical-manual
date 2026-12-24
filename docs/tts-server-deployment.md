# TTS Server Deployment

<!-- agent-hint
covers: the ovos-tts-plugin-server client plugin and its config keys, the --mcp flag of ovos-tts-server, and Docker deployment of ovos-tts-server
source: OpenVoiceOS/ovos-tts-server-plugin:ovos_tts_plugin_server/__init__.py, OpenVoiceOS/ovos-tts-server:ovos_tts_server/__main__.py, OpenVoiceOS/ovos-tts-server:ovos_tts_server/mcp_server.py, OpenVoiceOS/ovos-tts-server:pyproject.toml, OpenVoiceOS/ovos-tts-server:docker-compose.yml, OpenVoiceOS/ovos-tts-server:Dockerfile, OpenVoiceOS/ovos-tts-server:config/mycroft.conf, OpenVoiceOS/ovos-audio:ovos_audio/service.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: tts-server.md
-->

!!! abstract "In a nutshell"
    Point a live OVOS instance at your [TTS Server](tts-server.md) through the companion client plugin, and run the server itself in Docker. For the server's own usage, CLI options, and HTTP API, see [TTS Server](tts-server.md).

## Companion Plugin

Point your OVOS instance at this TTS server with the companion client plugin
(repo [`ovos-tts-server-plugin`](https://github.com/OpenVoiceOS/ovos-tts-server-plugin), class `OVOSServerTTS`, entry point and PyPI package
`ovos-tts-plugin-server`):

```bash
pip install -U --pre ovos-tts-plugin-server

```

!!! note "Key name: `host`, not `urls`"
    This TTS companion plugin reads the **`host`** key. The
    [STT companion plugin](stt-server.md#companion-plugin) reads a different key,
    **`urls`** (a list). The two are not interchangeable. If you set the wrong key, the
    plugin does not error. It silently ignores the value and falls back to the
    public servers described below.

**Configuration** [`mycroft.conf`](config.md):

```json
{
  "tts": {
    "module": "ovos-tts-plugin-server",
    "ovos-tts-plugin-server": {
        "host": "http://localhost:9666",
        "voice": "xxx",
        "v2": true,
        "verify_ssl": true,
        "tts_timeout": 5
     }
 } 
}

```

Config keys of `ovos-tts-plugin-server`, under `tts.ovos-tts-plugin-server`:

| Key | Default | Description |
|-----|---------|-------------|
| `host` | public servers | Server base URL, or a list of URLs to try in order. If unset, a built-in list of public OVOS TTS servers is shuffled and used. |
| `v2` | `true` | Use `/v2/synthesize` (utterance as a query param); set `false` to use the legacy `/synthesize/{utterance}` path. |
| `voice` | plugin default | Voice name forwarded as a query param (omitted when unset or `"default"`). |
| `verify_ssl` | `true` | Verify the server's TLS certificate. |
| `tts_timeout` | `5` | Per-request timeout in seconds. |

If you set `host`, the plugin uses only those servers. If all servers fail, synthesis fails.
`ovos-audio` then uses the plugin that `tts.fallback_module` names. That key is empty by default,
so the assistant says nothing. To keep a voice when your server is down, set `fallback_module` to
an offline [TTS plugin](tts-plugins.md).

!!! warning "Alpha channel only"
    With `v2` set to `true`, the prerelease plugin also tries the legacy `/synthesize/{utterance}`
    path on a server when the `/v2/synthesize` request fails. Then it tries the next server. The
    stable release does not try the legacy path.

**Restart and verify**

After editing the config, restart the client so it picks up the change, then confirm it
is actually talking to your server:

```bash
# raspOVOS
ovos-restart

# ovos-installer, virtualenv method on Linux
systemctl --user restart ovos.service

# ovos-installer, virtualenv method with Raspberry Pi tuning (system units)
sudo systemctl restart ovos.service
```

Ask the assistant to say a sentence that it did not say before. A sentence that is in the TTS
cache makes no request. Then look at the access log of your `ovos-tts-server` (the server
terminal, or `docker logs <container>`). The log has one line for each request.

The plugin sends a direct HTTP request and puts nothing on the messagebus, so a bus monitor does
not show it. To see the URL on the client, set `"log_level": "DEBUG"` in `mycroft.conf`. Then look
for `Chosen TTS server` in the `ovos-audio` log.

!!! warning "No `host` configured → public servers, not local failure"
    If you omit `host`, the plugin does **not** fail. It silently falls back to a built-in
    list of **public** OVOS TTS servers run by community members, shuffled and tried in order.
    That's fine for a quick test, but every sentence your assistant speaks is sent to a
    third-party server by default until you set `host` yourself. Always set `host` explicitly
    (as in the localhost example above) for any real deployment. See
    [Privacy & Security](privacy-security.md).

--8<-- "snippets/community-servers.md"

See [TTS plugins](tts-plugins.md) for fully offline voices if you'd rather not depend on any server.

## MCP

Like the [STT](stt-server.md), [translate](translate-server.md) and
[persona](persona-server.md) servers, `ovos-tts-server` mounts its MCP endpoint only
when started with the `--mcp` flag (installing the `mcp` extra alone is not enough):

```bash
pip install -U --pre 'ovos-tts-server[mcp]'
ovos-tts-server --engine {YOUR_TTS_PLUGIN} --mcp
```

The endpoint lands at `/mcp`, on the same host and port as the HTTP API. Installing the extra
without the flag does nothing observable at startup — the server starts and the HTTP API works
normally — but `/mcp` returns `404`, which looks like a routing problem rather than a missing
flag. If MCP tool calls return `404`, check that you passed `--mcp` and that the `mcp` extra is
installed. With `--mcp` and no extra, the server starts and logs `MCP support not available`.

!!! warning "Alpha channel only"
    The `mcp` extra of the prerelease requires `fastmcp>=4.1.1`. `fastmcp` installs the official
    `mcp` SDK 2.x as a dependency. MCP SDK 2.0 has no `mcp.server.fastmcp.FastMCP`, so a server
    that imports that symbol fails to start on the 2.x SDK. This server *serves* MCP with the
    `fastmcp` package. The stable release requires the `mcp` SDK 1.x and not `fastmcp`.

A client of a different MCP server (such as `ovos-mcp-toolbox`, see
[Agent Tool Plugins](tool-plugins.md)) uses the official `mcp` SDK directly.

## Docker Deployment

The [`ovos-tts-server`](https://github.com/OpenVoiceOS/ovos-tts-server) repository ships its own `Dockerfile` and `docker-compose.yml` (image `ghcr.io/openvoiceos/ovos-tts-server:dev`, host port 8080 to container port 9666). A minimal `Dockerfile` follows.

!!! warning "The compose file of the repository is a proxy, not a local voice"
    `docker-compose.yml` starts the server with `--engine ovos-tts-plugin-server`, and its
    `config/mycroft.conf` sets no `host`. The container thus sends each sentence that it has to
    synthesize to the public OVOS TTS servers. To use your own server, set `host` under
    `tts.ovos-tts-plugin-server` in `./config/mycroft.conf`. The commented `TTS_HOST` line in the
    compose file has no effect, because no code reads that variable. To synthesize in the
    container, add an engine plugin to the `Dockerfile` and change `--engine` in
    `docker-compose.yml`, or use the minimal `Dockerfile` below.

!!! tip "Some TTS plugins ship their own Docker image"
    A few TTS plugin repositories (for example the
    [eSpeak NG](https://github.com/OpenVoiceOS/ovos-tts-plugin-espeakNG),
    [S.A.M.](https://github.com/OpenVoiceOS/ovos-tts-plugin-SAM), and
    [Mimic](https://github.com/OpenVoiceOS/ovos-tts-plugin-mimic) engines)
    ship their own `Dockerfile` and `docker-compose.yml`. These build a container that serves
    that engine behind `ovos-tts-server`. Check a plugin's own repository for a Dockerfile
    before you write one.

**Create a Dockerfile**

```dockerfile
FROM python:3.11-slim
RUN pip install -U --pre ovos-tts-server
RUN pip install -U --pre {YOUR_TTS_PLUGIN}
ENTRYPOINT ["ovos-tts-server", "--engine", "{YOUR_TTS_PLUGIN}"]

```

**Build & Run**

```bash
docker build -t my-ovos-tts .
docker run -p 9666:9666 my-ovos-tts

```

Pre-built containers are also available via the [ovos-docker-tts](https://github.com/OpenVoiceOS/ovos-docker-tts)
repository.

If you cap the container's memory, size the limit well above any voice-cache budget and read
[Memory limits and OOM kills](docker-deployment.md#memory-limits-and-oom-kills) before
debugging a server that keeps getting slow while showing `Up`.

---
**Read next:** [TTS Server](tts-server.md)
**Related:** [STT Server](stt-server.md) · [TTS Plugins](tts-plugins.md) · [Server Compatibility Layers](server-compat-layers.md)
