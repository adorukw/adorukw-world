SHELL := /bin/bash
.DEFAULT_GOAL := help
NODE := cd client && source "$$HOME/.nvm/nvm.sh" && nvm use
UV := uv run --directory server --locked

.PHONY: help install api web nginx test check-version test-api test-web build check deploy-web docker-check docker-up docker-down
help:
	@echo "install  api  web  nginx  test  build  check  deploy-web  docker-check  docker-up  docker-down"

install:
	uv sync --directory server --locked
	$(NODE) && npm ci

api:
	$(UV) python -m scripts.run

web:
	$(NODE) && npm run dev -- --strictPort

nginx: build
	@set -eu; work=$$(mktemp -d); trap 'rm -rf -- "$$work"' EXIT; \
	ln -s "$$PWD/client/dist" "$$work/adoru-world"; \
	/usr/sbin/nginx -p "$$work/" -c "$$PWD/deploy/nginx-ssh.conf"

check-version:
	@$(UV) python -c 'import json; from app.core.config import VERSION; client = json.load(open("../client/package.json"))["version"]; print("AdoruWorld", VERSION); raise SystemExit(0 if client == VERSION else f"前端版本 {client} 与后端版本 {VERSION} 不一致")'

test-api: check-version
	$(UV) ruff check app scripts tests manage.py
	$(UV) ruff format --check app scripts tests manage.py
	$(UV) python -m pytest -q

test-web:
	$(NODE) && npm test

test: test-api test-web

build:
	$(NODE) && npm run build

check: test build

deploy-web: build
	bash deploy/frontend.sh

docker-check:
	docker compose config --quiet

docker-up: docker-check
	docker compose up -d --build --wait

docker-down:
	docker compose down
