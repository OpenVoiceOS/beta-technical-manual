#!/usr/bin/env python3
"""Tests for tools/check_docs.py. Stdlib only: `python3 tools/test_check_docs.py`.

Each test states the defect it holds shut. A test of a defect fails against the
version of the script that carries it. The rest are controls, and pass on both
versions.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_docs  # noqa: E402

ALLOWLIST = """\
json: []

python_imports:
  - module: first_module
    reason: "first"
  - module: last_module
    reason: >
      folded reason
placeholder_modules:
  - pattern: "my_*"
    reason: "first"
  - pattern: "last_pattern"
    reason: "last"
"""


class FallbackParserKeepsTheLastItem(unittest.TestCase):
    """Without PyYAML, the fallback parser must keep every item of every key.

    The parser closed an item only when the next item started, so the last
    item of each key was lost when the next key started. The import check
    then ran on a module that the allowlist names.
    """

    def test_last_item_of_each_key(self):
        data = check_docs._naive_yaml_parse(ALLOWLIST)
        self.assertEqual([a["module"] for a in data["python_imports"]],
                         ["first_module", "last_module"])
        self.assertEqual([a["pattern"] for a in data["placeholder_modules"]],
                         ["my_*", "last_pattern"])


class ImportFailureKeepsTheReason(unittest.TestCase):
    """A failed import must report the error that the import raised.

    The probe prints the error on stdout and exits 1 with an empty stderr.
    An operator precedence error replaced that text with "import failed".
    """

    def setUp(self):
        self._venv_py = check_docs.VENV_PY
        check_docs.VENV_PY = sys.executable

    def tearDown(self):
        check_docs.VENV_PY = self._venv_py

    def test_missing_module_reason(self):
        ok, msg = check_docs._check_module_attr("no_such_module_for_check_docs", None)
        self.assertFalse(ok)
        self.assertIn("ModuleNotFoundError", msg)

    def test_existing_module_passes(self):
        """Control: a module of the standard library imports."""
        self.assertEqual(check_docs._check_module_attr("json", "loads"), (True, ""))


class DocsPage(unittest.TestCase):
    """Run a check on a manual that has one page."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.page = Path(tmp.name) / "page.md"
        patcher = mock.patch.object(check_docs, "DOCS_DIR", Path(tmp.name))
        patcher.start()
        self.addCleanup(patcher.stop)


class LinkCheckIgnoresCode(DocsPage):
    """Code such as `plugins[name](config=cfg)` is not a Markdown link."""

    CODE = "engine = plugins[name](config=cfg)\n![x](no.png)\n"

    def check(self, text):
        self.page.write_text(text)
        return check_docs.check_links()

    def test_fences(self):
        for name, opener, closer in (
                ("backticks", "```python", "```"),
                ("title", '```python title="a.py"', "```"),
                ("four backticks", "````markdown\n```python", "```\n````"),
                ("tildes", "~~~python", "~~~")):
            with self.subTest(name):
                self.assertEqual(self.check(f"# P\n\n{opener}\n{self.CODE}{closer}\n"), (0, 0, []))

    def test_indented_fence(self):
        text = '=== "Tab"\n\n    ```python\n    plugins[name](config=cfg)\n    ```\n'
        self.assertEqual(self.check(text), (0, 0, []))

    def test_inline_code_span(self):
        text = "Call `plugins[name](config=cfg)` or ``a ` [b](c)``.\n"
        self.assertEqual(self.check(text), (0, 0, []))

    def test_broken_link_next_to_code_fails(self):
        """Control for the fences: prose between and after them is still read."""
        text = ('```yaml title="a.yml"\na: 1\n```\n\n[gone](gone.md) and [`code`](lost.md)\n\n'
                "```bash\nls\n```\n")
        passed, failed, failures = self.check(text)
        self.assertEqual((passed, failed), (0, 2))
        self.assertIn("page.md:5: link 'gone.md'", failures[0])
        self.assertIn("page.md:5: link 'lost.md'", failures[1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
