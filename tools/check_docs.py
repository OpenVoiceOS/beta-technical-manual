#!/usr/bin/env python3
"""Doc-drift checker for the OVOS Technical Manual (mkdocs-material site).

Subcommands: links, json, python-imports, signatures, packages, syntax, all

`syntax` takes page paths. Without a path it checks every page whose agent-hint
`verify:` line runs it.

Stdlib only, except that `syntax` needs PyYAML for a page with a yaml fence.
"""
from __future__ import annotations

import argparse
import ast
import fnmatch
import json
import os
import re
import subprocess
import sys
import textwrap
import tomllib
from pathlib import Path
from typing import Optional
from urllib.parse import unquote

DOCS_DIR = Path("docs")
ALLOWLIST_PATH = Path("tools/docs_checks_allowlist.yaml")

# A fence is three or more backticks or tildes, and can carry options such as title="x".
FENCE_RE = re.compile(r"^(?P<indent>[ \t]*)(?P<fence>(?P<mark>[`~])(?P=mark){2,})[ \t]*(?P<lang>[a-zA-Z0-9_-]*)[^`\n]*\n"
                      r"(?P<body>.*?)^(?P=indent)(?P=fence)(?P=mark)*[ \t]*$",
                      re.DOTALL | re.MULTILINE)
CODE_SPAN_RE = re.compile(r"(?<![\\`])(`+)(?!`).+?(?<!`)\1(?!`)")
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
IMG_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)
IMPORT_LINE_RE = re.compile(r"^\s*(?:from\s+[\w.]+\s+)?import\s", re.MULTILINE)
SKIP_NEXT_RE = re.compile(r"<!--\s*docs-check:\s*skip-next\s*-->")


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def load_allowlist() -> dict:
    """Very small YAML-ish loader for our own allowlist file (no PyYAML dep).

    Expected shape (simple, hand-authored):

        json:
          - file: docs/foo.md
            reason: "fragment example, not standalone json"
        python_imports:
          - module: my_skill
            reason: "template placeholder"
        placeholder_modules:
          - pattern: "my_*"
            reason: "the package the reader is being walked through writing"
        signatures:
          - file: docs/bar.md
            reason: "..."
    """
    if not ALLOWLIST_PATH.exists():
        return {"json": [], "python_imports": [], "signatures": []}
    try:
        import yaml  # type: ignore
        with open(ALLOWLIST_PATH) as f:
            data = yaml.safe_load(f) or {}
        data = {k: (v or []) for k, v in data.items()}
    except Exception:
        data = _naive_yaml_parse(ALLOWLIST_PATH.read_text())
    data.setdefault("json", [])
    data.setdefault("packages", [])
    data.setdefault("python_imports", [])
    data.setdefault("placeholder_modules", [])
    data.setdefault("signatures", [])
    return data


def _naive_yaml_parse(text: str) -> dict:
    """Extremely small fallback parser for our restricted allowlist schema,
    used only if PyYAML is unavailable. Handles:

        key:
          - subkey: value
            subkey2: "value"
    """
    result: dict = {}
    current_key = None
    current_item: dict | None = None
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if not line or line.strip().startswith("#"):
            continue
        if not line.startswith(" ") and line.endswith(":"):
            # close the last item of the previous key before the next key starts
            if current_item is not None and current_key:
                result[current_key].append(current_item)
            current_key = line[:-1].strip()
            result[current_key] = []
            current_item = None
            continue
        stripped = line.strip()
        if stripped.startswith("- "):
            if current_item is not None and current_key:
                result[current_key].append(current_item)
            current_item = {}
            stripped = stripped[2:]
        if ":" in stripped and current_item is not None:
            k, _, v = stripped.partition(":")
            v = v.strip().strip('"').strip("'")
            current_item[k.strip()] = v
    if current_item is not None and current_key:
        result[current_key].append(current_item)
    return result


def iter_fences(text: str):
    """Yield (lang, body, start_line) for every fenced code block."""
    for m in FENCE_RE.finditer(text):
        lang = m.group("lang") or ""
        body = m.group("body")
        start_line = text[: m.start()].count("\n") + 1
        # detect a skip-next comment immediately preceding the fence
        preceding = text[: m.start()]
        prev_line = preceding.rstrip("\n").rsplit("\n", 1)[-1] if preceding.strip() else ""
        skip = bool(SKIP_NEXT_RE.search(prev_line))
        yield lang, body, start_line, skip


