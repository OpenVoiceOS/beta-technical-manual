# Maturity Scale

<!-- agent-hint
covers: the maturity badge scale of this manual
source: OpenVoiceOS/OpenVoiceOS:constraints-stable.txt, OpenVoiceOS/gh-automations:.github/workflows/publish-alpha.yml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: index.md
-->

!!! abstract "In a nutshell"
    Many pages in this manual carry a **maturity** badge. It tells you how much weight a
    component can bear in a real deployment: a rock-solid dependency, a usable-but-moving
    target, or an early experiment that may change under you. The rating comes from the
    health of the component's source repository, not its version number. See the levels
    below, then read the criteria under [Why it's not the version number](#why-its-not-the-version-number) for the detail.

## The levels

| Badge | Level | What it means for you |
|---|---|---|
| ⬤⬤⬤⬤⬤ | **Mature** | Long-lived, well-proven, widely deployed, actively maintained. Depend on it freely. |
| ⬤⬤⬤⬤◯ | **Stable** | Established and production-ready, maintained, with real docs. Safe for production; API changes are rare and announced. |
| ⬤⬤⬤◯◯ | **Beta** | Works and is in real use, but younger or still settling — expect the occasional breaking change. Fine to build on with an eye on releases. |
| ⬤⬤◯◯◯ | **Alpha** | Functional but early: the API churns, coverage is thin, and it may change substantially. Try it, pin it, don't build a product on it yet. |
| ⬤◯◯◯◯ | **Proof-of-concept** | A spike or reference implementation. It may work, but it is not maintained as a product and may disappear. For exploration only. |
| ⚠️ | **Deprecated** | The repository is archived or not maintained, or its README names a replacement. Avoid it for new work; the page notes what replaces it where a replacement exists. |

A catalog table can also say **not rated** (the manual gives the component no rating) or
**Unpublished** (the package has no public release). These two values are not levels.

!!! info "How maturity is judged"
    A component's rating comes from the **health of its source repository**, not its version
    number. OVOS packages are versioned continuously. When a merge makes a version, the title of
    its pull request, written as a conventional commit, selects the version step. A `0.x`
    version says little about how well-proven the code is. A foundational library can sit at
    `0.8` with hundreds of releases, while a brand-new experiment can ship a `1.0`. Instead, the
    rating weighs signals that track maturity: how long the repository has existed,
    how actively it is maintained (recent commit activity), the volume of open issues and pull
    requests it fields, and whether it carries real in-repo documentation and tests.

!!! warning "Maturity is not a recommendation"
    A badge rates how *reliable and maintained* a component is. It does not rate whether it is
    the right choice for your use case. A component can be **Mature** (rock-solid and well-proven)
    and still be the wrong tool for a given job. A page may recommend against broad use of
    something whose code is perfectly stable. Always read the page's own recommendation alongside
    the badge.

## Why it's not the version number

A version like `1.2.0` is set by the release pipeline in
[gh-automations](https://github.com/OpenVoiceOS/gh-automations). The pipeline reads the labels of
a merged pull request. A labeler workflow in the repository sets these labels from the pull
request title, written as a conventional commit. A merge that changes only documentation makes no
version. For other merges, a `feat:` title moves a `0.x` library to the next minor. A `feat!:` or
`fix!:` title moves it to a new major. A `chore!:` title does not move it to a new major. It
raises the alpha number, or starts the next build when the version is a stable one. See the
[version bump rules](gh-automations-release.md#version-bump-rules). That makes
versions a record of *what changed*, but a poor proxy for *how much you can rely on
it*. Repository health is a better signal: age, sustained maintenance, an engaged issue tracker,
and in-repo docs and tests. It answers the only question a maturity badge should answer: **if I depend on
this, will it still be here and still work in a year?**

Ratings are a point-in-time judgement and move as repositories do. Treat a badge as guidance, not
a guarantee.

!!! note "A release channel is not a maturity guarantee"
    A [release channel](release-channels.md) (stable/testing/alpha) is a constraints file in
    [OpenVoiceOS/OpenVoiceOS](https://github.com/OpenVoiceOS/OpenVoiceOS). It bounds the versions of
    the packages that the file lists. The list contains `ovos-core`, its libraries, and many
    plugins and skills. The file does not rate these packages. A stable-channel install can
    contain a **Beta**-rated (or even Alpha-rated) plugin. Check the maturity badge of each
    plugin in this manual before you rely on it. Do not assume that "stable channel" means
    "every component is production-grade."

---
**Read next:** [Plugin Manager](plugin-manager.md) · [Concepts Overview](concepts-overview.md)
**Related:** [Formal Specifications](architecture-specs.md) · [Manual & Advanced Install](release-channels.md) · [High-level Overview](architecture-overview.md)
