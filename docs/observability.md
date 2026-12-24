# Observability

<!-- agent-hint
covers: what monitoring OVOS offers and how to build fleet alerts
source: OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-busmon:ovos_busmon/service.py, OpenVoiceOS/ovos-utils:ovos_utils/log_parser.py, OpenVoiceOS/ovos-utils:ovos_utils/prometheus.py, OpenVoiceOS/ovos-core:ovos_core/__main__.py, OpenVoiceOS/ovos-core:ovos_core/_metrics.py, OpenVoiceOS/ovos-skill-boot-finished:__init__.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skill_launcher.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/observability.md
see: production-operations.md
-->

!!! abstract "In a nutshell"
    OVOS has no built-in dashboard. Day-to-day debugging leans on a
    live bus monitor and logs, and fleet-wide alerting is something you build yourself on top
    of the [readiness probe](production-operations.md#knowing-when-the-assistant-is-actually-ready).

## Observability: what exists and what doesn't

!!! warning "Alpha channel only"
    [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) 3.7.5a4 and later has a Prometheus
    metrics endpoint that is off by default. A stable release does not have it. Install the release
    that has it with `pip install -U --pre -U ovos-core`. Set these environment variables for the
    service:

    ```text
    OVOS_METRICS_ENABLED=true
    OVOS_METRICS_HOST=127.0.0.1
    OVOS_METRICS_PORT=9474
    ```

    Scrape `GET /metrics`. It gives latency histograms for the stages of utterance processing and
    intent matching. `ovos-core` records no error counters. `ovos-core` and `ovos-intent-service`
    each start the endpoint for their own process. The audio and listener services do not.

    The endpoint has no authentication. Do not bind it to `0.0.0.0` on a network that you do not
    trust. A scrape from another machine needs an authenticating reverse proxy, or another
    `OVOS_METRICS_HOST` with a firewall rule that limits access. To see latency across a fleet,
    scrape each device with Prometheus. The metric names and example queries are in
    [Performance metrics](https://github.com/OpenVoiceOS/ovos-core/blob/dev/docs/performance-metrics.md).

Intent-data upload is **opt-in**. `ovos-core` sends intent data only to the URLs in the
`open_data.intent_urls` list in `mycroft.conf`, which is empty by default. `ovos-installer` adds a
URL to that list if you accept its usage telemetry prompt (see
[Privacy & Security](privacy-security.md)). To run your own
collector, see [`ovos-opendata-server`](https://github.com/OpenVoiceOS/ovos-opendata-server).

For day-to-day, per-device debugging, use:

- **[`ovos-busmon`](https://github.com/OpenVoiceOS/ovos-busmon)**
  ([install and use](troubleshooting-bus.md)): a browser-based web UI (FastAPI + Server-Sent Events)
  that streams the live message traffic on a device's bus in real time. The fastest way to see
  whether wake word → STT → intent → TTS is actually firing.
- **[`ovos-logs`](cli-tools.md#reading-the-logs-ovos-logs)**, from
  [`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils), for historical logs (see
  [Production Operations: log locations](production-operations.md#log-locations-and-shipping-them-out)).
- The [readiness probe](production-operations.md#knowing-when-the-assistant-is-actually-ready) as a
  synthetic check that runs on the device on a schedule (a `systemd` timer, `cron`, or a local
  monitoring agent). The messagebus has no authentication. It listens on `127.0.0.1` only by
  default, but a `containers` install of `ovos-installer` binds it to `0.0.0.0` (see
  [Privacy & Security](privacy-security.md)). Do not open it to the network for a remote probe
  (see [Production Hardening](production-hardening.md)).

OVOS has no built-in metric for error rates. If you need error rates across a fleet, build them
from the logs or the bus messages.

### Building fleet-wide alerting yourself

For readiness alerts, run the
[readiness probe](production-operations.md#knowing-when-the-assistant-is-actually-ready) on each
device on a schedule. Report each failure to the system that already pages you. A `systemd` timer
that runs the probe script from
[Production Operations](production-operations.md#knowing-when-the-assistant-is-actually-ready) is
enough to get started.

!!! warning "Turn off the ready sound and dialog first"
    Each successful probe makes
    [`ovos-skill-boot-finished`](https://github.com/OpenVoiceOS/ovos-skill-boot-finished) emit
    `mycroft.ready`. With its default settings, the device then plays a sound and speaks a ready
    message on each timer run. Set these two keys in
    `~/.config/mycroft/skills/ovos-skill-boot-finished.openvoiceos/settings.json`:

    ```json
    {
      "speak_ready": false,
      "ready_sound": false
    }
    ```

    A skill that runs in its own `ovos-skill-launcher` process also reloads on each
    `mycroft.ready`. To prevent this, probe `mycroft.skills.is_ready` instead. That probe checks
    only `ovos-core` (see
    [Production Operations](production-operations.md#knowing-when-the-assistant-is-actually-ready)).

```ini title="~/.config/systemd/user/ovos-alert.service"
[Unit]
Description=Check OVOS readiness and alert on failure

[Service]
Type=oneshot
ExecStart=/bin/sh -c '/usr/local/bin/ovos-ready-probe || /usr/local/bin/notify-monitoring-agent "ovos not ready"'
```

```ini title="~/.config/systemd/user/ovos-alert.timer"
[Unit]
Description=Run the OVOS readiness check every 5 minutes

[Timer]
OnBootSec=5min
OnUnitActiveSec=5min

[Install]
WantedBy=timers.target
```

```bash
systemctl --user enable --now ovos-alert.timer
```

`notify-monitoring-agent` above is a stand-in for whatever already collects failures on your
fleet: your monitoring agent's CLI, an email, or a webhook. The same pattern works as a plain
`cron` entry
(`*/5 * * * * /usr/local/bin/ovos-ready-probe || /usr/local/bin/notify-monitoring-agent ...`) on a
system without `systemd --user` timers.

A timer on the device cannot report that the device is off. To cover that case, use a
dead-man's switch (Healthchecks.io or Cronitor, for example). Send it a ping when the probe
succeeds. The service alerts you when the pings stop:

```ini
ExecStart=/bin/sh -c '/usr/local/bin/ovos-ready-probe && curl -fsS -m 10 https://example.invalid/your-ping-url'
```

This is something you build, not something OVOS ships.
But it is the whole shape of a working readiness alert: schedule the probe, act on its exit code.

---
**Read next:** [Privacy & Security](privacy-security.md)
**Related:** [Production Operations](production-operations.md) · [Production Hardening](production-hardening.md) · [Watching the Bus: ovos-busmon](troubleshooting-bus.md) · [Command-line Tools](cli-tools.md) · [Ecosystem Index](ecosystem-index.md)
