#!/usr/bin/env python3
"""Compare two Git revisions of OpenRA YAML after loading and normalizing it.

The tool intentionally ignores the localized text values that changed during the
JSON5/Fluent localization port.  It reports structural and gameplay-relevant YAML
differences (for example added/removed traits or changed numeric values).

Usage:
    python3 tools/yaml_regression_check.py BASE_REV TARGET_REV
    python3 tools/yaml_regression_check.py 1.10 HEAD --paths mods/ca/rules mods/ca/weapons
    python3 tools/yaml_regression_check.py 1.10 HEAD --dump-dir /tmp/yaml-dump
    python3 tools/yaml_regression_check.py 1.10 HEAD --raw

The default compared paths are the gameplay-bearing YAML directories:
mods/ca/rules, mods/ca/weapons, mods/ca/maps and mods/ca/missions.
"""

from __future__ import annotations

import argparse
import difflib
import io
import os
import re
import subprocess
import sys
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_PATHS = [
    "mods/ca/rules",
    "mods/ca/weapons",
    "mods/ca/maps",
    "mods/ca/missions",
]

# YAML nodes that only exist for localization / display.  They are omitted from
# the canonical tree because the same information may live in JSON5 files in the
# localized revision.
LOCALIZATION_ONLY_NODES = {
    "Translations",
    "GenericName",
    "LocalizationPackage",
    "GlyphPrecache",
    "FluentMessages",
}

# Fields whose values are human-readable localization text.  Value-based
# detection (translation keys from JSON5/FTL) catches the rest.
TEXT_FIELDS = {
    "Description",
    "Strengths",
    "Weaknesses",
    "Attributes",
    "Briefing",
    "Text",
    "Title",
    "Author",
    "Categories",
    "AdditionalInfo",
    "Prefix",
    "Label",
}

TEXT_PARENTS_FOR_NAME = {"Tooltip", "TooltipExtras"}

JSON5_KEY_RE = re.compile(r'^\s*"((?:\\.|[^"\\])*)"\s*:', re.MULTILINE)
FTL_KEY_RE = re.compile(r'^(?:([A-Za-z0-9][A-Za-z0-9_-]*)|[ \t]+\.([A-Za-z0-9][A-Za-z0-9_-]*))\s*=', re.MULTILINE)
TRANSLATION_KEY_PREFIX_RE = re.compile(
    r"^(?:Actor|Chrome|Game|Hotkey|Lua|Map|Notification|Options|Player|Sys|Trait|Faction)-"
)

# Map archive fields that reference additional YAML documents inside the same
# .oramap package (map.yaml itself is always compared).
MAP_YAML_REF_FIELDS = {
    "Rules",
    "FluentMessages",
    "Sequences",
    "ModelSequences",
    "Weapons",
    "Voices",
    "Music",
    "Notifications",
}


@dataclass
class Node:
    key: str
    value: str | None = None
    children: list["Node"] = field(default_factory=list)


def _run_git(repo: Path, args: list[str]) -> str:
    return subprocess.check_output(
        ["git", "-C", str(repo), *args],
        text=True,
        encoding="utf-8",
        errors="replace",
        stderr=subprocess.DEVNULL,
    )


def _run_git_bytes(repo: Path, args: list[str]) -> bytes:
    return subprocess.check_output(
        ["git", "-C", str(repo), *args],
        stderr=subprocess.DEVNULL,
    )


def _parse_indent(line: str) -> tuple[int, str, str]:
    """Parse one OpenRA MiniYaml line, returning (level, key, value)."""
    # This mirrors MiniYaml's indent parser: tabs count as one level and four
    # spaces count as one level.
    i = 0
    level = 0
    spaces = 0
    while i < len(line):
        c = line[i]
        if c == " ":
            spaces += 1
            if spaces >= 4:
                spaces = 0
                level += 1
            i += 1
        elif c == "\t":
            level += 1
            i += 1
        else:
            break

    body = line[i:]
    value_start = -1
    comment_start = -1
    for j, c in enumerate(body):
        if value_start < 0 and c == ":":
            value_start = j + 1
        if comment_start < 0 and c == "#" and (j == 0 or body[j - 1] != "\\"):
            comment_start = j
            break

    key_end = value_start - 1 if value_start >= 0 else (comment_start if comment_start >= 0 else len(body))
    if comment_start >= 0 and value_start < 0:
        key_end = comment_start
    key = body[:key_end].strip()

    value = None
    if value_start >= 0:
        value_end = comment_start if comment_start >= 0 else len(body)
        raw = body[value_start:value_end].strip()
        if raw:
            value = raw
            if len(value) > 1:
                trim_leading = 1 if value[0] == "\\" and value[1] in " \t" else 0
                trim_trailing = 1 if value[-1] == "\\" and value[-2] in " \t" else 0
                if trim_leading or trim_trailing:
                    value = value[trim_leading:len(value) - trim_trailing]
                value = value.replace("\\#", "#")
    return level, key, value


