# Project Timeline & History
<!-- agent-hint
covers: the history of OpenVoiceOS and of the projects it comes from
source: OpenVoiceOS/ovos-blogs:_posts/2023-02-15-a-brief-history-of-open-voice-os.md, OpenVoiceOS/ovos-test-harness:README.md, OpenVoiceOS/ovos-spec-tools:pyproject.toml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: reference-overview.md
-->

> Entries marked `???` (or with a partial year like `202?`) have dates that could not be confirmed from a public source; they are left explicit rather than guessed.

!!! abstract "In a nutshell"
    OVOS did not appear out of nowhere; it grew out of an earlier voice assistant called Mycroft, and other projects branched off along the way. The family tree below shows where everything came from and how the pieces relate. It is background reading for anyone curious about the project's history. See the [Glossary](glossary.md).

## Family Tree

![Fork tree from mycroft-core: one line goes through mycroft-lib to ovos-core (marked "you are here"), a separate mycroft-dinkum branch that was abandoned, and a neon-core branch that was recreated on mycroft-lib before later moving to ovos-core](https://github.com/OpenVoiceOS/ovos-technical-manual/assets/33701864/95db65ea-0aff-49f3-bd80-85919a3356e5)

- mycroft-core created
- neon-core forked from mycroft-core
- chatterbox forked from mycroft-core  (closed source)
- mycroft-lib forked from mycroft-core to become a library, it is only a properly packaged mycroft-core
- chatterbox rewritten to use mycroft-lib internally, which ends its hard fork
- neon-core rewritten to use mycroft-lib internally, which ends its hard fork
- mycroft-lib renamed to HolmesIV to avoid trademark issues
- HolmesV created to use HolmesIV internally, HolmesV gets features and HolmesIV bug fixes only
- chatterbox updated to HolmesV
- neon-core updated to HolmesV
- HolmesIV+HolmesV abandoned, chatterbox focus on closed source product
- [ovos-core](core.md) ([repository](https://github.com/OpenVoiceOS/ovos-core)) forked from HolmesV
- neon-core updated to ovos-core
- mycroft-dinkum forked from mycroft-core

## Events timeline

### 2015

- Aug 2015 - [MycroftAI kickstarter](https://www.kickstarter.com/projects/aiforeveryone/mycroft-an-open-source-artificial-intelligence-for) launch

### 2016

- Feb 2016 - MycroftAI [Mimic](https://github.com/MycroftAI/mimic1) [TTS](tts-plugins.md) released
- May 2016 - [mycroft-core](https://github.com/MycroftAI/mycroft-core) repositories made public under GPL
- Jun 2016 - @Aix releases [MycroftAI gnome shell](https://extensions.gnome.org/extension/1197/mycroft-assistant/) extension
- Jun 2016 - @Aix becomes a contributor on the desktop-integration team
- Aug 2016 - Steve Penrod becomes MycroftAI CTO
- ??? 2016 - NeonGecko begins working with Mycroft AI

### 2017

- Jan 2017 - @Aix releases [MycroftAI plasmoid](https://invent.kde.org/utilities/mycroft-plasmoid) for KDE Plasma desktop
- Mar 2017 - @Aix incubates Mycroft plasmoid project under KDE
- Apr 2017 - @JarbasAI forks `mycroft-core` as `jarbas-core`
- May 2017 - @JarbasAI becomes a `mycroft-core` contributor
- Aug 2017 - MycroftAI starts supporting KDE plasmoid project and installers
- Sep 2017 - MycroftAI Mark 1 released / mycroft kickstarter campaign fulfilled
- Sep 2017 - @Aix joins Blue Systems to work on MycroftAI and Plasma integration projects
- Sep 2017 - `jarbas-core` tacotron TTS integration added
- Oct 2017 - `mycroft-core` relicensed as Apache 2.0
- Nov 2017 - @Aix becomes a `mycroft-core` contributor
- Dec 2017 - `jarbas-core` abandoned
- ??? 2017 - Neon AI forks `mycroft-core` as `neon-core` to remove dependency on MycroftAI servers and work on other features

### 2018

- Jan 2018 - [personal-backend](https://github.com/OpenVoiceOS/ovos-personal-backend) repository created, reverse engineered MycroftAI backend by @JarbasAI, licensed as Apache 2.0
- Jan 2018 - MycroftAI [mark 2 kickstarter](https://www.kickstarter.com/projects/aiforeveryone/mycroft-mark-ii-the-open-voice-assistant) launch
- Jul 2018 - personal-backend added to MycroftAI Roadmap
- Aug 2018 - MycroftAI Mimic2 TTS based on tacotron released
- Oct 2018 - @j1nx creates ["MycroftOS"](https://community.openconversational.ai/t/openvoiceos-a-bare-minimal-production-type-of-os-based-on-buildroot/4708), the first version of what will eventually become the OpenVoiceOS smart speaker
- Nov 2018 - [Mycroft-GUI](https://github.com/MycroftAI/mycroft-gui) was created by collaboration between MycroftAI, Blue Systems based on KDE frameworks, maintained by @Aix

### 2019

- Jan 2019 - @JarbasAI [personal-backend](https://github.com/MycroftAI/personal-backend/tree/31ee96a8189d96f8102276bf4b9073811ee9a9b2) implementation adopted by MycroftAI
- Mar 2019 - MycroftAI mark 2 completely redesigned and based on different hardware
- Apr 2019 - Steve Penrod and @JarbasAI create [lingua-franca](https://github.com/MycroftAI/lingua-franca/tree/130c77026e22d9afb1d4d3a383a743483ea007d8) under MycroftAI with @JarbasAI as maintainer
- Apr 2019 - [Chatterbox kickstarter](https://www.kickstarter.com/projects/hellochatterbox/chatterbox-the-smart-speaker-that-kids-build-and-p) launched by @JarbasAI
- Jul 2019 - steve penrod leaves MycroftAI
- Sep 2019 - [Mycroft on Plasma Automobile Demo](https://conf.kde.org/en/akademy2019/public/events/141.html) at Akademy 2019 by @aix
- Oct 2019 - Official MycroftAI backend open sourced, licensed as AGPL
- Dec 2019 - @Chance joins `lingua-franca` as a maintainer
- Dec 2019 - Chatterbox released (closed source) / kickstarter campaign fulfilled
- Dec 2019 - MycroftAI starts to work on Kivy based UI
- ??? 2019 - @JarbasAI partners with NeonAI to maintain `neon-core`

### 2020

- Feb 2020 - [skill-ovos-common-play](https://github.com/OpenVoiceOS/skill-ovos-common-play) forked from Mycroft
- Mar 2020 - MycroftAI abandons [personal-backend](https://github.com/MycroftAI/personal-backend)
- Mar 2020 - Michael Lewis becomes MycroftAI CEO
- May 2020 - @JarbasAI and @AIX partner up to create a [VOIP skill](https://github.com/JarbasSkills/skill-voip)
- Sep 2020 - Community takes stand against reimplementation of GUI using Kivy
- Oct 2020 - Kivy has been dropped in support for QT Mycroft-GUI
- Oct 2020 - @JarbasAI, @AIX and @j1nx form OpenVoiceOS community project around `mycroft-core`
- Oct 2020 - MycroftOS renamed to OpenVoiceOS - Mycroft Edition due to trademark issues
- Nov 2020 - @Jarbas gives a talk about [translating mycroft](https://web.archive.org/web/2021/https://collectivat.cat/blog/2020-11-06-jornades-de-tecnologies-lliures-de-la-parla/) for collectivat Jornades de tecnologies lingüístiques lliures en català
- Dec 2020 - [ovos-ww-plugin-snowboy](https://github.com/OpenVoiceOS/ovos-ww-plugin-snowboy) released
- Dec 2020 - [ovos-stt-plugin-vosk](https://github.com/OpenVoiceOS/ovos-stt-plugin-vosk) released
- Dec 2020 - [ovos-stt-plugin-chromium](https://github.com/OpenVoiceOS/ovos-stt-plugin-chromium) released
- ??? 2020 - MycroftAI starts neglecting community contributions
- ??? 2020 - Chatterbox forks `mycroft-core` as `mycroft-lib` (open source)
- ??? 2020 - `mycroft-lib` reorganizes `mycroft` imports cleanly separating each service
- ??? 2020 - Chatterbox (closed source) recreated on top of `mycroft-lib`
- ??? 2020 - `neon-core` recreated on top of `mycroft-lib`
- ??? 2020 - @JarbasAI leaves `lingua-franca`
- ??? 2020 - @Chance joins OpenVoiceOS

### 2021

- Jan 2021 - [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) released
- Jan 2021 - [personal-backend](https://github.com/OpenVoiceOS/ovos-personal-backend) adopted by OpenVoiceOS, original repo unarchived and ownership transferred
- Jan 2021 - [Mycroft embedded shell](https://github.com/notmart/mycroft-embedded-shell) adopted by OpenVoiceOS and renamed to [ovos-shell](https://github.com/OpenVoiceOS/ovos-shell)
- Jan 2021 - [skill-ovos-setup](https://github.com/OpenVoiceOS/skill-ovos-setup) forked from Mycroft to replace pairing
- Jan 2021 - [ovos-skill-manager](https://github.com/OpenVoiceOS/ovos_skill_manager) released to support more skill Marketplaces
- Jan 2021 - [skill-ovos-homescreen](https://github.com/OpenVoiceOS/skill-ovos-homescreen) forked from Mycroft
- Feb 2021 - [skill-ovos-stop](https://github.com/OpenVoiceOS/skill-ovos-stop) forked from Mycroft
- Mar 2021 - MycroftAI mark 2 dev kits start shipping
- Apr 2021 - OpenVoiceOS adopts `mycroft-lib` instead of `mycroft-core`
- Apr 2021 - [ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop) released, bringing OVOS features to individual skills
- May 2021 - chatterbox forks `lingua-franca` as `lingua-nostra`
- May 2021 - OpenVoiceOS deprecates `mycroft-lib` and adopts `HolmesIV`
- Jun 2021 - [ovos-tts-plugin-espeakNG](https://github.com/OpenVoiceOS/ovos-tts-plugin-espeakNG) released
- Jun 2021 - [ovos-tts-plugin-mimic](https://github.com/OpenVoiceOS/ovos-tts-plugin-mimic) released
- Jun 2021 - [ovos-tts-plugin-mimic2](https://github.com/OpenVoiceOS/ovos-tts-plugin-mimic2) released
- Jun 2021 - [ovos-tts-plugin-pico](https://github.com/OpenVoiceOS/ovos-tts-plugin-pico) released
- Jun 2021 - [ovos-ww-plugin-pocketsphinx](https://github.com/OpenVoiceOS/ovos-ww-plugin-pocketsphinx) released
- Jun 2021 - [ovos-ww-plugin-precise](https://github.com/OpenVoiceOS/ovos-ww-plugin-precise) released
- Jun 2021 - [VocalFusionDriver](https://github.com/OpenVoiceOS/VocalFusionDriver) released by OVOS to support the mk2
- Jun 2021 - [skill-ovos-weather](https://github.com/OpenVoiceOS/skill-ovos-weather) forked from Mycroft
- Aug 2021 - [ovos-tts-plugin-google-tx](https://github.com/OpenVoiceOS/ovos-tts-plugin-google-tx) released
- Aug 2021 - [ovos-ww-plugin-vosk](https://github.com/OpenVoiceOS/ovos-ww-plugin-vosk) released
- Aug 2021 - [precise-lite](https://github.com/OpenVoiceOS/precise-lite) forked from Mycroft, adding tflite support
- Aug 2021 - [ovos-ww-plugin-precise-lite](https://github.com/OpenVoiceOS/ovos-ww-plugin-precise-lite) released
- Aug 2021 - [precise-lite-models](https://github.com/OpenVoiceOS/precise-lite-models) start being shared
- Aug 2021 - [skill-ovos-volume](https://github.com/OpenVoiceOS/skill-ovos-volume) released
- Sep 2021 - [ovos-tts-plugin-SAM](https://github.com/OpenVoiceOS/ovos-tts-plugin-SAM) released
- Sep 2021 - backend made optional in `HolmesIV`
- Sep 2021 - msm made optional in `HolmesIV`
- Sep 2021 - [skill-ovos-qml-camera](https://github.com/OpenVoiceOS/skill-ovos-qml-camera) forked from Mycroft
- Sep 2021 - [skill-ovos-naptime](https://github.com/OpenVoiceOS/skill-ovos-naptime) forked from Mycroft
- Sep 2021 - [skill-ovos-common-query](https://github.com/OpenVoiceOS/skill-ovos-common-query) forked from Mycroft
- Oct 2021 - "instant_listen" introduced in `HolmesV`
- Oct 2021 - `HolmesIV` abandoned by chatterbox
- Oct 2021 - `lingua-nostra` abandoned by chatterbox
- Oct 2021 - OpenVoiceOS forks `HolmesV` as `ovos-core`
- Oct 2021 - `ovos-core` becomes XDG compliant
- Oct 2021 - `neon-core` deprecates `HolmesV` and adopts `ovos-core`
- Oct 2021 - [skill-ovos-common-play](https://github.com/OpenVoiceOS/skill-ovos-common-play) deprecated in favor of [OCP](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin)
- Oct 2021 - [ovos-utils](https://github.com/OpenVoiceOS/ovos-utils) transferred from @Jarbasai to OVOS and renamed from `jarbas-utils`
- Oct 2021 - `ovos-core` version **0.0.1** released
- Nov 2021 - [skill-ovos-timer](https://github.com/OpenVoiceOS/skill-ovos-timer) forked from Mycroft
- Nov 2021 - @JarbasAI leaves chatterbox
- Nov 2021 - [ovos-utils](https://github.com/OpenVoiceOS/ovos-utils) adopted in `ovos-core`
- Nov 2021 - [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) adopted in `ovos-core`
- Nov 2021 - multiple wake-words support added
- Nov 2021 - installable skills (setup.py) support added
- Nov 2021 - [ovos-PHAL](https://github.com/OpenVoiceOS/ovos-PHAL) released (mycroft compatible)
- Nov 2021 - [skill-ovos-hello-world](https://github.com/OpenVoiceOS/skill-ovos-hello-world) forked from Mycroft
- Nov 2021 - [ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1) released
- Dec 2021 - [skill-ovos-fallback-unknown](https://github.com/OpenVoiceOS/skill-ovos-fallback-unknown) forked from Mycroft
- Dec 2021 - [skill-ovos-application-launcher](https://github.com/OpenVoiceOS/skill-ovos-application-launcher) released
- ??? 202? - `mycroft-lib` renamed to [HolmesIV](https://github.com/HelloChatterbox/HolmesIV) to avoid trademark issues
- ??? 2021 - @Chance leaves `lingua-franca`
- ??? - @NeonDaniel joins OpenVoiceOS
- ??? 2021 - NeonAI adopts [ovos-shell](https://github.com/OpenVoiceOS/ovos-shell)

### 2022

- Jan 2022 - OpenVoiceOS forks [lingua-franca](https://github.com/OpenVoiceOS/ovos-lingua-franca)
- Feb 2022 - [OCP](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin) released as an audio plugin (mycroft compatible)
- Feb 2022 - [PHAL](phal.md) replaces `mycroft.client.enclosure` in `ovos-core`
- Mar 2022 - [skill-ovos-date-time](https://github.com/OpenVoiceOS/skill-ovos-date-time) forked from Mycroft
- Mar 2022 - Fallback [STT](stt-plugins.md) support added
- Mar 2022 - [VAD](vad-plugins.md) plugins support added
- Mar 2022 - [ovos-vad-plugin-webrtcvad](https://github.com/OpenVoiceOS/ovos-vad-plugin-webrtcvad) released
- Mar 2022 - [ovos-vad-plugin-silero](https://github.com/OpenVoiceOS/ovos-vad-plugin-silero) released
- Mar 2022 - [OCP](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin/) adopted in `ovos-core` as default media handler
- Mar 2022 - [ovos-PHAL-plugin-mk2](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk2) released
- Mar 2022 - [ovos-PHAL-plugin-respeaker-2mic](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-respeaker-2mic) released
- Mar 2022 - [ovos-PHAL-plugin-respeaker-4mic](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-respeaker-4mic) released
- Apr 2022 - [ovos-stt-http-server](https://github.com/OpenVoiceOS/ovos-stt-http-server) released
- Apr 2022 - [ovos-stt-plugin-server](https://github.com/OpenVoiceOS/ovos-stt-plugin-server) released
- May 2022 - [ovos-tts-plugin-beepspeak](https://github.com/OpenVoiceOS/ovos-tts-plugin-beepspeak) forked from chatterbox
- May 2022 - [ovos-tts-plugin-marytts](https://github.com/OpenVoiceOS/ovos-tts-plugin-marytts) released
- May 2022 - [ovos-tts-plugin-polly](https://github.com/OpenVoiceOS/ovos-tts-plugin-polly) forked from chatterbox
- May 2022 - [ovos-translate-server](https://github.com/OpenVoiceOS/ovos-translate-server) released
- May 2022 - `ovos-core` version **0.0.3** released
- May 2022 - MycroftAI founders resign
- May 2022 - [ovos-docker](https://github.com/openvoiceos/ovos-docker) repository created; maintained by community member @goldyfruit
- Jun 2022 - [ovos-config](https://github.com/OpenVoiceOS/ovos-config) adopted in `ovos-core`
- Jun 2022 - [skill-ovos-alarm](https://github.com/OpenVoiceOS/skill-ovos-alarm) forked from Mycroft
- Jun 2022 - Plasma Bigscreen [drops mycroft-core in favor of ovos-core](https://gitlab.manjaro.org/packages/kde-unstable/bigscreen/mycroft-bigscreen/-/commit/4fd27e3ea165c2b1d39ee354a9faaa40fad1435d) version **0.0.4** (alpha)
- Jun 2022 - MycroftAI [Mimic3](https://github.com/MycroftAI/mimic3) TTS released, AGPL licensed
- Jul 2022 - MycroftAI starts work on [mycroft-dinkum](https://github.com/MycroftAI/mycroft-dinkum) behind the scenes, a replacement/rewrite of mycroft-core
- Jul 2022 - [ovos-tts-plugin-mimic3](https://github.com/OpenVoiceOS/ovos-tts-plugin-mimic3) forked from Mycroft
- Jul 2022 - [skill-homescreen-lite](https://github.com/OpenVoiceOS/skill-homescreen-lite) released
- Aug 2022 - [padacioso](https://github.com/OpenVoiceOS/padacioso) transferred from @JarbasAi to OVOS
- Aug 2022 - adopt `padacioso` as an optional `padatious` alternative to avoid libfann (LGPL)
- Aug 2022 - `ovos-core` version **0.0.4** released
- Aug 2022 - Introduction of **continuous_listening** and **hybrid_listening** support, allowing for more natural and flexible voice interactions.
- Sep 2022 - MycroftAI Mark 2 starts shipping
- Sep 2022 - [skill-ovos-news](https://github.com/OpenVoiceOS/skill-ovos-news) transferred from @JarbasAl to OVOS
- Oct 2022 - [ovos-backend-manager](https://github.com/OpenVoiceOS/ovos-backend-manager) UI  released
- Oct 2022 - [ovos-stt-plugin-whispercpp](https://github.com/OpenVoiceOS/ovos-stt-plugin-whispercpp) released
- Oct 2022 - `ask_yesno` parser added
- Oct 2022 - [ovos-backend-client](https://github.com/OpenVoiceOS/ovos-backend-client) adopted by `ovos-core`, selectable backend support added (offline, personal, selene)
- Oct 2022 - [ovos-tts-plugin-mimic3-server](https://github.com/OpenVoiceOS/ovos-tts-plugin-mimic3-server) released
- Oct 2022 - [mycroft.blue-systems.com](http://mycroft.blue-systems.com) mimic 3 public server added
- Oct 2022 - mimic3.ziggyai.online (dead) mimic 3 public server added
- Oct 2022 - @aix talks about [OVOS in KDE Akademy](https://www.youtube.com/watch?v=hCwdtZu7WqA)
- Oct 2022 - [skill-ovos-soundcloud](https://github.com/OpenVoiceOS/skill-ovos-soundcloud) transferred from @JarbasAl to OVOS
- Oct 2022 - [skill-ovos-youtube](https://github.com/OpenVoiceOS/skill-ovos-youtube) transferred from @JarbasAl to OVOS
- Nov 2022 - `ovos-core` version **0.0.5** released
- Nov 2022 - MycroftAI staff lay off, only a skeleton crew remaining
- Nov 2022 - [ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client) forked from Mycroft
- Nov 2022 - tts.smartgic.io/mimic3 (dead) public Mimic3 server added
- Dec 2022 - [Home Assistant PHAL](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-homeassistant) plugin initial release by @AIX , exposes HA devices to the messagebus
- Dec 2022 - [skill-ovos-youtube-music](https://github.com/OpenVoiceOS/skill-ovos-youtube-music) transferred from @JarbasAl to OVOS
- Dec 2022 - [skill-ovos-bandcamp](https://github.com/OpenVoiceOS/skill-ovos-bandcamp) transferred from @JarbasAl to OVOS
- ??? 2022 - OpenVoiceOS starts development in the open via [matrix chat](https://matrix.to/#/!XFpdtmgyCoPDxOMPpH:matrix.org?via=matrix.org)
- ??? 2022 - OpenVoiceOS starts releasing buildroot images for rpi4 and Mark 2
- ??? 2022 - OpenVoiceOS starts releasing manjaro images for rpi4 and Mark 2
- ??? 2022 - [mycroft-dinkum](https://github.com/MycroftAI/mycroft-dinkum) source code made public, Apache2 licensed
- ??? 2022 - Extremely negative feedback from developer community, several key members announce no intention to support mycroft-dinkum
- ??? 2022 - NeonAI starts releasing NeonOS images for the Mark 2

### 2023

- Jan 2023 - `ovos-core` version **0.0.6** released
- Jan 2023 - negative user feedback from the community for Mark 2, lots of bugs and missing features
- Jan 2023 - "fallback" wake-word support added to `ovos-plugin-manager`
- Jan 2023 - [ChatGPT skill](https://github.com/OpenVoiceOS/skill-ovos-fallback-chatgpt/) released
- Feb 2023 - `ovos-config` cli tool by community member @sgee released
- Feb 2023 - [ovos-solver-plugin-aiml](https://github.com/OpenVoiceOS/ovos-solver-plugin-aiml) released
- Feb 2023 - [ovos-solver-plugin-rivescript](https://github.com/OpenVoiceOS/ovos-solver-plugin-rivescript) released
- Feb 2023 - [skill-ovos-somafm](https://github.com/OpenVoiceOS/skill-ovos-somafm) transferred from @JarbasAl to OVOS
- Feb 2023 - [ovos-skill-alerts](https://github.com/OpenVoiceOS/ovos-skill-alerts) forked from Neon, maintained by community member @sgee
- Mar 2023 - Mimic3 TTS public servers become default OVOS voice (alan pope)
- Mar 2023 - `ovos-core` version **0.0.7** released
- Mar 2023 - [Fundraiser to form OpenVoiceOS](https://www.gofundme.com/f/openvoiceos) V.z.w. (Dutch: "Vereniging zonder winstoogmerk") completed in a couple days
- Mar 2023 - First stretch goal of [fundraiser](https://www.gofundme.com/f/openvoiceos) reached and second stretch goal announced
- Mar 2023 - [raspbian-ovos](https://github.com/OpenVoiceOS/raspbian-ovos) images start being released, maintained by community member @builderjer
- Mar 2023 - [community docs](https://github.com/OVOSHatchery/community-docs) start being maintained by community members
- Mar 2023 - [ovos-ww-plugin-openWakeWord](https://github.com/OpenVoiceOS/ovos-ww-plugin-openWakeWord) released, maintained by author @dscripka
- Mar 2023 - [skill-ovos-icanhazdadjokes](https://github.com/OpenVoiceOS/skill-ovos-icanhazdadjokes) transferred from @JarbasAl to OVOS
- Apr 2023 - `ovos-core` splits [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio), [`ovos-listener`](https://github.com/OpenVoiceOS/ovos-listener), [`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui) and [`ovos-messagebus`](https://github.com/OpenVoiceOS/ovos-messagebus) into their own packages
- Apr 2023 - [@Aix leaves](https://community.mycroft.ai/t/aix-signing-off/13583) OpenVoiceOS
- Apr 2023 - OpenVoiceOS stops releasing manjaro based images
- Apr 2023 - [ovos-stt-plugin-fasterwhisper](https://github.com/OpenVoiceOS/ovos-stt-plugin-fasterwhisper) released
- Apr 2023 - [ovos-tts-plugin-piper](https://github.com/OpenVoiceOS/ovos-tts-plugin-piper) released
- Apr 2023 - [precise-lite-trainer](https://github.com/OpenVoiceOS/precise-lite-trainer) released
- Apr 2023 - [ovos-vad-plugin-precise](https://github.com/OpenVoiceOS/ovos-vad-plugin-precise) released
- Apr 2023 - [ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener) released
- Apr 2023 - [ovos-translate-plugin-deepl](https://github.com/OpenVoiceOS/ovos-translate-plugin-deepl) released, maintained by community member @sgee
- Apr 2023 - [mycroft-classic-listener](https://github.com/OpenVoiceOS/mycroft-classic-listener) released, to preserve original mark 1 listener
- Apr 2023 - [skill-ovos-tunein](https://github.com/OpenVoiceOS/skill-ovos-tunein)  transferred from @JarbasAl to OVOS, maintained by community member @sgee
- Apr 2023 - [jurebes](https://github.com/OpenVoiceOS/jurebes) intent parser released
- May 2023 - [skill-ovos-local-media](https://github.com/OpenVoiceOS/skill-ovos-local-media) released
- May 2023 - `mycroft` import deprecated in favor of `ovos_core` module for skills service
- May 2023 - stt.openvoiceos.org (dead) moves to whisper (small, cpu only)
- May 2023 - OpenVoiceOS TTS/STT [status page](http://openvoiceos.github.io/status/) released, maintained by community member @goldyfruit
- May 2023 - First successful run of OpenVoiceOS on Mac OS using containers with [ovos-docker](https://github.com/openvoiceos/ovos-docker)
- May 2023 - [ovos-docker-stt](https://github.com/openvoiceos/ovos-docker-stt) STT containers released, maintained by community member @goldyfruit
- May 2023 - [ovos-microphone-plugin-sounddevice](https://github.com/openvoiceos/ovos-microphone-plugin-sounddevice) released, which provides native Mac OS support, maintained by community member @goldyfruit
- May 2023 - [ovos-persona](https://github.com/OpenVoiceOS/ovos-persona) alpha release
- May 2023 - [ovos-audio-transformer-plugin-speechbrain-langdetect](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-speechbrain-langdetect) released
- May 2023 - [ovos-skill-easter-eggs](https://github.com/OpenVoiceOS/ovos-skill-easter-eggs) transferred from @JarbasAl to OVOS, maintained by community member @mikejgray
- May 2023 - [skill-ovos-dismissal](https://github.com/OpenVoiceOS/skill-ovos-dismissal) transferred from @ChanceNCounter to OVOS
- May 2023 - [skill-ovos-dictation](https://github.com/OpenVoiceOS/skill-ovos-dictation) transferred from @JarbasAl to OVOS
- Jun 2023 - Home Assistant plugin starts being maintained by community member @mikejgray
- Jun 2023 - [quebra_frases](https://github.com/OpenVoiceOS/quebra_frases) transferred from @JarbasAl to OVOS
- Jun 2023 - [ovos-translate-plugin-nllb](https://github.com/OpenVoiceOS/ovos-translate-plugin-nllb) released
- Jun 2023 - fasterwhisper.ziggyai.online (dead) public STT server added (large, GPU)
- Jun 2023 - [Home Assistant Notify](https://blog.graywind.org/posts/ovos-homeassistant-notify-integration/) integration released by community member @mikejgray
- Jun 2023 - First (and second!) successful run of OpenVoiceOS on Windows, using WSL2 and [ovos-docker](https://github.com/openvoiceos/ovos-docker)
- Jun 2023 - [ovos-docker-tts](https://github.com/OpenVoiceOS/ovos-docker-tts) TTS containers released, maintained by community member @goldyfruit
- Jun 2023 - [ovos-tts-plugin-azure](https://github.com/OpenVoiceOS/ovos-tts-plugin-azure) released
- Jun 2023 - [ovos-utterance-corrections-plugin](https://github.com/OpenVoiceOS/ovos-utterance-corrections-plugin) released
- Jul 2023 - [mycroft-gui-qt6](https://github.com/OpenVoiceOS/mycroft-gui-qt6) forked from mycroft-gui at last commit supporting QT6 before license change to GPL (reverted shortly after)
- Jul 2023 - [mycroft-gui-qt5](https://github.com/OpenVoiceOS/mycroft-gui-qt5) forked from mycroft-gui at last commit supporting QT5
- Jul 2023 - pipertts.ziggyai.online (dead) public TTS server added
- Jul 2023 - [tts.smartgic.io/piper](https://tts.smartgic.io/piper) public TTS server added
- Jul 2023 - piper TTS public servers become default OVOS voice (alan pope)
- Jul 2023 - [skill-ovos-spotify](https://github.com/OpenVoiceOS/skill-ovos-spotify) port of the mycroft-spotify skill by community member and original author @forslund
- Aug 2023 - [ovos-translate-server-plugin](https://github.com/OpenVoiceOS/ovos-translate-server-plugin) released
- Aug 2023 - [ovos-docker-tx](https://github.com/OpenVoiceOS/ovos-docker-tx) translation containers released, maintained by community member @goldyfruit
- Aug 2023 - nllb.openvoiceos.org (dead) public translation server added
- Aug 2023 - [translator.smartgic.io/nllb](https://translator.smartgic.io/nllb) public translation server added
- Aug 2023 - adopt NLLB public servers as default translation plugin
- Aug 2023 - [skill-ovos-wolfie](https://github.com/OpenVoiceOS/skill-ovos-wolfie) transferred from @JarbasAl to OVOS
- Aug 2023 - [skill-ovos-ddg](https://github.com/OpenVoiceOS/skill-ovos-ddg) transferred from @JarbasAl to OVOS
- Aug 2023 - [skill-ovos-wikipedia](https://github.com/OpenVoiceOS/skill-ovos-wikipedia) transferred from @JarbasAl to OVOS
- Aug 2023 - [ovos-stt-azure-plugin](https://github.com/OpenVoiceOS/ovos-stt-azure-plugin) released
- Sep 2023 - [skill-ovos-parrot](https://github.com/OpenVoiceOS/skill-ovos-parrot) transferred from @JarbasAl to OVOS
- Sep 2023 - [stt.smartgic.io/fasterwhisper](https://stt.smartgic.io/fasterwhisper) public STT server (large, GPU)
- Sep 2023 - GUI fully functional with [ovos-docker](https://github.com/openvoiceos/ovos-docker) containers
- Sep 2023 - [persona-server](https://github.com/OpenVoiceOS/ovos-persona-server) alpha version released
- Sep 2023 - [ovos-audio-transformer-plugin-ggwave](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-ggwave) released
- Oct 2023 - ovosnllb.ziggyai.online  (dead) public translation server added
- Oct 2023 - [ovos-tts-plugin-mimic3-server](https://github.com/OpenVoiceOS/ovos-tts-plugin-mimic3-server) deprecated
- Oct 2023 - [ovos-PHAL-sensors](https://github.com/OpenVoiceOS/ovos-PHAL-sensors) released, exposing OVOS sensors in Home Assistant
- Oct 2023 - [ovos-bidirectional-translation-plugin](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin) released
- Nov 2023 - Plasma Bigscreen [moves to QT6 and explicitly drops support for OVOS](https://invent.kde.org/plasma/plasma-bigscreen/-/commit/05441d4b687950b6235ef466cbb9c777631618d8)
- Dec 2023 - [ovos-installer](https://github.com/OpenVoiceOS/ovos-installer) first release! codename `Duke Nukem`, maintained by community member @goldyfruit, see the [installation guide](ovos-installer.md)
- Dec 2023 - `ovos-logs` cli tool by community member @sgee added to `ovos-utils`
- Dec 2023 - [ovos-docs-viewer](https://github.com/OpenVoiceOS/ovos-docs-viewer) cli tool released
- Dec 2023 - [skill-ovos-spelling](https://github.com/OpenVoiceOS/skill-ovos-spelling) forked from Mycroft
- Dec 2023 - [skill-ovos-ip](https://github.com/OpenVoiceOS/skill-ovos-ip) forked from Mycroft
- Dec 2023 - [skill-ovos-wallpapers](https://github.com/OpenVoiceOS/skill-ovos-wallpapers) transferred to OVOS
- Dec 2023 - [ovos-i2csound](https://github.com/OpenVoiceOS/ovos-i2csound) released by community member @builderjer
- ??? 2023 - MycroftAI partners up with NeonAI to maintain mycroft-core
- ??? 202? - [ovos-tts-plugin-mimic2](https://github.com/OpenVoiceOS/ovos-tts-plugin-mimic2) deprecated

### 2024

- Jan 2024 - [skill-ovos-boot-finished](https://github.com/OpenVoiceOS/skill-ovos-boot-finished) forked from Neon
- Jan 2024 - [skill-ovos-audio-recording](https://github.com/OpenVoiceOS/skill-ovos-audio-recording) forked from Neon
- Jan 2024 - [ovos-utterance-plugin-cancel](https://github.com/OpenVoiceOS/ovos-utterance-plugin-cancel) forked from Neon, deprecates dismissal skill
- Jan 2024 - Mycroft forums move to [Open Conversational AI](https://community.openconversational.ai/)
- Jan 2024 - [ovos-vad-plugin-noise](https://github.com/OpenVoiceOS/ovos-vad-plugin-noise) released to support older platforms
- Jan 2024 - [ovos-media](https://github.com/OpenVoiceOS/ovos-media) introduced, centralizing media state and playback control.
- Feb 2024 - [ovos-mark1-utils](https://github.com/OpenVoiceOS/ovos-mark1-utils) released
- Feb 2024 - [ovos-tts-plugin-edge-tts](https://github.com/OpenVoiceOS/ovos-tts-plugin-edge-tts) released
- Feb 2024 - Selene servers and Mycroft AI website [go down](https://community.openconversational.ai/t/mycroft-servers-down-any-quick-and-dirty-trick/)
- Feb 2024 - [skill-ovos-randomness](https://github.com/OpenVoiceOS/skill-ovos-randomness) released, maintained by community member @mikejgray
- Feb 2024 - @Chance leaves OpenVoiceOS
- Feb 2024 - [skill-ovos-wordnet](https://github.com/OpenVoiceOS/skill-ovos-wordnet) released
- Mar 2024 - Community Mycroft skills begin being ported to OVOS
- Mar 2024 - [OVOS Skill Store](https://openvoiceos.github.io/OVOS-skills-store) released!
- Mar 2024 - First successful run of OpenVoiceOS natively on Mac OS with Apple Silicon
- Apr 2024 - [ovos-installer](https://github.com/OpenVoiceOS/ovos-installer) second release, codename `Doom` supports Mark II device, maintained by community member @goldyfruit
- Apr 2024 - [Mark 2 demo](https://community.openconversational.ai/t/open-voice-os-running-on-a-mark-ii-with-its-local-ai-running-mistral/14572) running OpenVoiceOS connected to a local A.I.
- Apr 2024 - First successful run of [HiveMind Satellite](https://github.com/JarbasHiveMind/HiveMind-voice-sat) on Mark 1 device (see the [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/))
- Jun 2024 - [First successful run of OpenVoiceOS natively on Windows](https://github.com/mikejgray/ovos-windows)
- Jul 2024 - Introduction of [ovos-gguf-plugin](https://github.com/OpenVoiceOS/ovos-gguf-plugin), enabling local LLM inference.
- Jul 2024 - [ovos-tts-plugin-matxa-multispeaker-cat](https://github.com/OpenVoiceOS/ovos-tts-plugin-matxa-multispeaker-cat) Catalan TTS released in collaboration with the [ILENIA project](http://web.archive.org/web/20251008035516/https://proyectoilenia.es/) (BSC / projecte AINA)
- Jul 2024 - [ovos-adapt-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-adapt-pipeline-plugin) and [ovos-padatious-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-padatious-pipeline-plugin) split out of ovos-core as standalone pipeline plugins
- Aug 2024 - The OVOS Foundation (*Stichting OVOS*) is declared in the Netherlands, registered at the Dutch Chamber of Commerce under number 94609292, to support the project in legal and financial matters
- Sep 2024 - [ovos-tts-plugin-nos](https://github.com/OpenVoiceOS/ovos-tts-plugin-nos) Galician TTS released in collaboration with the [ILENIA project](http://web.archive.org/web/20251008035516/https://proyectoilenia.es/) (Proxecto Nós, USC)
- Sep 2024 - [gh-automations](https://github.com/OpenVoiceOS/gh-automations) introduced: shared, reusable CI/CD workflows for every repo in the org
- Sep 2024 - `ovos-core` version **0.0.8** released (tagged 2024-09-17), then version **0.0.9** (tagged 2024-09-18), the last of the pre-SemVer `0.0.x` line
- Sep 2024 - `ovos-core` version **0.1.0** released, hitting the first major feature milestone after adopting Semantic Versioning.
- Oct 2024 - `ovos-core` version **0.2.0** released, introducing refined pipeline routing.
- Oct 2024 - Core pipeline plugins (`adapt`, `padatious`, `ocp`) reach version 1.0.0, marking the stability of the modular intent pipeline architecture
- Nov 2024 - `ovos-workshop` (Oct), `ovos-bus-client`, `ovos-gui`, and `ovos-config` all reach version 1.0.0
- Nov 2024 - Parser primitives split into standalone libraries: [ovos-number-parser](https://github.com/OpenVoiceOS/ovos-number-parser), [ovos-date-parser](https://github.com/OpenVoiceOS/ovos-date-parser), [ovos-color-parser](https://github.com/OpenVoiceOS/ovos-color-parser)
- Dec 2024 - [hivemind-core](https://github.com/JarbasHiveMind/hivemind-core) sprints through versions **1.0.0**, **2.0.0**, and **3.0.0** in a single week

### 2025

- Mar 2025 - [ovos-lang-parser](https://github.com/OpenVoiceOS/ovos-lang-parser) released
- Mar 2025 - [ovos-opendata-server](https://github.com/OpenVoiceOS/ovos-opendata-server) introduced: self-hostable, opt-in open-data collection for improving the intent pipeline
- Mar 2025 - `ovos-core` reaches the **1.x** line (`1.1.0`), with the modular pipeline architecture stabilized.
- Apr 2025 - [ovos-busmon](https://github.com/OpenVoiceOS/ovos-busmon) introduced: web-based live messagebus monitor and debugging tool
- Jun 2025 - Introduction of [ovoscope](https://github.com/OpenVoiceOS/ovoscope), the [end-to-end testing framework](ovoscope-overview.md) for OVOS skills and core components.
- Jun 2025 - `ovos-utils` version **0.8.1** released
- Jun 2025 - `ovos-workshop` walks 4.0.0 → 7.0.0 in one day of breaking cleanups, then drops the skill launcher's compatibility layer for Mycroft-style skill loading two weeks later in `7.0.7a1`; `ovos-plugin-manager` reaches 1.0.0 and `ovos-config` 2.0.0
- Jul 2025 - [Transcription Validator](https://blog.openvoiceos.org/posts/2025-07-22-ovos-transcription-validator-plugin) utterance plugin introduced, filtering STT nonsense before intent matching
- Oct 2025 - `ovos-core` reaches the **2.x** line (`2.1.0`), a major release formalizing the multi-intent-pipeline architecture.
- Oct 2025 - [phoonnx](https://blog.openvoiceos.org/posts/2025-10-06-phoonnx) introduced: OVOS's own ONNX-based multilingual neural TTS engine and the recommended on-device voice
- Nov 2025 - [Precise wake-word engine ported to ONNX](https://blog.openvoiceos.org/posts/2025-11-03-precise-onnx), dropping the tensorflow dependency
- Dec 2025 - Speech support for minority languages expands: [TTS voices for Asturian and Aragonese](https://blog.openvoiceos.org/posts/2025-12-09-ast) and the [first phonemizer for Barranquenho](https://blog.openvoiceos.org/posts/2025-12-14-barranquenho)
- ??? 2025 - OVOS prototype selected as a demonstrator of the [ILENIA project](http://web.archive.org/web/20251008035516/https://proyectoilenia.es/): an open voice assistant in all co-official languages of Spain, runnable on a PC or Raspberry Pi

### 2026

- Jan 2026 - `ovos-plugin-manager` version **2.2.0** released.
- Jan 2026 - [hivemind-core](https://github.com/JarbasHiveMind/hivemind-core) version **4.0.0** released
- Jan 2026 - [ovos-plugin-arena](https://github.com/OpenVoiceOS/ovos-plugin-arena) introduced: crowdsourced side-by-side plugin comparison arena, see [Plugin Arena](plugin-arena.md)
- Feb 2026 - OpenVoiceOS presents at [Speechday 2026](https://blog.openvoiceos.org/posts/2026-02-05-OpenVoiceOS-Speechday-2026), the 4th Dutch Speech Tech Day
- Feb 2026 - [Real-time offline speech recognition](https://blog.openvoiceos.org/posts/2026-02-16-onnx-asr) lands via ONNX STT plugins
- Mar 2026 - [ovos-installer gains macOS support](https://blog.openvoiceos.org/posts/2026-03-05-ovos-installer-macos-intel-apple-silicon), announced for Intel and Apple Silicon. The installer supports Apple Silicon with macOS 15 or later, and by default it stops a new install on an Intel Mac
- Mar 2026 - [ovos-agentic-loop](https://github.com/OpenVoiceOS/ovos-agentic-loop) introduced: agentic reasoning patterns (ReAct, reflexion, tree-of-thoughts, …) as OVOS agent plugins, see [Agentic Loop Architectures](agentic-loop.md)
- Mar 2026 - [ovos-pydantic-models](https://github.com/OpenVoiceOS/ovos-pydantic-models) reaches its first tagged release, packaging the ecosystem-wide data structures first committed in October 2025.
- Mar 2026 - `ovos-bus-client` version **1.5.0** released.
- May 2026 - [architecture](https://github.com/OpenVoiceOS/architecture) repo introduced: formal written specifications for the OVOS protocols, with [ovos-spec-tools](https://github.com/OpenVoiceOS/ovos-spec-tools) as their [reference implementation](spec-tools-lib.md)
- Jun 2026 - **MediaProvider plugin family** introduced (bandcamp, youtube, youtube-music, tunein, somafm, pyradios, soundcloud, spotify, news, mass) as repositories, intended to supersede the legacy OCP media skills, see [ovos-media](ovos-media.md#mediaprovider-plugins-replace-ocp-skills)
- Jun 2026 - [ovos-test-harness](https://github.com/OpenVoiceOS/ovos-test-harness) introduced: an executable [conformance suite](spec-test-harness.md) that tests a running stack against the formal specs. Its [coverage matrix](https://github.com/OpenVoiceOS/ovos-test-harness#coverage-matrix) shows which specs have a suite
- Jun 2026 - Bus topics migrate to the canonical `ovos.*` spec namespace, with transparent bridging so legacy and spec components interoperate during the transition — see [Bus namespace migration](bus-namespace-migration.md)
- Jul 2026 - OVOS speech servers gain [UTCP/MCP endpoints](https://blog.openvoiceos.org/posts/2026-07-15-mcp-utcp-speech-servers), callable from any AI agent
- Aug 2026 - More of the formal specifications land in prereleases of the stack: canonical intent dispatch topics and orchestrator-resident intent context (OVOS-CONTEXT-1) arrive in `ovos-core` and `ovos-workshop`

!!! warning "Alpha channel only"
    The bridge between legacy bus topics and the `ovos.*` spec namespace, the canonical intent dispatch topics and OVOS-CONTEXT-1 are only in prereleases of `ovos-bus-client`, `ovos-core` and `ovos-workshop`. `ovos-spec-tools`, `ovos-media`, `ovos-gguf-plugin`, `ovos-PHAL-sensors`, `ovos-stt-plugin-azure`, `ovos-tts-plugin-azure`, `ovos-tts-plugin-beepspeak`, `ovos-tts-plugin-matxa-multispeaker-cat`, `ovos-PHAL-plugin-mk2` and the MediaProvider plugins have no stable release. The UTCP and MCP endpoints of `ovos-stt-http-server` and `ovos-translate-server` are only in prereleases.

---

**Read next:** [Reference Overview](reference-overview.md)
**Related:** [A Brief History of Open Voice OS](https://blog.openvoiceos.org/posts/2023-02-15-a-brief-history-of-open-voice-os) · [OVOS and Mycroft: A Fork That Wasn't Meant to Be](https://blog.openvoiceos.org/posts/2025-05-20-ovos-and-mycroft-a-fork-that-wasnt-meant-to-be) · [OVOS Repository Index](ecosystem-index.md) · [Deprecated & Archived Repos](deprecated-repos.md)