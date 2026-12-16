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

Claude installs `plugins/doofinder/`, which holds only Claude files: the
directory accepts no image other than `.claude-plugin/icon.png` and no text
that points to an image. The Codex manifest and logo live in
`.agents/plugins/doofinder/`, whose `shared` folder is a symlink to the Claude
plugin's. Edit the [shared skill](plugins/doofinder/shared/skills/doofinder-bootstrap/SKILL.md)
once for both clients.

Both marketplaces install `plugins/doofinder/`: Codex reads its
`.claude-plugin/plugin.json` and installs the skill and MCP server from it. The
Codex manifest in `.agents/plugins/doofinder/` is used only for the portal ZIP
from `make openai`, which resolves the `shared` symlink.

```text
.
├── .agents
│   └── plugins
│       ├── doofinder
│       │   ├── assets
│       │   │   └── icon.png
│       │   ├── .codex-plugin
│       │   │   └── plugin.json
│       │   ├── .mcp.json
│       │   └── shared -> ../../../plugins/doofinder/shared
│       └── marketplace.json
├── .claude-plugin
│   └── marketplace.json
├── dist
│   └── doofinder-2.0.0.zip
├── .github
│   └── workflows
│       └── plugins.yml
├── .gitignore
├── LICENSE
├── Makefile
├── plugins
│   └── doofinder
│       ├── .claude-plugin
│       │   ├── icon.png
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
`dist/doofinder-2.0.0.zip`. The version comes from the Codex manifest.

The ZIP is `.agents/plugins/doofinder/` with the `shared` symlink resolved:
`.codex-plugin/`, `assets/`, `shared/` and `.mcp.json`. This keeps the portal
OAuth settings, the Codex manifest and its logo outside `plugins/doofinder/`,
the folder Claude scans.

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
