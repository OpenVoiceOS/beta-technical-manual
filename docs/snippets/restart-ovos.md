!!! tip "How to restart your assistant"
    OVOS is not one program — it's several separate services (the listener, ovos-core,
    ovos-audio, the messagebus, and more) that need to pick up a config change together. How you
    restart them depends on how OVOS was installed:

    - **Linux systemd install** ([`ovos-installer`](ovos-installer.md)
        ([GitHub](https://github.com/OpenVoiceOS/ovos-installer)) with the `virtualenv` method, or a
        [RaspOVOS image](install-raspovos.md) ([GitHub](https://github.com/OpenVoiceOS/raspOVOS))):
        restart the whole stack with one command —
        ```bash
        systemctl --user restart ovos.service
        ```
        An `ovos-installer` install with Raspberry Pi tuning puts the units in system scope. There,
        use `sudo systemctl restart ovos.service`. In each single-service command below, also replace
        `systemctl --user` with `sudo systemctl`.

        `ovos.service` is a oneshot meta unit. Services such as `ovos-messagebus.service`,
        `ovos-listener.service`, `ovos-audio.service`, `ovos-core.service` (`ovos-skills.service` on
        RaspOVOS), `ovos-phal.service` and, if installed, `ovos-gui.service` declare
        `PartOf=ovos.service`. A restart of `ovos.service` thus restarts them too. To restart one
        service, name it. For example, after a wake-word change, restart only the listener with
        `systemctl --user restart ovos-listener.service`. To write such units yourself, see
        [Running OVOS in Production](production-operations.md).

        A restart of `ovos.service` does not restart the root PHAL service, which is a system unit.
        Where it is installed, run `sudo systemctl restart ovos-phal-admin.service`
        (`ovos-admin-phal.service` on RaspOVOS).

        A [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellite install has
        no `ovos.service`. Restart `hivemind-satellite.service` instead, in the same scope.
    - **macOS** ([`ovos-installer`](ovos-installer.md)): the installer uses launchd, not systemd, and
        adds an `ovos` command for zsh. Open a new terminal. Then run `ovos restart ovos` for all user
        services, or `ovos restart ovos-listener` for one service.
    - **[Docker/container install](docker-deployment.md)**
        ([`ovos-docker`](https://github.com/OpenVoiceOS/ovos-docker)): restart a container by name
        (`docker ps` lists the names), for example
        ```bash
        docker restart ovos_listener
        ```
        With Podman, use `podman ps` and `podman restart`. With Compose, give the project name (`-p`)
        and the compose files (`-f`) that started the stack:
        ```bash
        docker compose -p <project> -f <compose-file> restart <service-name>
        ```
        Omit the service name to restart every service in those files. `ovos-installer` uses the
        project name `ovos` (`hivemind` for a satellite). It puts the compose files in
        `/tmp/ovos-docker/compose` (`/tmp/hivemind-docker/compose` for a satellite).
    - **Manual/development run**: stop (Ctrl-C) and start again the process that reads the changed
        setting. `ovos-dinkum-listener` handles the microphone, wake word and STT. `ovos-audio`
        handles TTS and audio output. `ovos-core` handles skills and intents. `ovos_PHAL` runs the
        hardware plugins. If you are not sure, restart all of them.
