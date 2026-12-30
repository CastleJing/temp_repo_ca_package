#!/usr/bin/env python3
"""Check translation placeholders against English sources and C# call arguments.

The checker is intentionally static: it scans JSON5 language tables and the
C# calls that format them.  It reports:
  * placeholders in a translation that differ from the English source
  * keys passed to Game.Translate / TextNotificationsManager.* whose argument
    names differ from the English placeholder names
  * C# translation calls that have no matching English key

Usage:
  python3 tools/check_translation_placeholders.py
  python3 tools/check_translation_placeholders.py --json
"""
from __future__ import annotations

import argparse
import json
import json5
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CALL_RE = re.compile(
    r"\b(?:Game\.Translate|TextNotificationsManager\.AddSystemLine|"
    r"TextNotificationsManager\.AddFeedbackLine|"
    r"TextNotificationsManager\.AddPlayerJoinedLine|"
    r"TextNotificationsManager\.AddPlayerLeftLine)\s*\("
)
PLACEHOLDER_RE = re.compile(r"\{([A-Za-z_][A-Za-z0-9_-]*|\d+)\}")
STRING_RE = re.compile(r'^@?"((?:[^"\\]|\\.)*)"$')
IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
CONST_RE = re.compile(r"\b(?:const|static\s+readonly|readonly)\s+string\s+(\w+)\s*=\s*\"((?:[^\"\\]|\\.)*)\"")
CS_DIRS = [
    ROOT / "engine/OpenRA.Game",
    ROOT / "engine/OpenRA.Mods.Common",
    ROOT / "engine/OpenRA.Mods.Cnc",
    ROOT / "engine/OpenRA.Mods.CA",
    ROOT / "OpenRA.Mods.CA",
]


def unquote(text: str) -> str | None:
    m = STRING_RE.match(text.strip())
    if not m:
        return None
    s = m.group(1)
    # C# keys in this codebase are plain identifiers/ASCII; handle the escapes
    # that occur in translation keys without a full C# parser.
    return s.replace('\\"', '"').replace("\\\\", "\\")


def placeholders(text: str) -> Counter:
    return Counter(PLACEHOLDER_RE.findall(text))


def load_cs_files() -> list[Path]:
    files = []
    for base in CS_DIRS:
        if not base.exists():
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in ("bin", "obj", ".git")]
            files.extend(Path(dirpath) / f for f in filenames if f.endswith(".cs"))
    return files


def split_call_args(call: str) -> list[str] | None:
    """Split the top-level arguments of a C# call, including nested calls."""
    start = call.find("(")
    end = call.rfind(")")
    if start < 0 or end <= start:
        return None
    body = call[start + 1:end]
    args, current = [], []
    depth = 0
    quote = None
    escaped = False
    for ch in body:
        if quote:
            current.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = None
            continue
        if ch in ('"', "'"):
            quote = ch
            current.append(ch)
        elif ch in "([{":
            depth += 1
            current.append(ch)
        elif ch in ")]}":
            depth -= 1
            current.append(ch)
        elif ch == "," and depth == 0:
            args.append("".join(current).strip())
            current = []
        else:
            current.append(ch)
    if current or body.strip():
        args.append("".join(current).strip())
    return args


def resolve_keys(expr: str, consts: dict[str, str]) -> list[str]:
    """Resolve string literal(s) or file-local key constants in an expression."""
    expr = expr.strip()
    literal = unquote(expr)
    if literal is not None:
        return [literal]
    if IDENT_RE.match(expr):
        return [consts[expr]] if expr in consts else []
    # Handle common C# ternaries such as `pause ? GamePaused : GameUnpaused`.
    found = []
    for ident in re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", expr):
        if ident in consts:
            found.append(consts[ident])
    return sorted(set(found))


def resolve_arg_name(expr: str, consts: dict[str, str]) -> str | None:
    expr = expr.strip()
    literal = unquote(expr)
    if literal is not None:
        return literal
    if IDENT_RE.match(expr) and expr in consts:
        return consts[expr]
    return None