def parse_miniyaml(text: str, name: str = "<yaml>") -> list[Node]:
    entries: list[tuple[int, str, str | None]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        level, key, value = _parse_indent(line)
        if not key and value is None:
            continue
        if not key:
            continue
        if entries and entries[-1][0] < level - 1:
            raise ValueError(f"bad indent in {name}:{lineno}")
        entries.append((level, key, value))

    root = Node("", None, [])
    stack: list[Node] = [root]
    for lineno, (level, key, value) in enumerate(entries, 1):
        while len(stack) > level + 1:
            stack.pop()
        if len(stack) != level + 1:
            raise ValueError(f"bad indent in {name}:{lineno}")
        node = Node(key, value, [])
        stack[-1].children.append(node)
        stack.append(node)
    return root.children


def merge_duplicate_nodes(nodes: list[Node]) -> list[Node]:
    """Merge duplicate keys the way MiniYaml.MergeSelfPartial does."""
    result: list[Node] = []
    indexes: dict[str, int] = {}
    for node in nodes:
        node.children = merge_duplicate_nodes(node.children)
        if node.key not in indexes:
            indexes[node.key] = len(result)
            result.append(node)
        else:
            original = result[indexes[node.key]]
            result[indexes[node.key]] = merge_values(original, node)
    return result


def merge_values(existing: Node, override: Node) -> Node:
    value = override.value if override.value is not None else existing.value
    children = merge_node_lists(existing.children, override.children)
    return Node(existing.key, value, children)


def merge_node_lists(existing: list[Node], override: list[Node]) -> list[Node]:
    """Approximate MiniYaml.MergePartial for duplicate-key children."""
    if not existing:
        return override
    if not override:
        return existing

    ret: list[Node] = []
    plain_keys: set[str] = set()

    def add(node: Node) -> None:
        if node.key.startswith("-"):
            ret.append(node)
            return
        if node.key not in plain_keys:
            plain_keys.add(node.key)
            ret.append(node)
            return

        previous_index = -1
        previous_removal_index = -1
        for i, item in enumerate(ret):
            if item.key == node.key:
                previous_index = i
            if item.key == "-" + node.key:
                previous_removal_index = i
        if previous_removal_index > previous_index:
            ret.append(node)
            return
        if previous_index >= 0:
            ret[previous_index] = merge_values(ret[previous_index], node)

    for node in existing:
        add(node)
    for node in override:
        add(node)
    return ret


def load_translation_keys(repo: Path, refs: list[str]) -> set[str]:
    """Collect keys from JSON5 and FTL files in the compared revisions."""
    files: set[str] = set()
    for ref in refs:
        for path in _run_git(repo, ["ls-tree", "-r", "--name-only", ref]).splitlines():
            if path.endswith((".json5", ".ftl")):
                files.add(path)

    keys: set[str] = set()
    for path in sorted(files):
        for ref in refs:
            try:
                text = _run_git(repo, ["show", f"{ref}:{path}"])
            except subprocess.CalledProcessError:
                continue
            if path.endswith(".json5"):
                for match in JSON5_KEY_RE.finditer(text):
                    keys.add(match.group(1).replace('\\"', '"').replace("\\\\", "\\"))
            else:
                for match in FTL_KEY_RE.finditer(text):
                    keys.add(match.group(1) or match.group(2))
    return keys


def is_translation_value(key: str, value: str | None, keys: set[str], parents: tuple[str, ...]) -> bool:
    if value is None:
        return False
    if key in TEXT_FIELDS:
        return True
    if key == "Name" and any(parent in TEXT_PARENTS_FOR_NAME for parent in parents):
        return True
    if value in keys:
        return True
    return bool(TRANSLATION_KEY_PREFIX_RE.match(value))


def canonicalize(nodes: list[Node], keys: set[str], parents: tuple[str, ...] = ()) -> list[Node]:
    result: list[Node] = []
    for node in nodes:
        if node.key in LOCALIZATION_ONLY_NODES:
            continue
        current_parents = (*parents, node.key)
        children = canonicalize(node.children, keys, current_parents)
        value = node.value
        if value is not None and is_translation_value(node.key, value, keys, parents):
            value = "<TRANSLATION>"
        result.append(Node(node.key, value, children))
    return result


def canonicalize_pair(a_nodes: list[Node], b_nodes: list[Node], keys: set[str], parents: tuple[str, ...] = ()) -> tuple[list[Node], list[Node]]:
    """Canonicalize two versions together, masking either side's translation text."""
    a_by_key = {node.key: node for node in a_nodes}
    b_by_key = {node.key: node for node in b_nodes}
    a_out: list[Node] = []
    b_out: list[Node] = []
    seen: set[str] = set()

    for node in a_nodes:
        key = node.key
        if key in seen:
            continue
        seen.add(key)
        if key in LOCALIZATION_ONLY_NODES:
            continue
        other = b_by_key.get(key)
        if other is None:
            a_children = canonicalize(node.children, keys, (*parents, key))
            value = node.value
            if value is not None and is_translation_value(key, value, keys, parents):
                value = "<TRANSLATION>"
            a_out.append(Node(key, value, a_children))
            continue
        a_node, b_node = _canonical_node_pair(node, other, keys, parents)
        a_out.append(a_node)
        b_out.append(b_node)

    for node in b_nodes:
        key = node.key
        if key in seen:
            continue
        seen.add(key)
        if key in LOCALIZATION_ONLY_NODES:
            continue
        b_children = canonicalize(node.children, keys, (*parents, key))
        value = node.value
        if value is not None and is_translation_value(key, value, keys, parents):
            value = "<TRANSLATION>"
        b_out.append(Node(key, value, b_children))

    return a_out, b_out


def _canonical_node_pair(a: Node, b: Node, keys: set[str], parents: tuple[str, ...]) -> tuple[Node, Node]:
    current_parents = (*parents, a.key)
    a_children, b_children = canonicalize_pair(a.children, b.children, keys, current_parents)
    a_value, b_value = a.value, b.value
    if a_value != b_value and is_translatable_pair(a.key, a_value, b_value, keys, parents):
        a_value = "<TRANSLATION>"
        b_value = "<TRANSLATION>"
    return Node(a.key, a_value, a_children), Node(b.key, b_value, b_children)


def is_translatable_pair(key: str, a_value: str | None, b_value: str | None, keys: set[str], parents: tuple[str, ...]) -> bool:
    return (
        is_translation_value(key, a_value, keys, parents)
        or is_translation_value(key, b_value, keys, parents)
    )


def serialize(nodes: list[Node], level: int = 0) -> str:
    lines: list[str] = []
    for node in nodes:
        line = "\t" * level + node.key + ":"
        if node.value is not None:
            line += " " + node.value.replace("#", "\\#")
        lines.append(line)
        if node.children:
            lines.append(serialize(node.children, level + 1).rstrip("\n"))
    return "\n".join(line for line in lines if line) + ("\n" if lines else "")


def referenced_map_yaml(members: dict[str, str]) -> set[str]:
    """Return YAML members referenced by map.yaml's Rules/Sequences/etc. fields."""
    if "map.yaml" not in members:
        return set()
    nodes = merge_duplicate_nodes(parse_miniyaml(members["map.yaml"], "map.yaml"))
    refs: set[str] = set()
    for node in nodes:
        if node.key not in MAP_YAML_REF_FIELDS or not node.value:
            continue
        for value in node.value.split(","):
            name = value.strip()
            if name and name in members and name.endswith((".yaml", ".yml")):
                refs.add(name)
    return refs


def list_yaml_files(repo: Path, ref: str, paths: list[str]) -> set[str]:
    args = ["ls-tree", "-r", "--name-only", ref, "--", *paths]
    return {p for p in _run_git(repo, args).splitlines() if p.endswith((".yaml", ".yml"))}


def list_map_files(repo: Path, ref: str, paths: list[str]) -> set[str]:
    args = ["ls-tree", "-r", "--name-only", ref, "--", *paths]
    return {p for p in _run_git(repo, args).splitlines() if p.endswith(".oramap")}


def read_yaml(repo: Path, ref: str, path: str) -> str:
    return _run_git(repo, ["show", f"{ref}:{path}"])


def read_oramap_yaml(repo: Path, ref: str, path: str) -> dict[str, str]:
    data = _run_git_bytes(repo, ["show", f"{ref}:{path}"])
    result: dict[str, str] = {}
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for name in archive.namelist():
            # Ignore macOS AppleDouble resource-fork stubs and archive metadata.
            if name.startswith("__MACOSX/") or os.path.basename(name).startswith("._"):
                continue
            if name.endswith((".yaml", ".yml")):
                result[name] = archive.read(name).decode("utf-8-sig")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("base", help="base git revision")
    parser.add_argument("target", help="target git revision")
    parser.add_argument("--paths", nargs="+", default=DEFAULT_PATHS, help="files or directories to compare")
    parser.add_argument("--dump-dir", help="write normalized serialized YAML under DIR/<rev>/...")
    parser.add_argument("--raw", action="store_true", help="compare normalized YAML without removing translation text")
    parser.add_argument("--repo", default=".", help="git repository root")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    keys = load_translation_keys(repo, [args.base, args.target]) if not args.raw else set()

    base_files = list_yaml_files(repo, args.base, args.paths)
    target_files = list_yaml_files(repo, args.target, args.paths)
    all_files = sorted(base_files | target_files)
    base_maps = list_map_files(repo, args.base, args.paths)
    target_maps = list_map_files(repo, args.target, args.paths)
    all_maps = sorted(base_maps | target_maps)

    differences = 0
    normalized: dict[str, dict[str, str]] = {}
    for path in all_files:
        parsed: dict[str, list[Node]] = {}
        for label, ref, files in (("base", args.base, base_files), ("target", args.target, target_files)):
            if path not in files:
                continue
            try:
                nodes = parse_miniyaml(read_yaml(repo, ref, path), f"{ref}:{path}")
            except ValueError as exc:
                print(f"ERROR: {exc}", file=sys.stderr)
                return 2
            parsed[label] = merge_duplicate_nodes(nodes)

        rendered: dict[str, str] = {}
        if not args.raw and "base" in parsed and "target" in parsed:
            a_nodes, b_nodes = canonicalize_pair(parsed["base"], parsed["target"], keys)
            rendered["base"] = serialize(a_nodes)
            rendered["target"] = serialize(b_nodes)
        else:
            for label, nodes in parsed.items():
                if not args.raw:
                    nodes = canonicalize(nodes, keys)
                rendered[label] = serialize(nodes)
        normalized[path] = rendered

        if args.dump_dir:
            for label, ref in (("base", args.base), ("target", args.target)):
                if label in rendered:
                    out = Path(args.dump_dir) / label / path
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_text(rendered[label], encoding="utf-8")

        base_text = rendered.get("base")
        target_text = rendered.get("target")
        if base_text == target_text:
            continue
        differences += 1
        print(f"### {path}")
        if base_text is None:
            print("only in target")
        elif target_text is None:
            print("only in base")
        else:
            diff = difflib.unified_diff(
                base_text.splitlines(),
                target_text.splitlines(),
                fromfile=f"{args.base}:{path}",
                tofile=f"{args.target}:{path}",
                lineterm="",
            )
            print("\n".join(diff))

    # Map packages (.oramap) are zip containers with their own YAML documents.
    checked_maps = 0
    for map_path in all_maps:
        base_members: dict[str, str] = {}
        target_members: dict[str, str] = {}
        if map_path in base_maps:
            base_members = read_oramap_yaml(repo, args.base, map_path)
        if map_path in target_maps:
            target_members = read_oramap_yaml(repo, args.target, map_path)

        members_to_check = {"map.yaml"}
        for members in (base_members, target_members):
            if not members:
                continue
            try:
                members_to_check |= referenced_map_yaml(members)
            except ValueError as exc:
                print(f"ERROR: {map_path}: {exc}", file=sys.stderr)
                return 2

        for member in sorted(members_to_check):
            checked_maps += 1
            display = f"{map_path}::{member}"
            rendered = {}
            parsed = {}
            for label, members in (("base", base_members), ("target", target_members)):
                if member not in members:
                    continue
                try:
                    nodes = parse_miniyaml(members[member], f"{display}:{label}")
                except ValueError as exc:
                    print(f"ERROR: {exc}", file=sys.stderr)
                    return 2
                parsed[label] = merge_duplicate_nodes(nodes)
            if not args.raw and "base" in parsed and "target" in parsed:
                a_nodes, b_nodes = canonicalize_pair(parsed["base"], parsed["target"], keys)
                rendered["base"] = serialize(a_nodes)
                rendered["target"] = serialize(b_nodes)
            else:
                for label, nodes in parsed.items():
                    if not args.raw:
                        nodes = canonicalize(nodes, keys)
                    rendered[label] = serialize(nodes)

            if args.dump_dir:
                for label in ("base", "target"):
                    if label in rendered:
                        out = Path(args.dump_dir) / label / map_path / member
                        out.parent.mkdir(parents=True, exist_ok=True)
                        out.write_text(rendered[label], encoding="utf-8")

            base_text = rendered.get("base")
            target_text = rendered.get("target")
            if base_text == target_text:
                continue
            differences += 1
            print(f"### {display}")
            if base_text is None:
                print("only in target")
            elif target_text is None:
                print("only in base")
            else:
                diff = difflib.unified_diff(
                    base_text.splitlines(),
                    target_text.splitlines(),
                    fromfile=f"{args.base}:{display}",
                    tofile=f"{args.target}:{display}",
                    lineterm="",
                )
                print("\n".join(diff))

    if differences:
        print(f"\n{differences} YAML document(s) differ after normalization.")
        return 1
    print(f"No YAML differences after normalization ({len(all_files)} loose files and {checked_maps} map YAML documents checked).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
