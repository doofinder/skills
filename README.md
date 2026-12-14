# skills

Doofinder plugins for Claude and OpenAI Codex / ChatGPT. For now each plugin
bundles the [Doofinder Management MCP](https://support.doofinder.com/integrations/management-mcp)
connector (`https://admin.doofinder.com/mcp`, OAuth).

## Layout

Each plugin has one folder per platform. They can't share a folder: the Claude
plugin directory scans the whole submitted folder and rejects the Codex MCP
file (it carries OAuth config) from organizations that aren't Verified.

```
.claude-plugin/marketplace.json     Claude marketplace (this repo)
.agents/plugins/marketplace.json    Codex marketplace (this repo)
plugins/
  claude/doofinder/                 Claude plugin (submit this folder)
    .claude-plugin/plugin.json      manifest (no listing fields: the directory warns on them)
    .claude-plugin/icon.png         listing icon, default path (copy of the Codex logo)
    .mcp.json                       MCP servers (remote server fields only)
    README.md                       listing text + Privacy Policy link
  openai/doofinder/                 Codex / ChatGPT plugin
    .codex-plugin/plugin.json       manifest (+ OpenAI review metadata)
    .mcp.json                       MCP servers (+ OpenAI `extensions` auth)
    assets/icon.png
Makefile                            `make openai` builds the OpenAI portal zips
scripts/check-plugins.py            keeps the two folders in step (run in CI)
```

## Install

**Claude Code**

```
/plugin install doofinder --marketplace doofinder/skills
```

(older versions: `/plugin marketplace add doofinder/skills` then
`/plugin install doofinder@doofinder`). Run `/mcp` to sign in.

**Codex**

```
codex plugin marketplace add doofinder/skills
```

then open `/plugins` in Codex and install Doofinder.

## Package for the OpenAI portal

```
make openai           # → dist/openai/<plugin>-<version>.zip
```

The zip holds `plugins/openai/<plugin>/` as is.

## CI

`.github/workflows/plugins.yml` runs `scripts/check-plugins.py`,
`claude plugin validate`, a Codex install smoke test, and the OpenAI packaging.
