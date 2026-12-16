SRC       := $(CURDIR)/.agents/plugins
DIST      := $(CURDIR)/dist
MANIFESTS := $(wildcard $(SRC)/*/.codex-plugin/plugin.json)
PLUGINS   := $(notdir $(patsubst %/.codex-plugin/plugin.json,%,$(MANIFESTS)))

.PHONY: openai clean
openai:
	@mkdir -p "$(DIST)"
	@set -e; for plugin in $(PLUGINS); do \
	  dir="$(SRC)/$$plugin"; \
	  version=$$(jq -er .version "$$dir/.codex-plugin/plugin.json"); \
	  out="$(DIST)/$$plugin-$$version.zip"; \
	  rm -f "$$out"; \
	  (cd "$$dir" && find -L .codex-plugin assets shared .mcp.json -type f | LC_ALL=C sort | zip -qX -@ "$$out"); \
	  echo "$${out#$(CURDIR)/}"; \
	done

clean:
	@rm -rf "$(CURDIR)/dist"
