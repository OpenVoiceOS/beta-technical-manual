# License
<!-- agent-hint
covers: the OVOS license policy and the known license exceptions of plugins and libraries
source: OpenVoiceOS/ovos-tts-plugin-espeakNG:pyproject.toml, OpenVoiceOS/ovos-tts-plugin-cotovia:pyproject.toml, OpenVoiceOS/ovos-tts-plugin-ahotts:pyproject.toml, OpenVoiceOS/ovos-tts-plugin-SAM:README.md, TigreGotico/phoonnx:docs/data/index_licenses_report.json, OpenVoiceOS/ovos-tts-plugin-beepspeak:pyproject.toml, OpenVoiceOS/ovos-tts-plugin-lux:setup.py, OpenVoiceOS/ovos-stt-plugin-HiTZ:setup.py, OpenVoiceOS/ovos-lang-detector-classics-plugin:pyproject.toml, OpenVoiceOS/kw-template-matcher:pyproject.toml, OpenVoiceOS/ovos-media-plugin-vlc:pyproject.toml, OpenVoiceOS/ovos-ocp-pipeline-plugin:pyproject.toml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: deprecated-repos.md
-->

!!! abstract "In a nutshell"
    OVOS follows a **universal donor** licensing policy: anyone can use the code anywhere.
    In practice that means permissive licenses: Apache 2.0 for the core components and most
    other repositories, and MIT or BSD for some plugins, skills and tools. There are some
    exceptions. An exception comes from a stricter license on a dependency or on bundled
    code, or from a missing `LICENSE` file.

Under the universal donor policy, anyone can use OVOS code anywhere. OVOS is predominantly Apache 2.0 licensed, and some repositories use MIT or BSD.

Permissive licenses still set conditions. When you redistribute OVOS code, include the license text and keep the copyright notices. Apache 2.0 also requires you to mark the files that you changed and to keep the `NOTICE` file.

The table below lists known exceptions. It is not a complete list. Some plugin repositories declare a license in their package metadata but ship no `LICENSE` file. Examples are [ovos-ocp-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin) and [ovos-common-query-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin). If a repository declares no license at all, assume no right to redistribute it. Before you redistribute a plugin, check its `LICENSE` file, its package metadata and the licenses of its dependencies.

Individual plugins or skills may carry their own license when they wrap a dependency that requires it. For example, a TTS plugin that wraps an AGPL-licensed engine cannot itself be relicensed under a more permissive term. Core components are kept fully free. Any code whose license cannot be controlled lives in an optional plugin instead, flagged as such.

