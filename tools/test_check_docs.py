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
                ("four backticks", "````markdown\n```python\nx = 1\n```", "````"),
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

    def test_broken_link_after_lookalike_code_fails(self):
        """Control: none of these pages puts the link inside code."""
        link = "\n[gone](gone.md)\n\n"
        for name, text in (
                ("longer closer", f"```python\na[b](c)\n````\n{link}```\nx\n```\n"),
                ("inline triple span", f"```code``` is inline\n{link}```\nx\n```\n"),
                ("stray backticks", f"A stray ` here\n{link}another ` stray\n"),
                ("escaped backticks", "\\` [gone](gone.md) \\`\n")):
            with self.subTest(name):
                passed, failed, failures = self.check(text)
                self.assertEqual((passed, failed), (0, 1))
                self.assertIn("link 'gone.md'", failures[0])


class ImportCheckReadsIndentedFences(DocsPage):
    """A fence in a list or a content tab is indented as a whole.

    `ast.parse()` rejected the indented body, and the check skipped the fence
    without a message.
    """

    def setUp(self):
        super().setUp()
        patcher = mock.patch.object(check_docs, "VENV_PY", sys.executable)
        patcher.start()
        self.addCleanup(patcher.stop)

    def check(self, text):
        self.page.write_text(text)
        return check_docs.check_python_imports({})

    def test_imports_of_indented_fence(self):
        text = "1. Step:\n\n    ```python\n    from os import path\n    ```\n"
        (_, body, _, _), = check_docs.iter_fences(text)
        self.assertEqual(check_docs._extract_imports(body), [("os", "path", 1)])

    def test_bad_import_in_indented_fence_is_reported(self):
        passed, failed, failures = self.check(
            "1. Step:\n\n    ```python\n    import json\n    import no_such_module_x\n    ```\n")
        self.assertEqual((passed, failed), (1, 1))
        self.assertIn("import 'no_such_module_x' failed", failures[0])

    def test_fence_that_does_not_parse_is_reported(self):
        passed, failed, failures = self.check("# P\n\n```python\nfrom os import (\n```\n")
        self.assertEqual((passed, failed), (0, 1))
        self.assertIn("page.md:3: python fence does not parse", failures[0])

    def test_fence_without_an_import_need_not_parse(self):
        self.assertEqual(self.check("```python\ndef f(x: str) -> dict\n```\n"), (0, 0, []))

    def test_parse_failure_of_a_syntax_page_is_left_to_the_syntax_check(self):
        hint = "<!-- agent-hint\nverify: python3 tools/check_docs.py syntax\n-->\n"
        self.assertEqual(self.check(f"{hint}\n```python\nfrom os import (\n```\n"), (0, 0, []))


if __name__ == "__main__":
    unittest.main(verbosity=2)
