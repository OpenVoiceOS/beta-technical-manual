#!/usr/bin/env python3
"""Tests for tools/build_main_sync.py. Needs PyYAML: `python3 tools/test_main_sync.py`."""
from __future__ import annotations

import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_main_sync  # noqa: E402

MKDOCS = """\
site_name: Manual
site_url: https://openvoiceos.github.io/beta-technical-manual/
repo_name: OpenVoiceOS/beta-technical-manual
repo_url: https://github.com/OpenVoiceOS/beta-technical-manual
edit_uri: edit/master/docs/

plugins:
  - search
  # a comment that stays
  - redirects:
      redirect_maps:
        gone.md: page.md

markdown_extensions:
  - pymdownx.emoji:
      emoji_index: !!python/name:material.extensions.emoji.twemoji
"""

MKDOCS_MAIN = """\
site_name: Manual
site_url: https://openvoiceos.github.io/ovos-technical-manual/
repo_name: OpenVoiceOS/ovos-technical-manual
repo_url: https://github.com/OpenVoiceOS/ovos-technical-manual
edit_uri: edit/master/docs/

plugins:
  - search
  # a comment that stays
  - redirects:
      redirect_maps:
        gone.md: page.md
        001-page.md: page.md

markdown_extensions:
  - pymdownx.emoji:
      emoji_index: !!python/name:material.extensions.emoji.twemoji
"""

PAGE = """\
# Page

!!! warning "Alpha channel only"
    ## Prerelease part

    Only the prerelease has this.

```bash
pip install --pre ovos-example
```
"""

PAGE_STRIPPED = """\
# Page

```bash
pip install ovos-example
```
"""

README = "# Manual\n\nThis is the beta manual.\n"
REPLACEMENTS = [("README.md", "the beta manual", "the stable manual")]

MAP = """\
redirects:
  001-page.md: page.md
  index.md: index.md
unmapped:
  990-old.md: "An old subject."
"""