def _blank(m: re.Match) -> str:
    """Spaces in place of the match, so that offsets and line numbers hold."""
    return re.sub(r"[^\n]", " ", m.group())


def slugify_heading(text: str) -> str:
    """Approximate GitHub/mkdocs-material heading slug algorithm."""
    text = re.sub(r"<[^>]+>", "", text)  # strip inline html
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)  # markdown links -> text
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text).strip()
    text = re.sub(r"\s+", "-", text)
    return text


def all_md_files():
    return sorted(DOCS_DIR.rglob("*.md"))


# ---------------------------------------------------------------------------
# Check: links
# ---------------------------------------------------------------------------

def check_links() -> tuple[int, int, list[str]]:
    failures: list[str] = []
    passed = 0

    # Precompute heading slugs per file
    headings_by_file: dict[Path, set[str]] = {}
    for f in all_md_files():
        text = f.read_text(errors="replace")
        slugs = set()
        for m in HEADING_RE.finditer(text):
            slugs.add(slugify_heading(m.group(2)))
        headings_by_file[f] = slugs

    for f in all_md_files():
        text = CODE_SPAN_RE.sub(_blank, FENCE_RE.sub(_blank, f.read_text(errors="replace")))
        links = [(m.start(), m.group(1)) for m in LINK_RE.finditer(text)]
        imgs = [(m.start(), m.group(1)) for m in IMG_RE.finditer(text)]
        for pos, target in links:
            lineno = text[:pos].count("\n") + 1
            ok, msg = _check_link(f, target, headings_by_file)
            if ok:
                passed += 1
            else:
                failures.append(f"{f}:{lineno}: link '{target}' -> {msg}")
        for pos, target in imgs:
            lineno = text[:pos].count("\n") + 1
            ok, msg = _check_image(f, target)
            if ok:
                passed += 1
            else:
                failures.append(f"{f}:{lineno}: image '{target}' -> {msg}")
    return passed, len(failures), failures


def _check_link(src: Path, target: str, headings_by_file) -> tuple[bool, str]:
    if target.startswith(("http://", "https://", "mailto:")):
        return True, ""
    if target.startswith("#"):
        anchor = target[1:]
        slugs = headings_by_file.get(src, set())
        if anchor in slugs:
            return True, ""
        return False, f"anchor #{anchor} not found in {src}"
    path_part, _, anchor = target.partition("#")
    if not path_part:
        return True, ""
    resolved = (src.parent / unquote(path_part)).resolve()
    if not resolved.exists() and src.parent.name == "snippets":
        # snippet fragments are inlined into docs/ pages before link
        # resolution, so their relative links resolve from docs/, not
        # from the snippets dir
        resolved = (src.parent.parent / unquote(path_part)).resolve()
    if not resolved.exists():
        return False, f"file not found: {path_part}"
    if anchor:
        if resolved.suffix != ".md":
            return True, ""
        slugs = headings_by_file.get(resolved)
        if slugs is None:
            text = resolved.read_text(errors="replace")
            slugs = {slugify_heading(m.group(2)) for m in HEADING_RE.finditer(text)}
            headings_by_file[resolved] = slugs
        if anchor not in slugs:
            return False, f"anchor #{anchor} not found in {path_part}"
    return True, ""


def _check_image(src: Path, target: str) -> tuple[bool, str]:
    if target.startswith(("http://", "https://")):
        return True, ""
    resolved = (src.parent / unquote(target)).resolve()
    if not resolved.exists():
        return False, f"image not found: {target}"
    return True, ""


# ---------------------------------------------------------------------------
# Check: json
# ---------------------------------------------------------------------------

