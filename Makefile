MANIFESTS ?= $(wildcard */*/.*-plugin/plugin.json)
PLUGINS   := $(patsubst %/,%,$(dir $(patsubst %/,%,$(dir $(MANIFESTS)))))

.PHONY: zip clean

zip:
	@set -e; for plugin in $(PLUGINS); do \
	  manifest=$$(ls "$$plugin"/.*-plugin/plugin.json); \
	  version=$$(jq -er .version "$$manifest"); \
	  out=$$plugin-$$version.zip; \
	  rm -f "$$out"; \
	  (cd "$$plugin" && find . -type f | LC_ALL=C sort | zip -qX -MM -@ "$(CURDIR)/$$out"); \
	  echo "$$out"; \
	done

clean:
	@rm -f $(foreach p,$(PLUGINS),$(p)-*.zip)
