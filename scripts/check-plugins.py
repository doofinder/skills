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
MEDIA = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico", ".bmp",
         ".ttf", ".otf", ".woff", ".woff2", ".eot"}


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

on_disk = {d.name for d in (ROOT / "plugins").iterdir() if d.is_dir()}
for label, entries in (("claude", claude_entries), ("codex", codex_entries)):
    for missing in sorted(on_disk - entries.keys()):
        errors.append(f"{label} marketplace: plugins/{missing} is not listed")

for name in sorted(on_disk):
    base = ROOT / "plugins" / name
    codex_base = ROOT / ".agents/plugins" / name
    # Both marketplaces install plugins/<name>/: Codex reads the Claude
    # manifest there. The Codex manifest ships only in the portal ZIP.
    for label, entries in (("claude", claude_entries), ("codex", codex_entries)):
        if name in entries and entries[name].resolve() != base.resolve():
            errors.append(f"{label} marketplace: {name} points to {entries[name]}")

    claude = load(base / ".claude-plugin/plugin.json") or {}
    codex = load(codex_base / ".codex-plugin/plugin.json") or {}

    # The Claude directory accepts no image or font in a new plugin other than
    # .claude-plugin/icon.png, and no text that points to an image. Codex-only
    # files (manifest, logo) live in .agents/plugins/<name>/, which reaches
    # the shared skills through a symlink that `make openai` resolves.
    for f in base.rglob("*"):
        rel = f.relative_to(base).as_posix()
        if f.is_file() and f.suffix.lower() in MEDIA and rel != ".claude-plugin/icon.png":
            errors.append(f"{name}: plugins/{name}/{rel} must not ship in the Claude plugin")
    shared_link = codex_base / "shared"
    if not shared_link.is_symlink() or shared_link.resolve() != (base / "shared").resolve():
        errors.append(f"{name}: .agents/plugins/{name}/shared must be a symlink to plugins/{name}/shared")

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
        if manifest.get("skills") != "./shared/skills/":
            errors.append(f"{name} {label}: skills must be ./shared/skills/")
    if codex.get("mcpServers") != "./.mcp.json":
        errors.append(f"{name} codex: mcpServers must be ./.mcp.json")
    # The Claude directory flags text that names settings files, so the Claude
    # manifest leaves mcpServers out: Claude and Codex both load ./.mcp.json
    # from the plugin root by default.
    if "mcpServers" in claude:
        errors.append(f"{name} claude: drop mcpServers; ./.mcp.json loads by default")
    if not (base / ".mcp.json").is_file():
        errors.append(f"{name}: plugins/{name}/.mcp.json is missing")
    if not any((base / "shared/skills").glob("*/SKILL.md")):
        errors.append(f"{name}: shared/skills has no skills")
    for key in ("composerIcon", "logo"):
        if key in codex.get("interface", {}):
            check_ref(codex_base, codex["interface"][key], f"{name} codex interface.{key}")

    mcps = {
        "shared": load(base / ".mcp.json") or {},
        "openai": load(codex_base / ".mcp.json") or {},
    }
    for label, mcp in mcps.items():
        for server, cfg in mcp.get("mcpServers", {}).items():
            kind = cfg.get("type")
            if kind == "http" and not str(cfg.get("url", "")).startswith("https://"):
                errors.append(f"{name} {label} mcp {server}: http server needs an https url")
            elif kind == "stdio" and "command" not in cfg:
                errors.append(f"{name} {label} mcp {server}: stdio server needs a command")
            elif kind not in ("http", "stdio"):
                errors.append(f"{name} {label} mcp {server}: type must be http or stdio")
    shared_servers = mcps["shared"].get("mcpServers", {})
    for server, cfg in shared_servers.items():
        if "extensions" in cfg:
            errors.append(f"{name} .mcp.json {server}: `extensions` belongs only in .agents/plugins/{name}/.mcp.json")
    portal_servers = {s: {k: v for k, v in c.items() if k != "extensions"}
                      for s, c in mcps["openai"].get("mcpServers", {}).items()}
    if portal_servers != shared_servers:
        errors.append(f"{name}: shared and portal mcp servers differ (ignoring `extensions`)")

    # Claude directory listing. The listing fields (icon, privacyPolicyUrl,
    # supportUrl, ...) each draw a portal warning when set in plugin.json, so
    # we leave them out: the directory finds the icon at its default path and
    # the privacy policy from a "Privacy" link in the plugin README (both
    # earn only an info note).
    codex_ui = codex.get("interface", {})
    for key in ("icon", "documentationUrl", "supportUrl", "privacyPolicyUrl", "termsOfServiceUrl"):
        if key in claude:
            errors.append(f"{name}: drop claude {key} from plugin.json (the directory warns on it)")
    privacy = codex_ui.get("privacyPolicyURL")
    readme = base / "README.md"
    if not readme.is_file():
        errors.append(f"{name}: plugins/{name}/README.md is missing")
    elif f"Privacy Policy]({privacy})" not in readme.read_text(encoding="utf-8"):
        errors.append(f"{name}: plugins/{name}/README.md needs a [Privacy Policy]({privacy}) link")
    claude_icon = base / ".claude-plugin/icon.png"
    codex_icon = codex_base / str(codex_ui.get("logo", ""))
    if not claude_icon.is_file():
        errors.append(f"{name}: plugins/{name}/.claude-plugin/icon.png is missing")
    elif not codex_icon.is_file() or claude_icon.read_bytes() != codex_icon.read_bytes():
        errors.append(f"{name}: claude icon differs from the codex logo")

if errors:
    print("\n".join(f"✗ {e}" for e in errors))
    sys.exit(1)
print(f"✔ {len(on_disk)} plugin(s) consistent across Claude and Codex")