The policy also avoids LGPL code in core components, for the reasons explained in
[this discussion of the GPL classpath exception](https://softwareengineering.stackexchange.com/questions/119436/what-does-gpl-with-classpath-exception-mean-in-practice/326325#326325).

## Policy properties

The license policy has the following properties:

- It gives the user of the software complete and unrestrained access, so they may
  inspect, modify, and redistribute their changes:
    - **Inspection**: anyone may inspect the software for security vulnerabilities.
    - **Modification**: anyone may modify the software to fix issues or add features.
    - **Redistribution**: anyone may redistribute the software and can choose the terms for their own changes.
- It is compatible with GPL version 3. Projects licensed as GPL-3.0 can include OVOS code and can be distributed with OVOS. The Free Software Foundation does not consider Apache 2.0 compatible with GPL version 2.
- It allows incorporating GPL-incompatible free software, such as CDDL-licensed code.

The policy does not restrict what software may run *on* OVOS. Thanks to the plugin
architecture, even traditionally tightly-coupled components such as drivers can be
distributed separately, so plugin maintainers are free to choose whatever license fits their
own project.

---

## Notable licensing exceptions

Each repository below has a stricter license, has a dependency or bundled code with a stricter license, or ships no `LICENSE` file. Check their licenses are compatible with your use case before depending on them.

| Repository | License | Reason |
|---|---|---|
| [ovos-tts-plugin-mimic3](https://github.com/OpenVoiceOS/ovos-tts-plugin-mimic3) | AGPL | depends on [mimic3](https://github.com/MycroftAI/mimic3) ([AGPL-3.0](https://github.com/MycroftAI/mimic3/blob/master/LICENSE)). This plugin is **archived**. See [Deprecated & Archived Repositories](deprecated-repos.md) for the current replacement |
| [ovos-tts-plugin-espeakNG](https://github.com/OpenVoiceOS/ovos-tts-plugin-espeakNG) | GPL-3.0+ | depends on [espeak-ng](https://github.com/espeak-ng/espeak-ng) ([GPL-3.0+](https://github.com/espeak-ng/espeak-ng/blob/master/COPYING)) |
| [ovos-tts-plugin-cotovia](https://github.com/OpenVoiceOS/ovos-tts-plugin-cotovia) | Apache-2.0 (plugin code); GPL-3.0+ (Cotovia program) | depends on the [Cotovia](https://web.archive.org/web/2023/http://gtm.uvigo.es/cotovia) program from the University of Vigo. See the note below the table |
| [ovos-tts-plugin-ahotts](https://github.com/OpenVoiceOS/ovos-tts-plugin-ahotts) | Apache-2.0 (plugin code); GPL-3.0+ (engine) | depends on [pyahotts](https://github.com/TigreGotico/pyAhoTTS), which contains the compiled [AhoTTS](https://github.com/aholab/AhoTTS) engine. The PyPI metadata of `pyahotts` names MIT: do not rely on it. The voice data has a [separate license file](https://github.com/TigreGotico/pyAhoTTS/blob/HEAD/COPYRIGHT_and_LICENSE_voices.txt) |
| [ovos-media-plugin-vlc](https://github.com/OpenVoiceOS/ovos-media-plugin-vlc) | Apache-2.0 (plugin code); LGPL-2.1+ (dependency) | depends on [python-vlc](https://pypi.org/project/python-vlc/) |
| [ovos-tts-plugin-SAM](https://github.com/OpenVoiceOS/ovos-tts-plugin-SAM) | see repo (no license file) | the `pyproject.toml` declares Apache-2.0 and the repository ships no `LICENSE` file. The S.A.M. engine is a reverse-engineered commercial program. Its copyright holder is SoftVoice, Inc. The plugin README says that the code cannot carry an open source license. Use it at your own risk |
| [ovos-tts-plugin-beepspeak](https://github.com/OpenVoiceOS/ovos-tts-plugin-beepspeak) | no license file | novelty R2-D2-style TTS plugin. The `pyproject.toml` declares Apache-2.0. The repository ships no `LICENSE` file |
| [ovos-tts-plugin-lux](https://github.com/OpenVoiceOS/ovos-tts-plugin-lux) | see repo (no license file) | zipvoice-based voice-cloning TTS plugin. The package self-declares Apache-2.0 in its `setup.py` (with the OSI Apache classifier), but the repository ships no standalone `LICENSE` file. This plugin is **archived**. See [Deprecated & Archived Repositories](deprecated-repos.md) |
| [ovos-stt-plugin-HiTZ](https://github.com/OpenVoiceOS/ovos-stt-plugin-HiTZ) | no license file | archived/deprecated Basque STT plugin. The `setup.py` declares Apache-2.0. The repository ships no `LICENSE` file. See [Deprecated & Archived Repositories](deprecated-repos.md) for the replacement |
| [ovos-lang-detector-classics-plugin](https://github.com/OpenVoiceOS/ovos-lang-detector-classics-plugin) | see repo (no license file) | heuristic language-detector plugin. The `pyproject.toml` declares Apache-2.0, but the repository ships no `LICENSE` file |
| [kw-template-matcher](https://github.com/OpenVoiceOS/kw-template-matcher) | see repo (no license file) | template-matching library + `opm.transformer.intent` plugin. `pyproject.toml` declares MIT, but the repository ships no `LICENSE` file |

!!! warning "Alpha channel only"
    The prerelease package of `ovos-tts-plugin-cotovia` contains prebuilt Cotovia binaries under
    GPL-3.0+. It also contains Cotovia language data under CC BY-SA 3.0. The stable package
    contains neither.

The [phoonnx](https://github.com/TigreGotico/phoonnx) repository, which contains `ovos-tts-plugin-phoonnx`, is Apache-2.0. The stable `phoonnx` package on PyPI declares no license. It also contains prebuilt Cotovia binaries under GPL-3.0+ and Cotovia language data under CC BY-SA 3.0. Each voice has its own terms. Some voices forbid commercial use, and some are GPL-3.0. Check the model card of each voice that you ship. See the [TTS plugin reference](tts-plugins-reference.md#ovos-tts-plugin-phoonnx).

!!! warning "Alpha channel only"
    The prerelease package of `phoonnx` declares Apache-2.0. It does not contain the Cotovia
    binaries or the Cotovia language data.

A row with **no license file** does not mean that the authors reject the universal donor policy.
The repository ships no license text, although its package metadata can name a license. Before you
redistribute such a package, ask the maintainers to add a `LICENSE` file.

See also: [Why OpenVoiceOS Uses Permissive Licenses](https://blog.openvoiceos.org/posts/2023-02-28-permissive-licenses) (OVOS blog).

---
**Read next:** [Reference Overview](reference-overview.md)
**Related:** [TTS Plugins](tts-plugins.md) · [STT Plugins](stt-plugins.md) · [Media Plugins](media-plugins.md) · [Deprecated & Archived Repositories](deprecated-repos.md) · [OVOS Repository Index](ecosystem-index.md) · [Contributing](contributing.md)