def fixture(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


class Build(unittest.TestCase):
    """The whole build, on a repository of two pages."""

    def build(self, allow_unmapped: bool, **files: str):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        source, out = Path(tmp.name, "source"), Path(tmp.name, "out")
        fixture(source, {
            "mkdocs.yml": MKDOCS,
            "docs/index.md": "# Home\n\n[Page](page.md)\n",
            "docs/page.md": PAGE,
            "README.md": README,
            "tools/main_manual_redirects.yaml": MAP,
            "tools/main_manual_pages.txt": "001-page.md\n990-old.md\nindex.md\n",
            **files,
        })
        subprocess.run(["git", "init", "-q"], cwd=source, check=True)
        subprocess.run(["git", "add", "-A"], cwd=source, check=True)
        fixture(source, {"untracked.txt": "not part of the manual\n"})
        report = io.StringIO()
        with contextlib.redirect_stdout(report):
            code = build_main_sync.build(source, out, allow_unmapped, REPLACEMENTS)
        return code, report.getvalue(), source, out

    def test_the_tree_is_stripped_and_points_at_the_main_manual(self):
        code, report, source, out = self.build(allow_unmapped=True)
        self.assertEqual(report, "pages in: 2\npages out: 2\nredirects written: 1\n"
                                 "old pages unmapped: 1\nproblems: 0\n")
        self.assertEqual(code, 0)
        self.assertEqual((out / "docs/page.md").read_text(), PAGE_STRIPPED)
        self.assertEqual((out / "mkdocs.yml").read_text(), MKDOCS_MAIN)
        self.assertEqual((out / "README.md").read_text(), "# Manual\n\nThis is the stable manual.\n")
        self.assertFalse((out / "untracked.txt").exists())
        self.assertEqual((source / "docs/page.md").read_text(), PAGE)

    def test_an_unmapped_page_fails_without_the_flag(self):
        code, report, _source, _out = self.build(allow_unmapped=False)
        self.assertEqual(code, 1)
        self.assertEqual(report.splitlines()[0], "old page 990-old.md: unmapped")
        self.assertIn("problems: 1\n", report)

    def test_a_link_to_an_anchor_that_the_strip_removes_fails(self):
        code, report, _source, _out = self.build(
            allow_unmapped=True,
            **{"docs/index.md": "# Home\n\n[Part](page.md#prerelease-part)\n",
               "docs/page.md": '# Page\n\n!!! warning "Alpha channel only"\n    Text.\n\n'
                               "## Prerelease part\n"})
        self.assertEqual((code, report.splitlines()[-1]), (0, "problems: 0"))
        code, report, _source, _out = self.build(
            allow_unmapped=True,
            **{"docs/index.md": "# Home\n\n[Part](page.md#prerelease-part)\n",
               "docs/page.md": '# Page\n\n!!! warning "Alpha channel only"\n    Text.\n'})
        self.assertEqual(code, 1)
        self.assertEqual(report.splitlines()[0],
                         "docs/index.md:3: link 'page.md#prerelease-part' -> "
                         "anchor #prerelease-part not found in page.md")

    def test_another_spelling_of_the_marker_fails(self):
        code, report, _source, _out = self.build(
            allow_unmapped=True,
            **{"docs/page.md": '# Page\n\n!!! note "Alpha only"\n    Text.\n'})
        self.assertEqual(code, 1)
        self.assertEqual(report.splitlines()[0],
                         'docs/page.md:3: another spelling of the marker: "Alpha only"')

    def test_a_directory_with_content_is_refused(self):
        _code, _report, source, out = self.build(allow_unmapped=True)
        with self.assertRaisesRegex(SystemExit, "the directory is not empty"):
            build_main_sync.build(source, out, True)


class Verify(unittest.TestCase):
    """Each problem that verify reports, on a tree made to hold it."""

    def verify(self, files: dict[str, str], redirects=None, unmapped=None,
               old_pages=()) -> list[str]:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = Path(tmp.name)
        fixture(out, {"mkdocs.yml": MKDOCS_MAIN, "README.md": "# Manual\n",
                      "docs/page.md": "# Page\n", **files})
        return build_main_sync.verify(out, redirects or {}, unmapped or {},
                                      list(old_pages), False)

    def test_a_sound_tree_has_no_problem(self):
        self.assertEqual(self.verify({}), [])

    def test_a_target_that_does_not_exist(self):
        self.assertEqual(
            self.verify({}, redirects={"old.md": "absent.md"}),
            ["redirect old.md -> absent.md: target does not exist"])

    def test_a_target_of_mkdocs_yml_that_does_not_exist(self):
        text = MKDOCS_MAIN.replace("gone.md: page.md", "gone.md: absent.md")
        self.assertEqual(
            self.verify({"mkdocs.yml": text}),
            ["redirect gone.md -> absent.md: target does not exist"])

    def test_a_source_that_is_a_real_page(self):
        self.assertEqual(
            self.verify({"docs/001-page.md": "# Old\n"}),
            ["redirect 001-page.md -> page.md: the source is a real page"])

    def test_an_old_page_with_no_entry(self):
        self.assertEqual(
            self.verify({}, old_pages=["lost.md"]),
            ["old page lost.md: no entry in tools/main_manual_redirects.yaml"])

    def test_a_marker_an_include_and_a_prerelease_install_that_survive(self):
        self.assertEqual(
            self.verify({
                "docs/a.md": '!!! warning "Alpha channel only"\n    Text.\n',
                "docs/b.md": '--8<-- "snippets/alpha-only.md"\n',
                "docs/snippets/install.md": 'pip install "ovos-core>=2.0.0a1"\n',
                "docs/snippets/alpha-only.md": '!!! warning "Alpha channel only"\n    `--pre`\n',
            }),
            ["docs/a.md:1: alpha marker survives",
             "docs/b.md:1: alpha snippet include survives",
             'docs/snippets/install.md:1: asks for a prerelease: pip install "ovos-core>=2.0.0a1"'])


    def test_a_line_that_names_the_beta_manual(self):
        entry = "[beta-technical-manual](https://github.com/OpenVoiceOS/beta-technical-manual)"
        self.assertEqual(
            self.verify({
                "README.md": "# Manual\n\nSee beta-technical-manual.\n",
                "mkdocs.yml": MKDOCS_MAIN + "repo: beta-technical-manual\n",
                "docs/ecosystem-index.md": f"{entry}\n{entry} and beta-technical-manual\n",
                "docs/other.md": f"{entry}\n",
            }),
            [f"mkdocs.yml:{len(MKDOCS_MAIN.splitlines()) + 1}: names beta-technical-manual: "
             "repo: beta-technical-manual",
             "README.md:3: names beta-technical-manual: See beta-technical-manual.",
             f"docs/ecosystem-index.md:2: names beta-technical-manual: "
             f"{entry} and beta-technical-manual",
             f"docs/other.md:1: names beta-technical-manual: {entry}"])


class ReplaceText(unittest.TestCase):
    def replace(self, text: str) -> str:
        with tempfile.TemporaryDirectory() as tmp:
            fixture(Path(tmp), {"README.md": text})
            build_main_sync.replace_text(Path(tmp), [("README.md", "old", "new")])
            return Path(tmp, "README.md").read_text()

    def test_one_match_is_replaced(self):
        self.assertEqual(self.replace("an old line\n"), "an new line\n")

    def test_no_match_stops_the_build(self):
        with self.assertRaises(SystemExit) as stop:
            self.replace("a line\n")
        self.assertEqual(str(stop.exception), "README.md: expected 'old' once, found it 0 times")

    def test_two_matches_stop_the_build(self):
        with self.assertRaises(SystemExit) as stop:
            self.replace("old old\n")
        self.assertEqual(str(stop.exception), "README.md: expected 'old' once, found it 2 times")


class EditMkdocs(unittest.TestCase):
    def test_exact_text(self):
        self.assertEqual(build_main_sync.edit_mkdocs(MKDOCS, {"001-page.md": "page.md"}),
                         MKDOCS_MAIN)
        self.assertEqual(build_main_sync.redirect_entries(MKDOCS_MAIN),
                         [("gone.md", "page.md"), ("001-page.md", "page.md")])

    def test_a_missing_setting_stops_the_build(self):
        with self.assertRaisesRegex(SystemExit, "expected one `repo_url:` line, found 0"):
            build_main_sync.edit_mkdocs(MKDOCS.replace("repo_url:", "repo_link:"), {})


if __name__ == "__main__":
    unittest.main(verbosity=2)
