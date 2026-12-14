#!/usr/bin/env python3
"""Cross-platform consistency checks for the plugins in this repo.

Claude has an official validator (`claude plugin validate`); Codex does not, so
this covers the Codex side plus everything that must agree between the two.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors: list[str] = []


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"{path.relative_to(ROOT)}: missing")
    except json.JSONDecodeError as e:
        errors.append(f"{path.relative_to(ROOT)}: invalid JSON ({e})")
    return None


def check_ref(base: Path, ref, label: str):
    """A ./relative path in a manifest must exist inside the plugin dir."""
    if not isinstance(ref, str) or not ref.startswith("./"):
        errors.append(f"{label}: {ref!r} must be a ./relative path")
        return
    target = (base / ref).resolve()
    if not target.is_relative_to(base.resolve()) or not target.exists():
        errors.append(f"{label}: {ref} does not exist in {base.relative_to(ROOT)}")


claude_mp = load(ROOT / ".claude-plugin/marketplace.json") or {}
codex_mp = load(ROOT / ".agents/plugins/marketplace.json") or {}

claude_entries = {p["name"]: ROOT / p["source"] for p in claude_mp.get("plugins", [])}
codex_entries = {}
for p in codex_mp.get("plugins", []):
    src = p.get("source", {})
    if src.get("source") != "local":
        errors.append(f"codex marketplace {p.get('name')}: expected a local source")
        continue
    codex_entries[p["name"]] = ROOT / src["path"]
    for key in ("installation", "authentication"):
        if key not in p.get("policy", {}):
            errors.append(f"codex marketplace {p['name']}: policy.{key} is required")
    if "category" not in p:
        errors.append(f"codex marketplace {p['name']}: category is required")

# Each plugin has two folders: plugins/claude/<name> and
# plugins/openai/<name> (Codex). They can't share one, because the Claude
# directory scans the whole submitted folder and rejects the Codex MCP file
# (it holds OAuth config) from non-verified organizations.
DIRS = {"claude": ROOT / "plugins/claude", "codex": ROOT / "plugins/openai"}
on_disk = {label: {d.name for d in root.iterdir() if d.is_dir()} if root.is_dir() else set()
           for label, root in DIRS.items()}
for missing in sorted(on_disk["claude"] ^ on_disk["codex"]):
    errors.append(f"{missing}: needs both plugins/claude/{missing} and plugins/openai/{missing}")
for label, entries in (("claude", claude_entries), ("codex", codex_entries)):
    for missing in sorted(on_disk[label] - entries.keys()):
        errors.append(f"{label} marketplace: {DIRS[label].relative_to(ROOT)}/{missing} is not listed")

for name in sorted(on_disk["claude"] & on_disk["codex"]):
    cbase, xbase = DIRS["claude"] / name, DIRS["codex"] / name
    for label, entries, base in (("claude", claude_entries, cbase), ("codex", codex_entries, xbase)):
        if name in entries and entries[name].resolve() != base.resolve():
            errors.append(f"{label} marketplace: {name} points to {entries[name]}")

    # The Claude folder must hold only what Claude reads.
    for f in sorted(cbase.rglob("*")):
        rel = f.relative_to(cbase).as_posix()
        if f.is_file() and rel not in (".mcp.json", "README.md", ".claude-plugin/plugin.json", ".claude-plugin/icon.png") \
                and not rel.startswith(("skills/", "commands/", "agents/")):
            errors.append(f"{name}: plugins/claude/{name}/{rel} is not a Claude file; keep Codex files in plugins/openai/{name}")

    claude = load(cbase / ".claude-plugin/plugin.json") or {}
    codex = load(xbase / ".codex-plugin/plugin.json") or {}

    for key in ("name", "version", "homepage"):
        if claude.get(key) != codex.get(key):
            errors.append(f"{name}: {key} differs between manifests "
                          f"(claude={claude.get(key)!r}, codex={codex.get(key)!r})")
    # Store listings: marketplace entries must mirror their manifests.
    claude_entry = next((p for p in claude_mp.get("plugins", []) if p["name"] == name), {})
    codex_entry = next((p for p in codex_mp.get("plugins", []) if p["name"] == name), {})
    if claude_entry.get("description", claude.get("description")) != claude.get("description"):
        errors.append(f"{name}: claude marketplace description differs from its plugin.json")
    if codex_entry.get("category") != codex.get("interface", {}).get("category"):
        errors.append(f"{name}: codex marketplace category differs from interface.category")
    if codex.get("description") != codex.get("interface", {}).get("longDescription"):
        errors.append(f"{name}: codex description differs from interface.longDescription")

    if codex.get("name") != name:
        errors.append(f"{name}: manifest name {codex.get('name')!r} != directory name")

    for label, manifest in (("claude", claude), ("codex", codex)):
        if "mcpServers" in manifest:
            check_ref(cbase if label == "claude" else xbase, manifest["mcpServers"], f"{name} {label} mcpServers")
    for key in ("composerIcon", "logo"):
        if key in codex.get("interface", {}):
            check_ref(xbase, codex["interface"][key], f"{name} codex interface.{key}")

    # Codex's MCP file may add the OpenAI-only `extensions` block (OAuth);
    # the Claude directory rejects it from non-verified orgs, so the two
    # files must otherwise match.
    if claude.get("mcpServers", "./.mcp.json") != "./.mcp.json":
        errors.append(f"{name}: claude mcpServers must be ./.mcp.json")
    mcps = {"claude": load(cbase / ".mcp.json") or {}}
    if isinstance(codex.get("mcpServers"), str):
        mcps["codex"] = load(xbase / codex["mcpServers"]) or {}
    for label, mcp in mcps.items():
        for server, cfg in mcp.get("mcpServers", {}).items():
            kind = cfg.get("type")
            if kind == "http" and not str(cfg.get("url", "")).startswith("https://"):
                errors.append(f"{name} {label} mcp {server}: http server needs an https url")
            elif kind == "stdio" and "command" not in cfg:
                errors.append(f"{name} {label} mcp {server}: stdio server needs a command")
            elif kind not in ("http", "stdio"):
                errors.append(f"{name} {label} mcp {server}: type must be http or stdio")
    claude_servers = mcps["claude"].get("mcpServers", {})
    for server, cfg in claude_servers.items():
        if "extensions" in cfg:
            errors.append(f"{name} .mcp.json {server}: `extensions` belongs only in the codex mcp file")
    if "codex" in mcps:
        codex_servers = {s: {k: v for k, v in c.items() if k != "extensions"}
                         for s, c in mcps["codex"].get("mcpServers", {}).items()}
        if codex_servers != claude_servers:
            errors.append(f"{name}: claude and codex mcp servers differ (ignoring `extensions`)")

    # Claude directory listing fields that mirror the Codex interface.
    # Claude directory listing fields (plugins-reference: set them only in
    # plugin.json; Claude Code ignores them at load time). They mirror the
    # Codex interface. `icon` must be a file inside the plugin, not a URL.
    codex_ui = codex.get("interface", {})
    listing = {
        "documentationUrl": codex.get("homepage"),
        "supportUrl": codex_ui.get("supportURL"),
        "privacyPolicyUrl": codex_ui.get("privacyPolicyURL"),
        "termsOfServiceUrl": codex_ui.get("termsOfServiceURL"),
    }
    for key, want in listing.items():
        if claude.get(key) != want:
            errors.append(f"{name}: claude {key} is {claude.get(key)!r}, expected {want!r} (from codex)")
        elif not str(want).startswith("https://"):
            errors.append(f"{name}: claude {key} must be an https:// URL")
    if claude.get("icon") != "./.claude-plugin/icon.png":
        errors.append(f"{name}: claude icon must be ./.claude-plugin/icon.png")
    claude_icon = cbase / ".claude-plugin/icon.png"
    codex_icon = xbase / str(codex_ui.get("logo", ""))
    if not claude_icon.is_file():
        errors.append(f"{name}: plugins/claude/{name}/.claude-plugin/icon.png is missing")
    elif not codex_icon.is_file() or claude_icon.read_bytes() != codex_icon.read_bytes():
        errors.append(f"{name}: claude icon differs from the codex logo")

if errors:
    print("\n".join(f"✗ {e}" for e in errors))
    sys.exit(1)
print(f"✔ {len(on_disk['claude'])} plugin(s) consistent across Claude and Codex")
