.PHONY: build clean server lint lint-size format type-check test watch dev preview preview-url version

# Build version for the footer and the PR comment. := evaluates once per make run; env overrides win.
GIT_VERSION := $(or $(GIT_VERSION),$(shell git rev-parse --short HEAD))
TIMESTAMP := $(or $(TIMESTAMP),$(shell date +%Y%m%d%H%M%S))
export GIT_VERSION TIMESTAMP

build:
	uv run src/build.py

# Print KEY=value lines for $GITHUB_ENV.
version:
	@echo GIT_VERSION=$(GIT_VERSION)
	@echo TIMESTAMP=$(TIMESTAMP)

clean:
	rm -rf build

server: build
	uv run python -m http.server 2027 -d build

lint: lint-size
	uv run ruff check src/ tests/

# Fail if any file is over 1 MB.
lint-size:
	@! find . -path ./.git -prune -o -path ./.venv -prune -o -path ./.mypy_cache -prune -o -path ./build -prune -o -type f -size +1M -print | grep .

format:
	uv run ruff format src/ tests/

type-check:
	uv run mypy

test:
	uv run pytest

watch:
	uvx watchfiles 'make build' src/ public/

dev: build
	@uv run python -m http.server 2027 -d build & \
	SERVER_PID=$$!; \
	trap "kill $$SERVER_PID 2>/dev/null; exit 0" INT TERM; \
	uvx watchfiles 'make build' src/ public/

# Remote host
VPS_USER ?= static_content_user
VPS_HOST ?= static.europython.eu
VPS_PROD_PATH ?= /home/static_content_user/content/europython_websites/ep2027
VPS_PREVIEW_PATH ?= /home/static_content_user/content/previews
REMOTE_CMD = ssh $(VPS_USER)@$(VPS_HOST)
BRANCH ?= $(shell git rev-parse --abbrev-ref HEAD)
SAFE_BRANCH := $(shell echo "$(BRANCH)" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9-]/-/g')
FORCE_DEPLOY ?= false
# Prefixed so this repo's branches never overwrite the main website's previews
PREVIEW_NAME := ep27-landing-$(SAFE_BRANCH)
PREVIEW_SITE_URL ?= https://$(PREVIEW_NAME).ep-preview.click

preview: RELEASES_DIR = $(VPS_PREVIEW_PATH)/$(PREVIEW_NAME)/releases
preview: TARGET = $(RELEASES_DIR)/$(TIMESTAMP)
# Previews must not be indexed: build.py adds a noindex tag when EP_PREVIEW=1.
preview: export EP_PREVIEW = 1
preview: build
	$(REMOTE_CMD) "mkdir -p $(TARGET)"
	rsync -avz --delete ./build/ $(VPS_USER)@$(VPS_HOST):$(TARGET)/
	$(REMOTE_CMD) "cd $(RELEASES_DIR) && ln -snf $(TIMESTAMP) current"
	@echo "Preview: $(PREVIEW_SITE_URL)"

preview-url:
	@echo $(PREVIEW_SITE_URL)

ifeq ($(FORCE_DEPLOY), true)
.PHONY: deploy
deploy: RELEASES_DIR = $(VPS_PROD_PATH)/releases
deploy: TARGET = $(RELEASES_DIR)/$(TIMESTAMP)
deploy: build
	$(REMOTE_CMD) "mkdir -p $(TARGET)"
	rsync -avz --delete ./build/ $(VPS_USER)@$(VPS_HOST):$(TARGET)/
	$(REMOTE_CMD) "cd $(RELEASES_DIR) && ln -snf $(TIMESTAMP) current"
endif