def strip_jsonc_comments(s: str) -> str:
    # remove // line comments (not inside strings) - simple state machine
    out = []
    in_str = False
    str_ch = ""
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if in_str:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(s[i + 1])
                i += 2
                continue
            if c == str_ch:
                in_str = False
            i += 1
            continue
        if c in ('"', "'"):
            in_str = True
            str_ch = c
            out.append(c)
            i += 1
            continue
        if c == "/" and i + 1 < n and s[i + 1] == "/":
            while i < n and s[i] != "\n":
                i += 1
            continue
        if c == "/" and i + 1 < n and s[i + 1] == "*":
            i += 2
            while i + 1 < n and not (s[i] == "*" and s[i + 1] == "/"):
                i += 1
            i += 2
            continue
        out.append(c)
        i += 1
    # strip trailing commas
    return re.sub(r",(\s*[}\]])", r"\1", "".join(out))


def check_json(allowlist) -> tuple[int, int, list[str]]:
    failures: list[str] = []
    passed = 0
    allow_files = {a.get("file") for a in allowlist.get("json", [])}
    for f in all_md_files():
        text = f.read_text(errors="replace")
        for lang, body, lineno, skip in iter_fences(text):
            if lang.lower() not in ("json", "json5", "jsonc"):
                continue
            if skip:
                continue
            if not body.strip():
                continue
            content = body
            is_relaxed = lang.lower() in ("json5", "jsonc")
            if is_relaxed:
                content = strip_jsonc_comments(body)
            try:
                json.loads(content)
                passed += 1
                continue
            except Exception as e:
                last_err = e
            # jsonc/json5 fences may be intentional config *fragments* (a
            # snippet meant to be merged into mycroft.conf, not a standalone
            # document) - accept if wrapping in an object brace parses.
            if is_relaxed:
                try:
                    json.loads("{" + content + "}")
                    passed += 1
                    continue
                except Exception as e:
                    last_err = e
            if str(f) in allow_files:
                passed += 1
                continue
            failures.append(f"{f}:{lineno}: json fence invalid ({lang or 'json'}): {last_err}")
    return passed, len(failures), failures


# ---------------------------------------------------------------------------
# Check: syntax
# ---------------------------------------------------------------------------

def _parse_yaml(body: str) -> None:
    try:
        import yaml  # type: ignore
    except ImportError:
        raise RuntimeError("PyYAML is not installed, so the fence was not checked")
    for doc in yaml.safe_load_all(body):
        if not isinstance(doc, (dict, list)):
            raise ValueError("not a mapping or a list")


def _parse_bash(body: str) -> None:
    proc = subprocess.run(["bash", "-n"], input=body, capture_output=True, text=True,
                          env={**os.environ, "LC_ALL": "C"})
    if proc.returncode:
        raise ValueError(proc.stderr.strip().splitlines()[0])


# A comment, a string on one line, a quote that starts no such string, or a bracket.
QML_TOKEN_RE = re.compile(r"""//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|["'(){}\[\]]""", re.DOTALL)


def _parse_qml(body: str) -> None:
    """QML has no parser in Python, so only strings and bracket pairs are checked."""
    pairs = {")": "(", "}": "{", "]": "["}
    stack = []
    for m in QML_TOKEN_RE.finditer(body):
        tok = m.group()
        if tok in ('"', "'"):
            raise ValueError("string without an end")
        if tok in ("(", "{", "["):
            stack.append(tok)
        elif tok in pairs and (not stack or stack.pop() != pairs[tok]):
            raise ValueError(f"'{tok}' has no opening bracket")
    if stack:
        raise ValueError(f"'{stack[-1]}' has no closing bracket")


SYNTAX_PARSERS = {"python": ast.parse, "bash": _parse_bash, "sh": _parse_bash, "shell": _parse_bash,
                  "yaml": _parse_yaml, "toml": tomllib.loads, "qml": _parse_qml}


def syntax_pages() -> list[Path]:
    """Every page whose agent-hint `verify:` line runs the syntax check."""
    return [f for f in all_md_files()
            if re.search(r"^verify:.*check_docs\.py syntax", f.read_text(errors="replace"), re.MULTILINE)]


def check_syntax(pages: list[Path]) -> tuple[int, int, list[str]]:
    failures: list[str] = []
    passed = 0
    for f in pages:
        for lang, body, lineno, skip in iter_fences(f.read_text(errors="replace")):
            parse = SYNTAX_PARSERS.get(lang.lower())
            if parse is None or skip:
                continue
            try:
                parse(textwrap.dedent(body))
                passed += 1
            except Exception as e:
                failures.append(f"{f}:{lineno}: {lang} fence does not parse: {e}")
    return passed, len(failures), failures