def scan_code():
    """Return (key -> list of (arg_names, source_file)), plus missing keys."""
    code_calls = defaultdict(list)
    for path in load_cs_files():
        source = path.read_text(encoding="utf-8", errors="ignore")
        consts = {m.group(1): unquote('"' + m.group(2) + '"') for m in CONST_RE.finditer(source)}
        for m in CALL_RE.finditer(source):
            # Find the matching closing parenthesis, respecting strings/scopes.
            i = source.find("(", m.start())
            depth = 0
            quote = None
            escaped = False
            end = None
            for j in range(i, len(source)):
                ch = source[j]
                if quote:
                    if escaped:
                        escaped = False
                    elif ch == "\\":
                        escaped = True
                    elif ch == quote:
                        quote = None
                    continue
                if ch in ('"', "'"):
                    quote = ch
                elif ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                    if depth == 0:
                        end = j
                        break
            if end is None:
                continue
            args = split_call_args(source[m.start():end + 1])
            if not args:
                continue
            keys = resolve_keys(args[0], consts)
            if not keys:
                continue
            # Only pairs `"name", value` are argument names.  Calls using a
            # dictionary / params array (e.g. `Game.Translate(key, args)`) are
            # intentionally skipped.
            arg_names = []
            if len(args) >= 3 and (len(args) - 1) % 2 == 0:
                for idx in range(1, len(args), 2):
                    name = resolve_arg_name(args[idx], consts)
                    if name is None:
                        arg_names = None
                        break
                    arg_names.append(name)
            elif len(args) == 1:
                arg_names = []
            else:
                arg_names = None
            if arg_names is None:
                continue
            for key in keys:
                code_calls[key].append((sorted(set(arg_names)), path.relative_to(ROOT).as_posix()))
    return code_calls


def language_groups():
    """Yield (source_path, {language: path}) for all supported tables."""
    groups = []
    engine_dir = ROOT / "engine/mods/common/languages"
    if (engine_dir / "en.json5").exists():
        groups.append((engine_dir / "en.json5", {
            "zh": engine_dir / "zh.json5",
            "ru": engine_dir / "ru.json5",
        }))
    for en_path in sorted((ROOT / "mods/ca/languages").glob("*-en.json5")):
        groups.append((en_path, {
            "zh": en_path.with_name(en_path.name.replace("-en.json5", "-zh.json5")),
            "ru": en_path.with_name(en_path.name.replace("-en.json5", "-ru.json5")),
        }))
    hack_dir = ROOT / "mods/ca/hack/languages"
    if (hack_dir / "hack-en.json5").exists():
        groups.append((hack_dir / "hack-en.json5", {
            "zh": hack_dir / "hack-zh.json5",
            "ru": hack_dir / "hack-ru.json5",
        }))
    for en_path in [
        ROOT / "engine/mods/common-content/languages/modcontent_en.json5",
        ROOT / "mods/ca-content/languages/modcontent_en.json5",
    ]:
        if en_path.exists():
            groups.append((en_path, {
                "zh": en_path.with_name(en_path.name.replace("_en.json5", "_zh.json5")),
                "ru": en_path.with_name(en_path.name.replace("_en.json5", "_ru.json5")),
            }))
    return groups



