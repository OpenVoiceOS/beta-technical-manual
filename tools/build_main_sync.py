#!/usr/bin/env python3
"""Build the tree that syncs this manual to OpenVoiceOS/ovos-technical-manual.

    python3 tools/build_main_sync.py <empty directory> [--allow-unmapped]

Run it from the repository root. The tree is a copy of the tracked files with
the prerelease-only content stripped, mkdocs.yml and the text that names this
manual pointed at the main manual, and a redirect for each page name of the main
manual. Exit status 1 means that the tree has problems, one line each. Needs
PyYAML.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import re
import shutil
import subprocess
from pathlib import Path

import yaml

import alpha_only
import check_docs

MAP_PATH = "tools/main_manual_redirects.yaml"
PAGES_PATH = "tools/main_manual_pages.txt"
SITE_SETTINGS = {
    "site_url": "https://openvoiceos.github.io/ovos-technical-manual/",
    "repo_name": "OpenVoiceOS/ovos-technical-manual",
    "repo_url": "https://github.com/OpenVoiceOS/ovos-technical-manual",
    "edit_uri": "edit/master/docs/",
}
BETA_NAME = "beta-technical-manual"
# (file, old text, new text). Each old text must be in its file exactly once.
REPLACEMENTS = [
    ("mkdocs.yml", "      repo: beta-technical-manual\n", "      repo: ovos-technical-manual\n"),
    ("README.md",
     "[open issues and pull requests](https://github.com/OpenVoiceOS/beta-technical-manual)",
     "[open issues and pull requests](https://github.com/OpenVoiceOS/ovos-technical-manual)"),
    ("README.md",
     "This is the beta technical manual: the working copy where documentation is kept in step\n"
     "with the code with AI assistance and validated against source. Maintainers sync its\n"
     "content into the main manual, [OpenVoiceOS/ovos-technical-manual]"
     "(https://github.com/OpenVoiceOS/ovos-technical-manual), by hand.\n",
     "This is the OpenVoiceOS technical manual for the stable release channel. Maintainers\n"
     "sync its content from the beta technical manual by hand.\n"),
    ("README.md",
     "[openvoiceos.github.io/beta-technical-manual](https://openvoiceos.github.io/beta-technical-manual)",
     "[openvoiceos.github.io/ovos-technical-manual](https://openvoiceos.github.io/ovos-technical-manual)"),
    ("docs/index.md",
     "[open a pull request or issue](https://github.com/OpenVoiceOS/beta-technical-manual)",
     "[open a pull request or issue](https://github.com/OpenVoiceOS/ovos-technical-manual)"),
]
# (file, text): a mention of the beta repository that stays true in the main manual.
KEPT_MENTIONS = [
    # The repository index has an entry for each repository.
    ("docs/ecosystem-index.md",
     "[beta-technical-manual](https://github.com/OpenVoiceOS/beta-technical-manual)"),
]
REDIRECTS_RE = re.compile(
    r"^  - redirects:\n      redirect_maps:\n(?P<entries>(?:        .*\n)+)", re.MULTILINE)


def edit_mkdocs(text: str, redirects: dict[str, str]) -> str:
    """mkdocs.yml for the main manual. Every other line keeps its bytes."""
    for key, value in SITE_SETTINGS.items():
        text, found = re.subn(rf"^{key}:.*$", f"{key}: {value}", text, flags=re.MULTILINE)
        if found != 1:
            raise SystemExit(f"mkdocs.yml: expected one `{key}:` line, found {found}")
    block = REDIRECTS_RE.search(text)
    if not block:
        raise SystemExit("mkdocs.yml: no `redirect_maps:` block under the redirects plugin")
    added = "".join(f"        {old}: {new}\n" for old, new in redirects.items())
    return text[:block.end()] + added + text[block.end():]


def redirect_entries(text: str) -> list[tuple[str, str]]:
    """Every (source, target) of the redirect_maps block in mkdocs.yml."""
    lines = REDIRECTS_RE.search(text)["entries"].splitlines()
    return [tuple(part.strip() for part in line.split(":", 1))
            for line in lines if not line.lstrip().startswith("#")]


def replace_text(out: Path, replacements: list[tuple[str, str, str]]) -> None:
    for name, old, new in replacements:
        path = out / name
        text = path.read_text()
        found = text.count(old)
        if found != 1:
            raise SystemExit(f"{name}: expected {old!r} once, found it {found} times")
        path.write_text(text.replace(old, new))


def beta_mentions(out: Path) -> list[str]:
    """Lines of the copy that still name the beta repository."""
    paths = [out / "mkdocs.yml", out / "README.md",
             *sorted(p for p in (out / "docs").rglob("*") if p.is_file())]
    problems = []
    for path in paths:
        name = path.relative_to(out).as_posix()
        kept = [text for file, text in KEPT_MENTIONS if file == name]
        for number, line in enumerate(path.read_text(errors="replace").split("\n"), 1):
            rest = line
            for text in kept:
                rest = rest.replace(text, "")
            if BETA_NAME in rest:
                problems.append(f"{name}:{number}: names {BETA_NAME}: {line.strip()}")
    return problems


def copy_tracked(source: Path, out: Path) -> None:
    names = subprocess.run(["git", "ls-files", "-z"], cwd=source, check=True,
                           capture_output=True, text=True).stdout.split("\0")
    for name in filter(None, names):
        target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / name, target, follow_symlinks=False)


def strip_alpha(out: Path) -> list[str]:
    """Strip the copy. Returns the marker problems that the strip cannot see."""
    with contextlib.chdir(out):
        report = io.StringIO()
        with contextlib.redirect_stdout(report):
            alpha_only.cmd_check(argparse.Namespace())
        for page in alpha_only.pages():
            text = page.read_text()
            new = alpha_only.strip_text(text)
            if new != text:
                page.write_text(new)
    return [line for line in report.getvalue().splitlines() if line.startswith("docs/")]


def alpha_survivors(out: Path) -> list[str]:
    """Prerelease content in any page or included snippet of the copy."""
    problems = []
    for path in sorted((out / "docs").rglob("*.md")):
        name = path.relative_to(out)
        # The marker snippet is not a page, and the strip removes each include.
        if name.as_posix() == f"docs/{alpha_only.SNIPPET}":
            continue
        text = path.read_text()
        lines = text.split("\n")
        problems += [f"{name}:{start + 1}: alpha marker survives"
                     for start, _end, kind, title in alpha_only.blocks(lines)
                     if alpha_only.is_marker(kind, title)]
        problems += [f"{name}:{number}: alpha snippet include survives"
                     for number, line in enumerate(lines, 1) if alpha_only.INCLUDE_RE.match(line)]
        problems += [f"{p}:{number}: asks for a prerelease: {line}"
                     for p, number, line in alpha_only.surviving_mentions(name, text)]
    return problems


def verify(out: Path, redirects: dict[str, str], unmapped: dict[str, str],
           old_pages: list[str], allow_unmapped: bool) -> list[str]:
    """One line for each problem of the built tree."""
    docs = out / "docs"
    written = redirect_entries((out / "mkdocs.yml").read_text())
    problems = [f"redirect {old} -> {new}: target does not exist"
                for old, new in sorted(set(written) | set(redirects.items()))
                if not (docs / new.partition("#")[0]).is_file()]
    problems += [f"redirect {old} -> {new}: the source is a real page"
                 for old, new in written if (docs / old).is_file()]
    for page in old_pages:
        if page in unmapped:
            if not allow_unmapped:
                problems.append(f"old page {page}: unmapped")
        elif page not in redirects:
            problems.append(f"old page {page}: no entry in {MAP_PATH}")
    problems += alpha_survivors(out)
    problems += beta_mentions(out)
    with contextlib.chdir(out):
        problems += check_docs.check_links()[2]
    return problems


def build(source: Path, out: Path, allow_unmapped: bool,
          replacements: list[tuple[str, str, str]] = REPLACEMENTS) -> int:
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out}: the directory is not empty")
    data = yaml.safe_load((source / MAP_PATH).read_text())
    redirects = data["redirects"]
    unmapped = data.get("unmapped") or {}
    old_pages = (source / PAGES_PATH).read_text().split()

    copy_tracked(source, out)
    pages_in = len(list((out / "docs").rglob("*.md")))
    problems = strip_alpha(out)
    # A page that keeps its name needs no redirect.
    moved = {old: new for old, new in redirects.items() if old != new}
    mkdocs = out / "mkdocs.yml"
    mkdocs.write_text(edit_mkdocs(mkdocs.read_text(), moved))
    replace_text(out, replacements)
    problems += verify(out, redirects, unmapped, old_pages, allow_unmapped)

    for problem in problems:
        print(problem)
    print(f"pages in: {pages_in}")
    print(f"pages out: {len(list((out / 'docs').rglob('*.md')))}")
    print(f"redirects written: {len(moved)}")
    print(f"old pages unmapped: {sum(page in unmapped for page in old_pages)}")
    print(f"problems: {len(problems)}")
    return 1 if problems else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("out", type=Path, help="empty directory for the sync tree")
    ap.add_argument("--allow-unmapped", action="store_true",
                    help="count the unmapped old pages and do not fail on them")
    args = ap.parse_args()
    return build(Path.cwd(), args.out.resolve(), args.allow_unmapped)


if __name__ == "__main__":
    raise SystemExit(main())