# ---------------------------------------------------------------------------
# Check: python-imports
# ---------------------------------------------------------------------------

def _default_venv_py() -> str:
    """Prefer an explicit override, then the shared OVOS dev venv (local
    dev machines), falling back to whatever `python3` is currently running
    under (CI runners that pip-install straight into the job's venv)."""
    override = os.environ.get("DOCS_CHECK_PYTHON")
    if override:
        return override
    shared = os.path.expanduser("~/.venvs/ovos/bin/python")
    if os.path.exists(shared):
        return shared
    return sys.executable


VENV_PY = _default_venv_py()


def _extract_imports(body: str) -> list[tuple[str, str | None, int]]:
    """Return list of (module, attr_or_None, lineno) for top-level import lines."""
    results = []
    tree = ast.parse(textwrap.dedent(body))
    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                results.append((alias.name, None, node.lineno))
        elif isinstance(node, ast.ImportFrom):
            if node.level and node.level > 0:
                continue  # relative import, skip
            mod = node.module or ""
            for alias in node.names:
                if alias.name == "*":
                    continue
                results.append((mod, alias.name, node.lineno))
    return results


def _venv_available() -> bool:
    return os.path.exists(VENV_PY)


def _check_module_attr(module: str, attr: str | None) -> tuple[bool, str]:
    code = f"import {module}" if attr is None else f"from {module} import {attr}"
    script = f"import sys\ntry:\n    {code}\nexcept Exception as e:\n    print(f'ERR:{{type(e).__name__}}:{{e}}')\n    sys.exit(1)\nsys.exit(0)\n"
    env = dict(os.environ)
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    try:
        proc = subprocess.run([VENV_PY, "-c", script], capture_output=True, text=True, timeout=30, env=env)
    except Exception as e:
        return False, str(e)
    if proc.returncode == 0:
        return True, ""
    stderr = proc.stderr.strip()
    return False, (proc.stdout.strip() or (stderr.splitlines()[-1] if stderr else "")
                   or f"import failed (exit code {proc.returncode})")


def check_python_imports(allowlist) -> tuple[int, int, list[str]]:
    failures: list[str] = []
    passed = 0
    allow_modules = {a.get("module") for a in allowlist.get("python_imports", [])}
    # Walkthrough pages import from the package the reader is being told to
    # write. Those modules do not exist and never will, but the rest of the
    # same fence (the real base classes it subclasses) must still be checked,
    # so skip the placeholder import rather than the whole fence.
    placeholders = [p.get("pattern", "") for p in allowlist.get("placeholder_modules", [])]

    if not _venv_available():
        return 0, 0, [f"SKIPPED: venv python not found at {VENV_PY}"]

    cache: dict[tuple[str, str | None], tuple[bool, str]] = {}
    reported_by_syntax = set(syntax_pages())

    for f in all_md_files():
        text = f.read_text(errors="replace")
        for lang, body, lineno, skip in iter_fences(text):
            if lang.lower() != "python":
                continue
            if skip:
                continue
            try:
                imports = _extract_imports(body)
            except SyntaxError as e:
                # Sketches such as a bare signature are not Python. Only a fence
                # with an import has something that this check cannot read.
                if f not in reported_by_syntax and IMPORT_LINE_RE.search(body):
                    failures.append(f"{f}:{lineno}: python fence does not parse, "
                                    f"so its imports are not checked: {e}")
                continue
            for module, attr, rel_line in imports:
                if not module:
                    continue
                top = module.split(".")[0]
                if top in allow_modules or module in allow_modules:
                    passed += 1
                    continue
                if any(fnmatch.fnmatch(top, pat) for pat in placeholders if pat):
                    continue
                key = (module, attr)
                if key not in cache:
                    cache[key] = _check_module_attr(module, attr)
                ok, msg = cache[key]
                actual_line = lineno + rel_line - 1
                if ok:
                    passed += 1
                else:
                    what = module if attr is None else f"{module}.{attr}"
                    failures.append(f"{f}:{actual_line}: import '{what}' failed: {msg}")
    return passed, len(failures), failures


