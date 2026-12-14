# Packages the OpenAI plugins for upload to the OpenAI (ChatGPT / Codex)
# plugin portal. Claude doesn't need this: it installs straight from the repo.
#
#   make openai          # dist/openai/<plugin>-<version>.zip for each plugins/openai/*
#   make clean

SRC       := $(CURDIR)/plugins/openai
DIST      := $(CURDIR)/dist/openai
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
	  (cd "$$dir" && find . -type f | LC_ALL=C sort | zip -qX -@ "$$out"); \
	  echo "$${out#$(CURDIR)/}"; \
	done

clean:
	@rm -rf "$(CURDIR)/dist"
