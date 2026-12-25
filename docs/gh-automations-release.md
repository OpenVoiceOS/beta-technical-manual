
# OVOS Release Flow
<!-- agent-hint
covers: The alpha and stable release flow of an OVOS repository, with the version block, the bump rules and the release channels.
source: OpenVoiceOS/gh-automations:.github/workflows/publish-alpha.yml, OpenVoiceOS/gh-automations:.github/workflows/publish-stable.yml, OpenVoiceOS/gh-automations:scripts/update_version.py, OpenVoiceOS/gh-automations:scripts/_version_utils.py, OpenVoiceOS/gh-automations:scripts/remove_alpha.py, OpenVoiceOS/gh-automations:scripts/unreleased_prs.py, OpenVoiceOS/gh-automations:scripts/docs_only.py, OpenVoiceOS/gh-automations:scripts/check_release.py, OpenVoiceOS/OpenVoiceOS:.github/workflows/alpha_constraints.yml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: gh-automations-release-workflows.md
-->

!!! abstract "In a nutshell"
    Software is published in versions, and OVOS offers each new version on three "channels" you can think of like ripeness: alpha is freshly cut and experimental, testing is partly proven, and stable is ready for everyday use. The sections below explain how a code change travels from a developer's keyboard to a published release. It is mainly for contributors and maintainers. See [Release Channels](release-channels.md) and the [Glossary](glossary.md).

