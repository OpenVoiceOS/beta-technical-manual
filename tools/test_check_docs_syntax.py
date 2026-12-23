#!/usr/bin/env python3
"""Tests for `check_docs.py syntax`. Needs PyYAML: `python3 tools/test_check_docs_syntax.py`."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_docs  # noqa: E402

GOOD = {
    "python": "def f():\n    return 1\n",
    "bash": "ovos-say-to \"what time is it\"\n",
    "yaml": "jobs:\n  build:\n    runs-on: ubuntu-latest\n",
    "toml": "[project]\nname = \"x\"\n",
    "qml": "Item {\n    // it's a comment with a {\n    text: \"a } in a string\"\n}\n",
}
BAD = {
    "python": "def f(:\n    return 1\n",
    "bash": "ovos-say-to \"what time is it\n",
    "yaml": "jobs: [build\n",
    "toml": "[project\nname = \"x\"\n",
    "qml": "Item {\n    text: \"a\"\n",
}


class SyntaxCheck(unittest.TestCase):
    def check(self, text):
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "page.md"
            page.write_text(text)
            return check_docs.check_syntax([page])

    def test_valid_example_passes(self):
        for lang, body in GOOD.items():
            with self.subTest(lang):
                self.assertEqual(self.check(f"```{lang}\n{body}```\n"), (1, 0, []))

    def test_broken_example_fails(self):
        for lang, body in BAD.items():
            with self.subTest(lang):
                passed, failed, failures = self.check(f"# T\n\n```{lang}\n{body}```\n")
                self.assertEqual((passed, failed), (0, 1))
                self.assertIn(f"page.md:3: {lang} fence", failures[0])

    def test_yaml_that_is_only_text_fails(self):
        self.assertEqual(self.check("```yaml\nnot an example\n```\n")[1], 1)

    def test_indented_fence_is_checked(self):
        """A fence in a list or an admonition is indented as a whole."""
        for body, failed in ((GOOD["python"], 0), (BAD["python"], 1)):
            fence = f"```python\n{body}```\n"
            page = "1. Step\n\n" + "".join(f"    {line}\n" for line in fence.splitlines())
            self.assertEqual(self.check(page)[1], failed)

    def test_qml_wrong_closing_bracket_fails(self):
        self.assertEqual(self.check("```qml\nItem { x: (1 }\n```\n")[1], 1)

    def test_qml_open_string_fails(self):
        self.assertEqual(self.check("```qml\nItem { text: \"a }\n}\n```\n")[1], 1)

    def test_skip_next_and_other_languages_are_not_checked(self):
        page = f"<!-- docs-check: skip-next -->\n```python\n{BAD['python']}```\n\n```text\n(\n```\n"
        self.assertEqual(self.check(page), (0, 0, []))

    def test_missing_pyyaml_is_a_failure(self):
        """A check that cannot run must not report a clean page."""
        with mock.patch.dict(sys.modules, {"yaml": None}):
            passed, failed, failures = self.check(f"```yaml\n{GOOD['yaml']}```\n")
        self.assertEqual((passed, failed), (0, 1))
        self.assertIn("PyYAML", failures[0])

    def test_default_pages_are_the_pages_with_the_check_in_their_hint(self):
        with tempfile.TemporaryDirectory() as d:
            docs = Path(d)
            verify = "verify: python3 tools/check_docs.py syntax docs/a.md"
            (docs / "a.md").write_text(f"# A\n\n<!-- agent-hint\n{verify}\n-->\n")
            (docs / "b.md").write_text("# B\n")
            with mock.patch.object(check_docs, "DOCS_DIR", docs):
                self.assertEqual(check_docs.syntax_pages(), [docs / "a.md"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
