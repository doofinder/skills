# Packages plugins for upload to the OpenAI (ChatGPT / Codex) plugin portal.
# Claude doesn't need this: it installs straight from the GitHub repo.
#
#   make -C openai          # every plugin with a .codex-plugin manifest
#   make -C openai clean

ROOT      := $(abspath $(CURDIR)/..)
DIST      := $(CURDIR)/dist
MANIFESTS := $(wildcard $(ROOT)/plugins/*/.codex-plugin/plugin.json)
PLUGINS   := $(notdir $(patsubst %/.codex-plugin/plugin.json,%,$(MANIFESTS)))

.PHONY: zip clean
zip:
	@mkdir -p "$(DIST)"
	@set -e; for plugin in $(PLUGINS); do \
	  dir="$(ROOT)/plugins/$$plugin"; \
	  version=$$(jq -er .version "$$dir/.codex-plugin/plugin.json"); \
	  out="$(DIST)/$$plugin-$$version.zip"; \
	  rm -f "$$out"; \
	  (cd "$$dir" && find . -type f -not -path './.claude-plugin/*' -not -path './.mcp.json' | LC_ALL=C sort | zip -qX -@ "$$out"); \
	  echo "$${out#$(ROOT)/}"; \
	done

clean:
	@rm -rf "$(DIST)"
