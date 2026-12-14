#!/usr/bin/env python3
"""Module 19 — an offline plugin / marketplace linter, for learning.

`claude plugin validate <path>` is the authoritative check. This script re-implements
a small subset of its rules in ~150 lines so you can SEE what a validator looks for,
run it without Claude Code installed, and break the example on purpose (exercise E2).

Usage:
    python3 check_plugin.py ../example-marketplace                         # a marketplace
    python3 check_plugin.py ../example-marketplace/plugins/academy-toolkit # one plugin

Exit code: 0 = no errors (warnings allowed), 1 = errors found.
"""
import json
import re
import sys
from pathlib import Path

KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
RESERVED_PREFIXES = ("claude-", "anthropic-", "anthropics-", "cc-plugin-")
RESERVED_NAMES = {"claude", "anthropic", "anthropics", "claude-code", "claude-mods"}
# Manifest keys that hold component paths (path rules: relative, start with ./, stay inside).
PATH_KEYS = ("skills", "commands", "agents", "hooks", "mcpServers", "lspServers", "outputStyles")

errors: list[str] = []
warnings: list[str] = []


def err(where: str, msg: str) -> None:
    errors.append(f"✘ {where}: {msg}")


def warn(where: str, msg: str) -> None:
    warnings.append(f"⚠ {where}: {msg}")


def load_json(path: Path, where: str):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        err(where, f"{path.name} not found")
    except json.JSONDecodeError as e:
        err(where, f"invalid JSON in {path.name}: {e}")
    return None


def frontmatter(md: Path) -> dict:
    """Very small YAML-frontmatter reader: top-level `key: value` lines only."""
    text = md.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}
    block = text.split("---", 2)[1]
    return dict(line.split(":", 1) for line in block.splitlines() if ":" in line and not line.startswith(" "))


def check_name(name, where: str) -> None:
    if not isinstance(name, str) or not name:
        err(where, "`name` is required")
        return
    if not KEBAB.match(name):
        warn(where, f"name '{name}' is not kebab-case")
    low = name.lower()
    if low in RESERVED_NAMES or low.startswith(RESERVED_PREFIXES):
        err(where, f"name '{name}' is reserved: it passes as one of Anthropic's own")


def check_rel_path(root: Path, value: str, where: str) -> None:
    if not value.startswith("./") and value not in (".", "./"):
        err(where, f"path '{value}' must start with ./")
        return
    if ".." in Path(value).parts:
        err(where, f"path '{value}' contains '..' (path traversal)")
        return
    if not (root / value).exists():
        err(where, f"path '{value}' not found")