All OVOS packages follow a rolling release model with three channels: **alpha**, **testing**, and **stable**. This document describes the full lifecycle from code change to published package. The workflows come from [gh-automations](https://github.com/OpenVoiceOS/gh-automations), and each repository calls them at `@dev` (see [gh-automations Overview](gh-automations-overview.md)).

---

## Branches (per-repo)

Every OVOS package repo uses the following branch structure:

| Branch | Purpose |
|--------|---------|
| `dev` | Active development. Receives PRs. Publishes an alpha on a merge, unless the workflow [skips the PR](#alpha-release-on-pr-merge-to-dev), for example a documentation-only PR or a PR from some maintenance bots. |
| `release-X.Y.ZaN` | Short-lived. The alpha flow creates it to propose a stable release. The `cleanup` job of the stable flow looks for `release-X.Y.Z` (no `aN`), so it does not delete this branch. After the merge, delete the branch by hand, or turn on automatic deletion of head branches in the repository settings. |
| `master` | Stable. Receives the release PRs that automation opens. |

---

## Versioning (per-repo)

Versions follow `MAJOR.MINOR.BUILD[aN]` where the alpha suffix (`a1`, `a2`, …) is dropped on stable release.

The `version.py` file in each package is the authoritative source. Automation rewrites only the block between the marker comments. Before an alpha bump, `update_version.py` also runs the file. It stops when `__version__` differs from the block. Start each marker at the first column, use one marker pair only, and set `__version__` after the end marker:

```python

# START_VERSION_BLOCK
VERSION_MAJOR = 1
VERSION_MINOR = 2
VERSION_BUILD = 3
VERSION_ALPHA = 4   # 0 = stable release

# END_VERSION_BLOCK

__version__ = f"{VERSION_MAJOR}.{VERSION_MINOR}.{VERSION_BUILD}" + (f"a{VERSION_ALPHA}" if VERSION_ALPHA else "")

```

`read_version()` in `scripts/_version_utils.py` parses this block. `update_version()` in `scripts/update_version.py` rewrites it via `write_version_block()`. `update_alpha()` in `scripts/remove_alpha.py` sets `VERSION_ALPHA = 0` to declare stable. `get_version()` in `scripts/get_version.py` reads and formats the string.

### Version bump rules

`publish-alpha.yml`'s `bump_version` job reads the **PR labels** of the merged PR (it does not parse the PR title). A `workflow_dispatch` run has no merged PR. It reads the labels of all PRs merged to `dev` since the last alpha bump commit, and the highest bump applies. It searches only the newest 100 commits of the branch.

The job compares each word of each label name, and the match is case-sensitive. For example, the label `breaking change` raises the major version. The label-to-bump mapping is:

| PR label | Version bump |
|---|---|
| `breaking` | **Major**: `1.2.3a4` → `2.0.0a1` |
| `feature` or `enhancement` | **Minor**: `1.2.3a4` → `1.3.0a1` |
| `fix` or `bug` | **Build**: `1.2.3a4` → `1.2.4a1` |
| _(none of the above)_ | **Alpha only**: `1.2.3a4` → `1.2.3a5` |

Priority is major > minor > build > alpha. If the current version is already stable (alpha = 0), an unlabelled bump first increments `BUILD`: `1.2.3` → `1.2.4a1`.

> Labels are typically applied automatically from conventional-commit PR titles by a *separate* labeller workflow in your repo (e.g. one using `bcoe/conventional-release-labels`). That labeller is **not** part of gh-automations — `publish-alpha.yml` only consumes whatever labels are present at merge time. The [`release-preview.yml`](gh-automations-release-workflows.md#release-previewyml) workflow, by contrast, falls back to parsing the PR title prefix when no label gives a bump.
>
> Thus the preview and the release can differ. A `feat:` PR with no label shows a minor bump in the preview, but `publish-alpha.yml` applies the alpha-only bump. The preview also accepts the label `bugfix`, which `publish-alpha.yml` ignores.

---

## Alpha Release (on PR merge to `dev`)

Your repo's workflow calls `publish-alpha.yml@dev`. **The version bump, changelog, pre-release tag, release PR, PyPI publish, and Matrix notify are all jobs inside `publish-alpha.yml` itself**, and inputs turn the optional jobs on or off. Your wrapper file is just the trigger plus the `uses:` call.

Worked example: a repo currently at version `1.2.3` merges a PR to `dev` labeled `feature`.

```text
PR merged → dev   (repo currently at version 1.2.3, PR labeled "feature")
    │
    ▼
your-repo workflow  (e.g. release.yml)
    │   trigger: pull_request_target types:[closed] branches:[dev]
    │   also:    workflow_dispatch
    │
    └─► publish_alpha job
        if: merged == true || workflow_dispatch
            uses: publish-alpha.yml@dev   (gh-automations)
            secrets: inherit               (PYPI_TOKEN, MATRIX_TOKEN, GITHUB_TOKEN)
                │
                ├─ [changed_files job]   if: PR merged
                │   finds a merge that changes only documentation
                │
                ├─ [bump_version job]   (the gate — all later jobs need: bump_version)
                │   Checkout repo + gh-automations scripts (@dev)
                │   if: PR merged, not documentation only (skipping
                │       allcontributors/pre-commit-ci bots when skip_bot_prs)
                │       OR workflow_dispatch
                │   Determine bump part from PR labels → "feature" label found
                │   update_version.py minor --version-file ...  →  1.3.0a1
                │   git push to `branch` (default dev), up to 6 attempts
                │
                ├─ [update_changelog job]   if: update_changelog
                │   github-changelog-generator → commit & push
                │
                ├─ [tag_prerelease job]   if: publish_prerelease
                │   ncipollo/release-action → GitHub pre-release tag 1.3.0a1
                │
                ├─ [propose_release job]   if: propose_release  (default true)
                │   git checkout -B release-1.3.0a1  (force-create, idempotent)
                │   git push; gh pr create → PR to `base_branch` (default master)
                │
                ├─ [publish_pypi job]   if: publish_pypi
                │   uv build
                │   pypa/gh-action-pypi-publish@release/v1 → PyPI as 1.3.0a1 (uses PYPI_TOKEN)
                │
                └─ [notify job]   if: notify_matrix && PR merged
                    sends the notification itself with a raw curl to the Matrix API
                    (notify-matrix.yml exposes the same logic standalone; the two are
                    not wired together) (uses MATRIX_TOKEN)

```

> Note: `publish_pypi` and `notify_matrix` both default to **`false`**, so a bare call only bumps the version and opens the release PR. Set them explicitly (and provide `PYPI_TOKEN`/`MATRIX_TOKEN` via `secrets: inherit`) to publish and notify.

GitHub blocks the `pull_request_target` event in public repositories by default. In a public repository, open **Settings → Actions → Policies** and create a policy for your wrapper file that allows `pull_request_target` and `workflow_dispatch`. See [Default policy for `pull_request_target`](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target#default-policy-for-pull_request_target).

Use `pull_request_target`, not `pull_request`, in your wrapper. With `pull_request`, a PR from a fork gets a read-only token and no secrets. Its merge then cannot push the version bump or publish. `publish-alpha.yml` checks out `branch` and the commits that it writes, never the head of the PR.

A merge that changes only documentation publishes nothing: no version bump, upload, release PR or notification. Documentation means these files:

- A `README` or `*.md` file in the root, but not a changelog or a licence text.
- A Markdown, reStructuredText or image file under `docs/`.

A `workflow_dispatch` run always publishes. See the [documentation-only merge rules](https://github.com/OpenVoiceOS/gh-automations/blob/dev/docs/maintenance.md#documentation-only-merges).

When the `propose_release` job opens a release PR, it first closes the open `release-*` PRs of other versions against the same base. It also deletes their branches. When the base branch already has all the commits, the job opens no PR. When the base branch does not exist, the job creates no release branch and no PR, writes a notice and passes.

`publish-alpha` also needs a repository setting to open the release PR. In
**Settings → Actions → General → Workflow permissions**, select
**Allow GitHub Actions to create and approve pull requests**. Without this setting, the
`propose_release` job fails, also when the caller has the `permissions:` block.

---

## Stable Release (on PR merge to `master`)

A maintainer merges the `release-X.Y.ZaN` PR that the alpha flow opens. This step is manual: automation opens the PR, but does not merge it. The PR body asks for a human review, but GitHub does not require one.

Like the alpha flow, **every step lives inside `publish-stable.yml`**. Your wrapper is the `push: master` trigger plus the `uses:` call.

Continuing the same worked example: the `release-1.3.0a1` PR opened above is reviewed and merged
to `master`.

```text
PR merged → master   (the release-1.3.0a1 PR from the alpha flow above)
    │
    ▼
your-repo workflow  (e.g. publish_stable.yml)
    │   trigger: push: branches:[master]
    │   also:    workflow_dispatch
    │
    └─► publish_stable job
        if: github.actor != 'github-actions[bot]'   ← bot loop guard
            uses: publish-stable.yml@dev   (gh-automations)
            secrets: inherit                (PYPI_TOKEN, MATRIX_TOKEN, GITHUB_TOKEN)
                │
                ├─ [bump_version job]   if: github.actor != 'github-actions[bot]'
                │   Detects target branch (uses default branch if master is absent)
                │   remove_alpha.py → VERSION_ALPHA = 0   →   1.3.0a1 becomes 1.3.0
                │   git-auto-commit-action@v7 → push to the stable branch
                │
                ├─ [tag_release job]   if: publish_release  (default true)
                │   ncipollo/release-action → GitHub release tag 1.3.0
                │
                ├─ [publish_pypi job]   if: publish_pypi
                │   uv build
                │   pypa/gh-action-pypi-publish@release/v1 → PyPI as 1.3.0 (uses PYPI_TOKEN)
                │
                ├─ [cleanup job]   if: tag_release succeeded
                │   looks for release-X.Y.Z (release-1.3.0), so
                │   release-1.3.0a1 stays
                │
                ├─ [sync_dev job]   if: sync_dev
                │   ad-m/github-push-action → push master → dev
                │
                └─ [notify job]   if: notify_matrix
                    sends the notification itself with a raw curl to the Matrix API
                    (notify-matrix.yml exposes the same logic standalone; the two are
                    not wired together)

```

> Note: `publish_pypi`, `sync_dev` and `notify_matrix` default to **`false`**. Always set `version_file` (e.g. `version_file: 'my_package/version.py'`), because `publish-stable.yml` does not find the file by itself and a call without it fails. With only `version_file` set, the call removes the alpha suffix, creates the GitHub release and runs the branch cleanup job.

### Why the bot guard is critical

`git-auto-commit-action` pushes the version commit (removing alpha) directly to the stable branch. The push uses the default `GITHUB_TOKEN`, and GitHub does not start a workflow run for a push with that token. The `if: github.actor != 'github-actions[bot]'` guard is a second protection. It stops a run that the bot starts, so the version commit cannot cause a second tag attempt or a loop.

The guard exists at both layers for belt-and-suspenders protection:

- Inside `publish-stable.yml`, on the `bump_version` job (`if: github.actor != 'github-actions[bot]'`).
- In your repo's wrapper job that calls `publish-stable.yml` (same condition).

---

## Release Channels

The publish workflows do not update the constraints files. The files are in [OpenVoiceOS/OpenVoiceOS](https://github.com/OpenVoiceOS/OpenVoiceOS), and the workflows of that repository update them. The old name of this repository is `ovos-releases`, and some workflows use that name.

`constraints-alpha.txt` updates every 6 hours and on a manual run. `constraints-testing.txt` and `constraints-stable.txt` update only on a manual run.

| File | Channel |
|------|---------|
| `constraints-alpha.txt` | Alpha — newest, includes pre-releases |
| `constraints-testing.txt` | Testing |
| `constraints-stable.txt` | Stable |

The bounds tighten by channel. `constraints-alpha.txt` sets only `>=` floors, with no upper cap. To get the newest pre-releases, install with `--pre`. `constraints-testing.txt` caps most packages at the next major (e.g. `ovos-audio>=1.1.0,<2.0.0`). `constraints-stable.txt` caps at the next minor (e.g. `ovos-audio>=0.4.0,<0.5.0`). Users get the latest compatible version within their chosen channel. `downstream-check.yml` reads `constraints-alpha.txt` (default branch `main`) to compute reverse dependencies. The channel-compatibility check in `release-preview.yml` reads all three.

---

## Manual Reruns

Both `publish-alpha.yml` and `publish-stable.yml` can run from a `workflow_dispatch` event. Add that trigger to the wrapper workflows in your repo, and you can start them from the GitHub Actions UI. This is useful when:

- A workflow failed due to a transient error (e.g. PyPI outage). A dispatch of the alpha flow makes another alpha version. It does not upload the failed version again.
- A merge did not produce an alpha, for example because its run failed. The [version bump rules](#version-bump-rules) tell which labels the dispatch run reads. A PR that already has its alpha is not read again.
- Testing the release pipeline on a new repo.

For the alpha flow, the job condition of your wrapper must allow dispatch. `bump_version` runs on a manual dispatch. It also runs on a merged PR, unless the workflow skips that PR, for example because the PR changes only documentation or comes from a skipped bot. Use this condition:

```yaml
if: github.event.pull_request.merged == true || github.event_name == 'workflow_dispatch'

```

---
**Read next:** [Reference Overview](reference-overview.md)
**Related:** [gh-automations Overview](gh-automations-overview.md) · [Workflow Reference](gh-automations-workflows.md) · [Release Workflows](gh-automations-release-workflows.md) · [Rolling Back an OVOS Upgrade](release-rollback.md) · [Version-Compatible Skills and Plugins](version-compat-guide.md) · [Contributing](contributing.md)