# ---------------------------------------------------------------------------
# Check: packages
# ---------------------------------------------------------------------------

#: pip flags whose next token is a value, not a package to look up.
_PIP_VALUE_FLAGS = {"-c", "--constraint", "-r", "--requirement", "-i", "--index-url",
                    "--extra-index-url", "-t", "--target", "--prefix", "--find-links",
                    "-f", "--python", "-p"}

PIP_INSTALL_RE = re.compile(r"^\s*(?:sudo\s+)?(?:uv\s+)?pip\d?\s+install\s+(?P<args>.+)$")


def _pip_targets(body: str):
    """Yield (package_name, rel_lineno) for every pip install in a shell fence.

    Only plain distribution names are returned. A target that is a path, a URL, a
    git ref, a requirements file or a shell variable is skipped: those are not
    names PyPI can be asked about.
    """
    for i, line in enumerate(body.splitlines(), start=1):
        line = line.split("#", 1)[0]
        m = PIP_INSTALL_RE.match(line)
        if not m:
            continue
        skip_value = False
        for tok in m.group("args").split():
            tok = tok.strip("\"'")
            if skip_value:
                skip_value = False
                continue
            if tok in _PIP_VALUE_FLAGS:
                skip_value = True
                continue
            if tok.startswith("-") or tok in (".", ".[dev]"):
                continue
            if any(c in tok for c in "/\\$<>|{}") or tok.startswith("git+"):
                continue
            name = re.split(r"[\[=<>!~;]", tok)[0].strip()
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9._-]*[A-Za-z0-9]", name or ""):
                continue
            yield name, i


def _pypi_exists(name: str) -> Optional[bool]:
    """True/False if PyPI answered, None if the network did not."""
    import urllib.error
    import urllib.request
    url = f"https://pypi.org/pypi/{name}/json"
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            return r.status == 200
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        return None
    except Exception:
        return None


def check_packages(allowlist) -> tuple[int, int, list[str]]:
    """Every `pip install <name>` in the docs must name a real PyPI project.

    Plugin IDs and repository names routinely differ from the distribution that
    provides them (the padatious pipeline plugin installs as `ovos-padatious`),
    and the docs used to tell readers to install names that 404.
    """
    failures: list[str] = []
    passed = 0
    allowed = {a.get("package") for a in allowlist.get("packages", [])}
    seen: dict[str, Optional[bool]] = {}
    offline = 0

    for f in all_md_files():
        text = f.read_text(errors="replace")
        for lang, body, lineno, skip in iter_fences(text):
            if lang.lower() not in ("bash", "sh", "shell", "console") or skip:
                continue
            for name, rel in _pip_targets(body):
                if name in allowed:
                    passed += 1
                    continue
                if name not in seen:
                    seen[name] = _pypi_exists(name)
                exists = seen[name]
                if exists is None:
                    offline += 1
                    continue
                if exists:
                    passed += 1
                else:
                    failures.append(
                        f"{f}:{lineno + rel - 1}: `pip install {name}` -> no such project on PyPI")
    if offline:
        print(f"  (note: {offline} lookup(s) skipped, PyPI unreachable)")
    return passed, len(failures), failures


# ---------------------------------------------------------------------------
# Check: signatures (best effort)
# ---------------------------------------------------------------------------