def check_plugin(root: Path, expected_name: str | None = None) -> None:
    where = f"plugin {root.name}"
    meta_dir = root / ".claude-plugin"
    manifest = {}
    if (meta_dir / "plugin.json").exists():
        manifest = load_json(meta_dir / "plugin.json", where) or {}
        check_name(manifest.get("name"), where)
        for key in ("version", "description", "author"):
            if key not in manifest:
                warn(where, f"`{key}` is missing")
        for key in PATH_KEYS:
            values = manifest.get(key)
            for v in values if isinstance(values, list) else [values]:
                if isinstance(v, str):
                    check_rel_path(root, v, f"{where} → {key}")
    else:
        warn(where, "no .claude-plugin/plugin.json: the name will come from the directory or marketplace entry")

    # Only plugin.json belongs inside .claude-plugin/ — components there don't load.
    if meta_dir.is_dir():
        for child in meta_dir.iterdir():
            if child.name not in ("plugin.json", "marketplace.json") and child.suffix not in (".png", ".svg", ".jpg"):
                err(where, f".claude-plugin/{child.name} won't load: put components at the plugin root")

    name = manifest.get("name", root.name)
    if expected_name and expected_name != name:
        err(where, f"marketplace entry name '{expected_name}' ≠ manifest name '{name}'")

    if (root / "CLAUDE.md").exists():
        warn(where, "CLAUDE.md at the plugin root is NOT loaded; put instructions in a skill")

    for skill_dir in sorted((root / "skills").glob("*/")):
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            err(where, f"skills/{skill_dir.name}/ has no SKILL.md")
            continue
        fm = frontmatter(skill_md)
        if "description" not in fm:
            err(where, f"skills/{skill_dir.name}/SKILL.md has no `description` (Claude can't decide when to use it)")
        print(f"  skill    /{name}:{skill_dir.name}")

    for agent in sorted((root / "agents").glob("*.md")):
        fm = frontmatter(agent)
        if not {"name", "description"} <= fm.keys():
            err(where, f"agents/{agent.name} needs `name` and `description` frontmatter")
        print(f"  agent    {name}:{fm.get('name', agent.stem).strip()}")

    hooks_file = root / "hooks" / "hooks.json"
    if hooks_file.exists():
        data = load_json(hooks_file, where) or {}
        if "hooks" not in data:
            err(where, "hooks/hooks.json must wrap the event map in a top-level \"hooks\" key")
        for event, groups in (data.get("hooks") or {}).items():
            for group in groups:
                for hook in group.get("hooks", []):
                    cmd = hook.get("command", "")
                    if "${CLAUDE_PLUGIN_ROOT}" in cmd and '"${CLAUDE_PLUGIN_ROOT}"' not in cmd:
                        warn(where, f"{event}: quote \"${{CLAUDE_PLUGIN_ROOT}}\" so paths with spaces survive")
                    for rel in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}\"?(/[^\s\"']+)", cmd):
                        if not (root / rel.lstrip("/")).exists():
                            err(where, f"{event} hook runs missing file .{rel}")
                    print(f"  hook     {event} [{group.get('matcher', '*')}]")

    mcp_file = root / ".mcp.json"
    if mcp_file.exists():
        data = load_json(mcp_file, where) or {}
        for server, cfg in (data.get("mcpServers") or {}).items():
            for arg in cfg.get("args", []):
                if arg.startswith("/") or re.match(r"^[A-Za-z]:\\", arg):
                    warn(where, f"MCP '{server}': absolute path '{arg}' breaks on other machines; use ${{CLAUDE_PLUGIN_ROOT}}")
                for rel in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}(/\S+)", arg):
                    if not (root / rel.lstrip("/")).exists():
                        err(where, f"MCP '{server}' points at missing file .{rel}")
            if "${CLAUDE_PLUGIN_ROOT}" in json.dumps(cfg.get("env", {})):
                warn(where, f"MCP '{server}': state under CLAUDE_PLUGIN_ROOT is lost on update; use CLAUDE_PLUGIN_DATA")
            print(f"  mcp      {server}")


def check_marketplace(root: Path) -> None:
    where = "marketplace"
    data = load_json(root / ".claude-plugin" / "marketplace.json", where)
    if data is None:
        return
    check_name(data.get("name"), where)
    if not (data.get("owner") or {}).get("name"):
        err(where, "`owner.name` is required")
    seen = set()
    for i, entry in enumerate(data.get("plugins") or []):
        w = f"plugins[{i}]"
        name, source = entry.get("name"), entry.get("source")
        if not name or not source:
            err(w, "every entry needs `name` and `source`")
            continue
        if name in seen:
            err(w, f"duplicate plugin name '{name}'")
        seen.add(name)
        if isinstance(source, str):  # relative path → we can check the plugin itself
            check_rel_path(root, source, w)
            if (root / source).is_dir() and ".." not in Path(source).parts:
                print(f"{name}@{data.get('name')}  ({source})")
                check_plugin(root / source, expected_name=name)
        else:
            print(f"{name}@{data.get('name')}  (remote source: {source.get('source')}, not fetched)")
    if not seen:
        err(where, "`plugins` is empty")


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    root = Path(sys.argv[1]).resolve()
    if (root / ".claude-plugin" / "marketplace.json").exists():
        check_marketplace(root)
    else:
        print(root.name)
        check_plugin(root)
    print()
    for line in warnings + errors:
        print(line)
    print("✔ No errors" + (f" ({len(warnings)} warnings)" if warnings else "") if not errors
          else f"✘ {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
