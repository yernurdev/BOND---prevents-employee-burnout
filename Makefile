# Common commands for the whole repository. Run "make" to see the list.
# On Windows use Git Bash or WSL.

PYTHON ?= python3
COMPOSE_FILE ?= docker-compose.yml

ifeq ($(OS),Windows_NT)
VENV_BIN := .venv/Scripts
else
VENV_BIN := .venv/bin
endif
PY := $(CURDIR)/$(VENV_BIN)/python

# A module is picked up as soon as its go.mod, pyproject.toml or package.json exists.
GO_MODULES  := $(patsubst %/go.mod,%,$(wildcard src/backend/go.mod src/backend/*/go.mod tests/contract/go/go.mod))
PY_MODULES  := $(patsubst %/pyproject.toml,%,$(wildcard src/agent/pyproject.toml src/ml/pyproject.toml))
WEB_MODULES := $(patsubst %/package.json,%,$(wildcard src/dashboard/package.json))
PY_CONTRACT := $(wildcard tests/contract/python/requirements.txt)
PROTO_FILES := $(wildcard proto/*.proto proto/*/*.proto proto/*/*/*.proto)

.DEFAULT_GOAL := help
.PHONY: help setup up down demo test lint proto

help: ## Show this list
	@grep -E '^[a-z]+:.*## ' $(firstword $(MAKEFILE_LIST)) | awk -F ':.*## ' '{printf "  make %-8s %s\n", $$1, $$2}'

setup: ## Install Python and dashboard dependencies
	@test -d .venv || $(PYTHON) -m venv .venv
	@set -e; for m in $(PY_MODULES); do echo "== $$m"; "$(PY)" -m pip install -q -e "$$m[dev]"; done
	@set -e; for r in $(PY_CONTRACT); do echo "== $$r"; "$(PY)" -m pip install -q -r $$r; done
	@set -e; for m in $(WEB_MODULES); do echo "== $$m"; (cd $$m && npm ci); done

up: ## Start all services in Docker
	@test -f $(COMPOSE_FILE) || { echo "$(COMPOSE_FILE) not found"; exit 1; }
	docker compose -f $(COMPOSE_FILE) up -d --build --wait

down: ## Stop all services
	@test -f $(COMPOSE_FILE) || { echo "$(COMPOSE_FILE) not found"; exit 1; }
	docker compose -f $(COMPOSE_FILE) down

demo: up ## Start everything and send generated test days through the agent
	@test -x "$(PY)" || { echo "run make setup first"; exit 1; }
	"$(PY)" tests/e2e/demo.py

test: ## Run the tests of every module
	@set -e; for m in $(GO_MODULES); do echo "== $$m"; (cd $$m && go test ./...); done
	@set -e; for m in $(PY_MODULES); do echo "== $$m"; (cd $$m && "$(PY)" -m pytest); done
	@set -e; for r in $(PY_CONTRACT); do echo "== $$r"; "$(PY)" -m pytest $$(dirname $$r); done
	@set -e; for m in $(WEB_MODULES); do echo "== $$m"; (cd $$m && npm test); done

lint: ## Run the linters of every module
	@set -e; for m in $(GO_MODULES); do echo "== $$m"; (cd $$m && test -z "$$(gofmt -l . | tee /dev/stderr)" && go vet ./...); done
	@set -e; for m in $(PY_MODULES); do echo "== $$m"; (cd $$m && "$(PY)" -m ruff check . && "$(PY)" -m ruff format --check .); done
	@set -e; for m in $(WEB_MODULES); do echo "== $$m"; (cd $$m && npm run lint); done

proto: ## Generate Go and Python code from proto/
	@test -n "$(PROTO_FILES)" || { echo "no .proto files in proto/"; exit 1; }
	cd proto && buf generate
