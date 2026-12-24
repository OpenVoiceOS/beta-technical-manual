
# `ovos-docs-viewer` - Documentation Index
<!-- agent-hint
covers: Installation, documentation keys, cache, refresh and keybindings of ovos-docs-viewer.
source: OpenVoiceOS/ovos-docs-viewer:ovos_docs_viewer/ovos_docs.py, OpenVoiceOS/ovos-docs-viewer:pyproject.toml, OpenVoiceOS/ovos-utils:ovos_utils/xdg_utils.py, OpenVoiceOS/raspOVOS:overlays/base_ovos/home/ovos/.bash_aliases
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: cli-tools.md
-->

!!! abstract "In a nutshell"
    `ovos-docs-viewer` lets you read the OVOS documentation inside your terminal, without a web browser. Run `ovos-docs-viewer technical` to open the main [ovos-technical-manual](https://github.com/OpenVoiceOS/ovos-technical-manual). No key opens this beta manual, which you read [online](https://openvoiceos.github.io/beta-technical-manual/). Use the arrow keys to browse pages and press `q` to quit. It downloads the docs the first time and reuses them after that. Each launch tries to refresh `live-status`. After the first run, the tool works offline with the cached copy. See the [Glossary](glossary.md) for terms.

[`ovos-docs-viewer`](https://github.com/OpenVoiceOS/ovos-docs-viewer) is a terminal-based documentation browser for OpenVoiceOS. It downloads Markdown documentation from GitHub. It then renders the docs inside the terminal using a [Textual](https://textual.textualize.io/) TUI with a file-tree sidebar and a Markdown viewer panel.

**Minimal use:** `ovos-docs-viewer technical` opens the main OVOS technical manual in your terminal. That manual is separate from this one. Maintainers copy content from this manual into it by hand, so the two texts can differ. Pass one of the documentation keys below as the single argument. The first run downloads and caches the docs. Later runs read from the cache. Use the arrow keys to walk the file tree, press Enter to open a file, and press `q` to quit. The tool is read-only. Each launch tries to fetch `live-status` again, whatever key you open. When a download fails, the tool uses the cached copy, and stops with an error only when that source is not cached yet.

## How It Works

1. On first launch, the tool fetches documentation from a fixed set of GitHub sources and caches them under `$XDG_DATA_HOME/ovos_docs/`.


2. A `Documentation` Textual app opens with a split layout: a directory tree on the left (20% width) and a `MarkdownViewer` on the right. The tree shows folders and `.md` files, and hides names that start with a dot.


3. Navigate the tree and select a file to render it inline.


4. Press `q` to quit.

Downloaded sources are cached on disk. Later launches skip re-downloading (with an
`already cached, skipping` message), except for `live-status`, which is always refreshed.
Pass `--refresh` to download the selected set again before the viewer opens.

!!! note "The first launch of *any* key downloads *every* source"
    Regardless of which key you pass, `Documentation.__init__` calls `download_docs()`,
    which loops over **all** sources. This includes the four zip archives (`technical`, `messages`, `architecture`,
    `hivemind`), the `live-status`/`raspOVOS`/`installer` READMEs, and all 49 skill
    READMEs via `download_skills()`. It downloads each one that is not already cached.
    So `ovos-docs-viewer technical` on a clean machine populates the entire `ovos_docs/`
    cache, not just the `technical` tree. The first run is slow and needs network
    access to all sources. Later runs try to fetch only `live-status`, and use the cached copy when the network is down.

## Installation

```bash
pip install -U --pre ovos-docs-viewer

# or, from source:
git clone https://github.com/OpenVoiceOS/ovos-docs-viewer
cd ovos-docs-viewer
pip install -e .

```

!!! warning "Alpha channel only"
    Keep the `--pre` flag. Without it, `pip` installs the stable release 0.0.1, which stops with `FileNotFoundError` on the first launch. That release also has no `architecture` key, no `--refresh` option and no offline fallback.

raspOVOS images have the viewer installed, with these aliases:

- `ovos-manual` opens the `technical` key.
- `ovos-skills-info` opens the `skills` key.
- `ovos-server-status` opens the `live-status` key.

See the [raspOVOS commands reference](raspovos-commands-reference.md#helpful-commands).

## Entry Point

```bash
ovos-docs-viewer DOCS

```

The console script `ovos-docs-viewer` maps to `ovos_docs_viewer.ovos_docs:launch`. `DOCS` is a single required argument. It must be one of the string keys below. An unknown key fails with a usage error (exit code 2) before any download. `--help` describes every choice and the cache location.

| Key | Source |
|---|---|
| `technical` | The main [ovos-technical-manual](https://github.com/OpenVoiceOS/ovos-technical-manual), not this beta manual (zip archive of the `master` branch, full `docs/` tree) |
| `messages` | [message_spec](https://github.com/OpenVoiceOS/message_spec) (zip archive of `master`), older reference material on bus message shapes. See [Bus Events](bus-events.md) for the bus messages |
| `hivemind` | [HiveMind-community-docs](https://github.com/JarbasHiveMind/HiveMind-community-docs) (zip archive of `master`), also online as the [HiveMind docs](https://jarbashivemind.github.io/HiveMind-community-docs/) |
| `live-status` | OVOS [status](https://github.com/OpenVoiceOS/status) page README (always re-downloaded) |
| `raspOVOS` | README of the [TigreGotico/raspOVOS](https://github.com/TigreGotico/raspOVOS) fork (`master` branch), not of the [OpenVoiceOS/raspOVOS](https://github.com/OpenVoiceOS/raspOVOS) repository that the fork comes from |
| `installer` | [ovos-installer](https://github.com/OpenVoiceOS/ovos-installer) README (`main` branch) |
| `skills` | `dev`-branch README files of 49 OpenVoiceOS skill repositories that the code lists, one `.md` file per skill. The list includes archived repositories, among them OCP playback skills. See [MediaProvider plugins replace OCP skills](ovos-media.md#mediaprovider-plugins-replace-ocp-skills) |
| `architecture` | [architecture](https://github.com/OpenVoiceOS/architecture) formal specifications (zip archive of `dev`; the markdown lives at the repo root, with the non-normative notes under `appendix/`) |

## Usage Examples

```bash

# Browse the main OVOS technical manual
ovos-docs-viewer technical

# Browse skill documentation
ovos-docs-viewer skills

# Check live service status
ovos-docs-viewer live-status

# Browse HiveMind documentation
ovos-docs-viewer hivemind

# Browse the message_spec reference
ovos-docs-viewer messages

```

## Cache Location

Documentation is stored under:

```text
$XDG_DATA_HOME/ovos_docs/
├── technical/docs/             ← ovos-technical-manual markdown tree (from zip)
├── messages/docs/              ← message spec markdown tree (from zip)
├── hivemind/docs/              ← HiveMind documentation tree (from zip)
├── architecture/               ← architecture spec markdown tree (from zip, repo root)
├── live-status/docs/live-status.md  ← single README, always refreshed
├── raspOVOS/docs/raspOVOS.md        ← single README
├── installer/docs/installer.md      ← single README
└── skills/docs/                ← one .md per skill (e.g. ovos-skill-alerts.md)

```

The zip-archive sources `technical`, `messages` and `hivemind` keep their full `docs/` tree. The fourth zip source, `architecture`, keeps its repo-root markdown tree directly under `<key>/`. Single-README sources (`live-status`, `raspOVOS`, `installer`) are written as `<key>/docs/<key>.md`. `$XDG_DATA_HOME` resolves via `ovos_utils.xdg_utils.xdg_data_home`, typically `~/.local/share`.

!!! tip "Seeing stale docs? Use `--refresh`"
    Cached sources are never re-fetched on their own (except `live-status`). If a page
    looks out of date, `--refresh` downloads the **selected** source again and replaces
    its cached copy. A failed download keeps the cached copy. Other sets keep their cache:

    ```bash
    ovos-docs-viewer --refresh technical
    ```

    Substitute the relevant key (`messages`, `hivemind`, `skills`, …) for `technical`, or
    remove the whole `ovos_docs/` directory to refresh everything at once.

## UI Keybindings

| Key | Action |
|---|---|
| Arrow keys / mouse | Navigate directory tree |
| Enter | Open selected file in Markdown viewer |
| `q` | Quit the application |

## Dependencies

| Package | Role |
|---|---|
| `textual` | TUI framework (App, DirectoryTree, MarkdownViewer) |
| `click` | CLI argument parsing |
| `requests` | HTTP download of documentation |
| `ovos_utils` | XDG path resolution (`xdg_data_home`) |

---
**Read next:** [Hardware Integrators](hardware-integrators.md)
**Related:** [OVOS Repository Index](ecosystem-index.md) · [Command-line Tools](cli-tools.md) · [Architecture Specifications](architecture-specs.md) · [Bus Events](bus-events.md) · [Contributing](contributing.md)
