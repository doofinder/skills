# skills

Doofinder plugins for Claude and OpenAI Codex / ChatGPT. For now each plugin
bundles the [Doofinder Management MCP](https://support.doofinder.com/integrations/management-mcp)
connector (`https://admin.doofinder.com/mcp`, OAuth).

## Layout

Both marketplaces install the same plugin folder. Edit skills once under
`shared/skills/`. The Claude directory scans the entire submitted folder, so
the OpenAI portal's OAuth configuration stays outside it.

```
.claude-plugin/marketplace.json     Claude marketplace
.agents/plugins/marketplace.json    Codex marketplace
.agents/plugins/doofinder/.mcp.json OpenAI portal MCP servers with OAuth extensions
plugins/doofinder/
  .claude-plugin/plugin.json        Claude manifest
  .claude-plugin/icon.png           Claude listing icon
  .codex-plugin/plugin.json         Codex manifest and OpenAI review metadata
  .mcp.json                         Claude and Codex MCP servers
  shared/skills/                    skills for both platforms
  assets/icon.png                   OpenAI logo
  README.md                         Claude listing text and Privacy Policy link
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
make openai           # → dist/<plugin>-<version>.zip
```

The zip contains `.codex-plugin/`, `assets/`, `shared/` and the portal-specific
`.mcp.json` from `.agents/plugins/<plugin>/`.

## CI

`.github/workflows/plugins.yml` runs `scripts/check-plugins.py`,
Claude marketplace validation, a Codex install smoke test, and the OpenAI
packaging. It also checks each Claude submission folder with:

```
claude plugin validate --strict --profile directory plugins/doofinder
```

This checks the plugin locally, not the publisher’s verification status.
The Claude directory runs additional checks on submission.
