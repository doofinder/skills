# skills

Doofinder plugins for Claude and OpenAI Codex / ChatGPT. For now each plugin
bundles the [Doofinder Management MCP](https://support.doofinder.com/integrations/management-mcp)
connector (`https://admin.doofinder.com/mcp`, OAuth).

## Layout

One directory per plugin, shared by both platforms:

```
.claude-plugin/marketplace.json     Claude marketplace (this repo)
.agents/plugins/marketplace.json    Codex marketplace (this repo)
plugins/doofinder/
  .claude-plugin/plugin.json        Claude manifest
  .codex-plugin/plugin.json         Codex manifest (+ OpenAI review metadata)
  .mcp.json                         MCP servers — shared
  assets/                           shared
openai/Makefile                     builds the zip for the OpenAI plugin portal
scripts/check-plugins.py            consistency checks (run in CI)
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
make -C openai        # → openai/dist/<plugin>-<version>.zip
```

The zip excludes Claude-only files.

## CI

`.github/workflows/plugins.yml` runs `scripts/check-plugins.py`,
`claude plugin validate`, a Codex install smoke test, and the OpenAI packaging.
