# Doofinder for Claude Code and Codex

Use the [Doofinder Management MCP](https://support.doofinder.com/integrations/management-mcp)
to preview search results, review analytics, and manage search rules. The
shared `doofinder-bootstrap` skill helps Claude and Codex select the right
store and link back to the Doofinder admin.

## Install

### Claude Code

```sh
claude plugin install doofinder --marketplace doofinder/skills
```

In Claude Code, run `/mcp`, select **doofinder**, and sign in. See the
[Claude plugin README](plugins/doofinder/README.md) for example prompts.

### Codex

```sh
codex plugin marketplace add doofinder/skills
codex plugin add doofinder@doofinder
```

## Repository layout

Both marketplaces install `plugins/doofinder/` directly from this repository.
Edit the [shared skill](plugins/doofinder/shared/skills/doofinder-bootstrap/SKILL.md)
once for both clients.

```text
.
├── .agents
│   └── plugins
│       ├── doofinder
│       │   └── .mcp.json
│       └── marketplace.json
├── .claude-plugin
│   └── marketplace.json
├── dist
│   └── doofinder-1.0.0.zip
├── .github
│   └── workflows
│       └── plugins.yml
├── .gitignore
├── LICENSE
├── Makefile
├── plugins
│   └── doofinder
│       ├── assets
│       │   └── icon.png
│       ├── .claude-plugin
│       │   ├── icon.png
│       │   └── plugin.json
│       ├── .codex-plugin
│       │   └── plugin.json
│       ├── .mcp.json
│       ├── README.md
│       └── shared
│           └── skills
│               └── doofinder-bootstrap
│                   ├── agents
│                   │   └── openai.yaml
│                   └── SKILL.md
├── README.md
└── scripts
    └── check-plugins.py
```

## Package for the OpenAI portal

```sh
make openai
```

The build writes the ZIP directly to `dist/`, for example
`dist/doofinder-1.0.0.zip`. The version comes from the Codex manifest.

The ZIP contains `.codex-plugin/`, `assets/`, and `shared/`. Its root
`.mcp.json` comes from `.agents/plugins/doofinder/.mcp.json`. This keeps the
portal OAuth settings outside `plugins/doofinder/`, the folder Claude scans.

## Validate

```sh
python3 scripts/check-plugins.py
claude plugin validate .
claude plugin validate --strict --profile directory plugins/doofinder
```

The directory profile checks the plugin locally. It cannot confirm acceptance
for an unverified organization. Anthropic runs additional safety and policy
checks on submission.

[CI](.github/workflows/plugins.yml) also builds the OpenAI ZIP and checks that
installing the Codex plugin registers `https://admin.doofinder.com/mcp`.