def collect_usage_text() -> str:
    """Collect source/YAML text used to flag obviously unreferenced keys."""
    chunks = []
    for base in CS_DIRS + [ROOT / "engine/mods/common", ROOT / "mods/ca"]:
        if not base.exists():
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in ("bin", "obj", ".git")]
            for filename in filenames:
                if not filename.endswith((".cs", ".yaml", ".yml")):
                    continue
                try:
                    chunks.append((Path(dirpath) / filename).read_text(encoding="utf-8", errors="ignore"))
                except OSError:
                    pass
    return "\n".join(chunks)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    parser.add_argument("--active-only", action="store_true", help="skip placeholder findings whose key is not referenced in source/YAML")
    args = parser.parse_args()

    translations = {}  # key -> en value
    for en_path, targets in language_groups():
        if not en_path.exists():
            continue
        en = json5.load(open(en_path, encoding="utf-8-sig"))
        for lang, path in targets.items():
            if not path.exists():
                continue
            trans = json5.load(open(path, encoding="utf-8-sig"))
            for key, value in trans.items():
                if not isinstance(value, str):
                    continue
                en_value = en.get(key)
                if en_value is None:
                    continue
                en_ph = placeholders(en_value)
                tr_ph = placeholders(value)
                if set(tr_ph) != set(en_ph):
                    translations.setdefault(key, []).append({
                        "file": path.relative_to(ROOT).as_posix(),
                        "language": lang,
                        "source": en_value,
                        "translation": value,
                        "english_placeholders": sorted(en_ph.elements()),
                        "translation_placeholders": sorted(tr_ph.elements()),
                        "kind": "placeholder_set",
                    })
                elif tr_ph != en_ph:
                    translations.setdefault(key, []).append({
                        "file": path.relative_to(ROOT).as_posix(),
                        "language": lang,
                        "source": en_value,
                        "translation": value,
                        "english_placeholders": sorted(en_ph.elements()),
                        "translation_placeholders": sorted(tr_ph.elements()),
                        "kind": "placeholder_count",
                    })

    usage_text = collect_usage_text()
    code_calls = scan_code()
    code_findings = []
    missing_keys = []
    # Build a complete English-key index for code-call checking.
    en_index = {}
    for en_path, _targets in language_groups():
        if not en_path.exists():
            continue
        for key, value in json5.load(open(en_path, encoding="utf-8-sig")).items():
            if isinstance(value, str):
                en_index[key] = value
    for key, calls in sorted(code_calls.items()):
        if key not in en_index:
            # Constants such as "{0} minute{1} remaining." are format
            # templates, not translation-table keys.
            if re.fullmatch(r"[A-Za-z][A-Za-z0-9_.-]*", key):
                missing_keys.append({"key": key, "calls": calls})
            continue
        expected = set(placeholders(en_index[key]))
        for arg_names, source_file in calls:
            if set(arg_names) != expected:
                code_findings.append({
                    "key": key,
                    "file": source_file,
                    "code_args": arg_names,
                    "english_placeholders": sorted(expected),
                    "source": en_index[key],
                })

    for key, findings in translations.items():
        for finding in findings:
            finding["referenced"] = key in usage_text

    result = {
        "translation_placeholder_findings": {
            key: findings for key, findings in sorted(translations.items())
            if not args.active_only or any(f["referenced"] for f in findings)
        },
        "code_argument_findings": code_findings,
        "code_keys_missing_from_english": missing_keys,
        "code_call_count": sum(len(v) for v in code_calls.values()),
        "checked_translation_keys": len(en_index),
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"English translation keys: {len(en_index)}; code calls parsed: {result['code_call_count']}")
        print(f"\n== Code argument mismatches ({len(code_findings)}) ==")
        for f in code_findings:
            print(f"{f['key']} [{f['file']}] code args={f['code_args']} English placeholders={f['english_placeholders']}")
        print(f"\n== Code keys missing from English ({len(missing_keys)}) ==")
        for f in missing_keys:
            print(f"{f['key']} calls={f['calls']}")
        print(f"\n== Translation placeholder differences ({len(result['translation_placeholder_findings'])}) ==")
        for key, findings in result["translation_placeholder_findings"].items():
            for f in findings:
                print(f"{key} [{f['language']} {f['file']}] {f['kind']}: "
                      f"en={f['english_placeholders']} -> {f['translation_placeholders']}"
                      + ("" if f.get("referenced") else " [unreferenced]"))
        print("\nNote: keys without a literal/constant first argument or with a "
              "dictionary/params-array argument are skipped by the static call scan.")
    displayed = result["translation_placeholder_findings"]
    return 1 if code_findings or missing_keys or displayed else 0


if __name__ == "__main__":
    raise SystemExit(main())
