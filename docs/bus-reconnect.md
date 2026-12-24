# Bus restart / reconnect behavior

<!-- agent-hint
covers: client behaviour when the message bus restarts, and the bus over TLS
source: OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py, OpenVoiceOS/ovos-messagebus:ovos_messagebus/__main__.py, OpenVoiceOS/ovos-messagebus:ovos_messagebus/ssl_utils.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: bus-service.md
-->

!!! abstract "In a nutshell"
    When a client's connection to `ovos-messagebus` fails with a socket error, the client backs
    off and reconnects on its own. The client keeps no replay queue, so a message that it cannot
    send is dropped. The stable and prerelease clients differ in how they handle a close from the
    server and a send during the outage. The sections below cover the reconnect mechanics and how
    to serve the bus over TLS.

## Bus restart / reconnect behavior

Restarting [`ovos-messagebus`](https://github.com/OpenVoiceOS/ovos-messagebus) is the single most
common operational disruption, because every other service (`ovos-core`,
`ovos-dinkum-listener`, `ovos-audio`, `ovos-PHAL`) holds a `MessageBusClient` connection to it.
What each of those clients does when that connection drops is defined once, in the
`MessageBusClient` of [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client), and
applies identically to every service built on it.

**Detecting the drop.** A socket error reaches the client's `on_error` handler, for example a
`WebSocketConnectionClosedException` or a `ConnectionRefusedError`/`ConnectionResetError`.
`on_error` closes the socket and reconnects after a delay. A close frame from the server reaches
`on_close`. In the stable `ovos-bus-client` 1.x, such a close starts a reconnect only if the
installed `websocket-client` also calls `on_error` for it, as version 1.9.2 does. With a version
that calls only `on_close`, for example 1.2.3, the client stays offline until its process
restarts.

**Backoff.** Reconnection starts at a 5-second delay and doubles on each further failure, capped
at 60 seconds, so a device left disconnected for a while does not overload the bus with reconnect
attempts. A successful reconnect resets the delay back to 5 seconds for next time.

**Client events.** Your handlers stay registered across a reconnect. To react to a restart,
subscribe to the client events with `bus.on()`. The `reconnecting` event comes before each
attempt, and `open` marks a working connection. The handlers of these events take no argument.
In the stable client, a socket error does not emit `close` before the reconnect. Also,
`bus.close()` during an outage does not stop the reconnect loop.

!!! warning "Alpha channel only"
    A prerelease `ovos-bus-client` changes the reconnect mechanics:

    ```bash
    pip install -U --pre "ovos-bus-client>=2.11.30a1"
    ```

    - `on_error` and `on_close` both clear the "connected" flag and schedule a reconnect. A close
      from the server starts a reconnect with any `websocket-client` version.
    - Every drop emits `close` before `reconnecting`.
    - Each wait has a random spread of plus or minus 20 %, so clients that lost the bus together
      do not retry together.
    - The wait values are the class attributes `RECONNECT_INITIAL_S`, `RECONNECT_MAX_S` and
      `RECONNECT_JITTER` of `MessageBusClient`.
    - `bus.close()` stops the reconnect loop, also during a wait.

**In-flight calls during the outage.** With the stable `ovos-bus-client` 1.x, an `emit()` after a
drop does not wait. The send fails, and the client logs the failure and drops the message.
`wait_for_response()` then returns `None` after its `timeout`. Before the first connection,
`emit()` blocks until a started client connects. If nothing started the client with
`run_forever()` or `run_in_thread()`, `emit()` raises a `ValueError` after 10 seconds.
`wait_for_message()` sends nothing, so it waits only for its `timeout`.

!!! warning "Alpha channel only"
    With a prerelease `ovos-bus-client`, `emit()` (and therefore `wait_for_response()`, which
    calls `emit()` internally) waits for the connection to come back. It waits up to 10 seconds,
    then up to 10 seconds more if the client had already started running. If the client
    reconnects in that time, it sends the message. If not, it logs `bus client did not reconnect`
    and drops the message. If nothing started the client, `emit()` raises a `ValueError` after
    the first 10 seconds.

    `wait_for_response()` starts its reply timeout after the send step. While the bus is down,
    the send step takes about 20 seconds for one frame. For an intent topic, or an `ovos.*` topic
    with a legacy twin, `emit()` sends two frames, so the step can take about 40 seconds.

**The client keeps no replay queue.** It does not store a failed message and send it again
later. A frame sent before the client detects the drop can be lost. A disconnected client also
misses every message that the bus relays in that time.

**Sessions.** A reconnect does not clear the sessions that the client holds in memory. A request
and response pair that straddles the restart can be lost, so treat it as failed. The stable
client sends `ovos.session.sync` on each connect, to request the default session again.

!!! warning "Alpha channel only"
    A prerelease `ovos-bus-client` sends no session sync on connect.

**Malformed frames.** The stable client does not check for a malformed frame. The error reaches
`on_error` and causes a reconnect.

!!! warning "Alpha channel only"
    A prerelease `ovos-bus-client` drops and logs a frame that fails to deserialize, or whose
    session carrier isn't a JSON object. It does not close the connection or start a reconnect. A
    socket failure, a close from the server, or another error that reaches `on_error` does.

See [Production Operations](production-operations.md#keep-services-running-systemd-units) for how
this interacts with `systemd`'s own `Restart=`/`After=` ordering across the OVOS services.

!!! info "Serving the bus over TLS"
    [HiveMind](hivemind-agents.md)
    ([HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/)) is one
    route to encrypted transport across hosts. A prerelease `ovos-messagebus` can also serve
    `wss://` itself.

!!! warning "Alpha channel only"
    TLS on the server needs a prerelease of `ovos-messagebus`. The stable release 0.0.10 ignores
    `websocket.ssl` and serves plaintext `ws://`.

    ```bash
    pip install -U --pre "ovos-messagebus[ssl]>=0.2.7a1"
    ```

    Set `websocket.ssl: true` and the Tornado `ovos-messagebus` serves `wss://` itself, so nothing
    needs to sit in front of it. Point it at an existing certificate with `websocket.ssl_cert`
    and `websocket.ssl_key`:

    ```jsonc
    "websocket": {
        "ssl": true,
        "ssl_cert": "/etc/ssl/certs/ovos-bus.crt",
        "ssl_key": "/etc/ssl/private/ovos-bus.key"
    }
    ```

    If `ssl` is on but no cert/key are configured, the bus generates a self-signed pair on first
    start (under `$XDG_DATA_HOME/OpenVoiceOS/ovos-messagebus/certs/`). This path needs the `ssl`
    extra. If the extra is missing, the bus does not fall back to plaintext: it opens no port.
    The process stays up and still logs `Message bus service started!`, so look for the
    `RuntimeError` traceback in its error output.

    Clients built on `ovos-bus-client` 2.11.31a1 or later use `wss://` when they have the same
    `websocket.ssl: true`. The `MessageBusClient()` of the stable 1.5.0 release ignores the key and
    connects to `ws://`, unless the code passes `ssl=True`.
    Clients that use `wss://` verify the server certificate, so they reject the self-signed certificate until they
    trust it. Add `ovos-messagebus.crt` to the system trust store of each client machine. As an
    alternative, set the environment variable `WEBSOCKET_CLIENT_CA_BUNDLE` of each client service
    to the path of that file. The client then trusts only the certificates in that file.

    The self-signed certificate is valid only for `localhost`, `127.0.0.1` and the hostname of
    the bus machine. For any other address, configure your own certificate. The alternative
    `webrockets` backend does not terminate TLS itself. Use the default Tornado backend to serve
    `wss://` directly.

---
**Read next:** [messagebus Service](bus-service.md)
**Related:** [Production Operations](production-operations.md) · [Production Hardening](production-hardening.md) · [Watching the Bus](troubleshooting-bus.md) · [HiveMind](hivemind-agents.md)