CALL_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*)\.([A-Za-z_][A-Za-z0-9_]*)\s*\(")
ASSIGN_CALL_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([A-Za-z_][A-Za-z0-9_.]*)\s*\(")


def _resolve_import_map(body: str) -> dict[str, str]:
    """Map local name -> fully qualified dotted path, for top-level imports."""
    mapping = {}
    try:
        tree = ast.parse(body)
    except SyntaxError:
        return mapping
    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                local = alias.asname or alias.name.split(".")[0]
                mapping[local] = alias.name
        elif isinstance(node, ast.ImportFrom):
            if node.level and node.level > 0:
                continue
            mod = node.module or ""
            for alias in node.names:
                if alias.name == "*":
                    continue
                local = alias.asname or alias.name
                mapping[local] = f"{mod}.{alias.name}"
    return mapping


def _check_attr_chain(dotted: str, attr: str) -> tuple[bool | None, str]:
    """Returns (True/False/None-ambiguous, msg)."""
    script = (
        "import sys\n"
        "try:\n"
        f"    import importlib\n"
        f"    parts = '{dotted}'.split('.')\n"
        "    obj = None\n"
        "    for i in range(len(parts), 0, -1):\n"
        "        try:\n"
        "            obj = importlib.import_module('.'.join(parts[:i]))\n"
        "            rest = parts[i:]\n"
        "            break\n"
        "        except Exception:\n"
        "            continue\n"
        "    else:\n"
        "        print('AMBIGUOUS: cannot import base'); sys.exit(2)\n"
        "    for r in rest:\n"
        "        obj = getattr(obj, r)\n"
        f"    ok = hasattr(obj, '{attr}')\n"
        "    print('OK' if ok else 'MISSING')\n"
        "    sys.exit(0 if ok else 1)\n"
        "except Exception as e:\n"
        "    print(f'AMBIGUOUS:{type(e).__name__}:{e}')\n"
        "    sys.exit(2)\n"
    )
    env = dict(os.environ)
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    try:
        proc = subprocess.run([VENV_PY, "-c", script], capture_output=True, text=True, timeout=30, env=env)
    except Exception as e:
        return None, str(e)
    out = proc.stdout.strip()
    if out == "OK":
        return True, ""
    if out == "MISSING":
        return False, f"attribute '{attr}' missing on {dotted}"
    return None, out or proc.stderr.strip()


def check_signatures(allowlist) -> tuple[int, int, list[str]]:
    failures: list[str] = []
    passed = 0
    if not _venv_available():
        return 0, 0, [f"SKIPPED: venv python not found at {VENV_PY}"]

    allow_files = {a.get("file") for a in allowlist.get("signatures", [])}

    for f in all_md_files():
        if str(f) in allow_files:
            continue
        text = f.read_text(errors="replace")
        for lang, body, lineno, skip in iter_fences(text):
            if lang.lower() != "python" or skip:
                continue
            import_map = _resolve_import_map(body)
            if not import_map:
                continue
            # Output comments hold reprs such as datetime.datetime(...), not calls.
            code = "\n".join("" if l.lstrip().startswith("#") else l for l in body.split("\n"))
            for m in CALL_RE.finditer(code):
                name, attr = m.group(1), m.group(2)
                base, *rest = name.split(".")
                if base not in import_map:
                    continue
                dotted = ".".join([import_map[base]] + rest)
                ok, msg = _check_attr_chain(dotted, attr)
                if ok is None:
                    continue  # ambiguous -> skip, no false positives
                if ok:
                    passed += 1
                else:
                    rel_line = code[: m.start()].count("\n") + 1
                    failures.append(f"{f}:{lineno + rel_line - 1}: {msg}")
    return passed, len(failures), failures


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _report(name: str, passed: int, failed: int, failures: list[str]) -> bool:
    print(f"\n=== {name}: {passed} passed, {failed} failed ===")
    for line in failures:
        print(f"  {line}")
    return failed == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=["links", "json", "python-imports", "signatures",
                                          "packages", "syntax", "all"])
    parser.add_argument("pages", nargs="*", type=Path, help="pages for the syntax check")
    args = parser.parse_args()
    if args.pages and args.check != "syntax":
        parser.error("only the syntax check takes pages")

    allowlist = load_allowlist()
    ok = True

    if args.check in ("links", "all"):
        p, n, fails = check_links()
        ok &= _report("links", p, n, fails)
    if args.check in ("json", "all"):
        p, n, fails = check_json(allowlist)
        ok &= _report("json", p, n, fails)
    if args.check in ("syntax", "all"):
        p, n, fails = check_syntax(args.pages or syntax_pages())
        ok &= _report("syntax", p, n, fails)
    if args.check in ("python-imports", "all"):
        p, n, fails = check_python_imports(allowlist)
        ok &= _report("python-imports", p, n, fails)
    if args.check in ("packages", "all"):
        p, n, fails = check_packages(allowlist)
        ok &= _report("packages", p, n, fails)
    if args.check in ("signatures", "all"):
        p, n, fails = check_signatures(allowlist)
        ok &= _report("signatures", p, n, fails)

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
