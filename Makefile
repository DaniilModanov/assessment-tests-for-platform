PYTHON  ?= python3
BROWSER ?= chromium
WORKERS ?= 3
VENV    := .venv
PYTEST  := $(VENV)/bin/pytest
READY   := $(VENV)/.ready

.DEFAULT_GOAL := test
.PHONY: test cross-browser smoke mocked baselines report lint hooks clean

# Installs everything on the first call. Runs again only when requirements change.
$(READY): requirements.txt
	@$(PYTHON) -c 'import sys; sys.exit(sys.version_info < (3, 12))' || { \
		echo "Python 3.12 or newer is required, but $(PYTHON) is $$($(PYTHON) --version 2>&1)."; \
		echo "Set another one, for example: make test PYTHON=python3.12"; exit 1; }
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/pip install --quiet --requirement requirements.txt
	$(VENV)/bin/playwright install chromium firefox webkit
	touch $(READY)

test: $(READY)            ## All tests in one browser: make test BROWSER=firefox
	$(PYTEST) -n $(WORKERS) --browser $(BROWSER) --clean-alluredir

cross-browser: $(READY)   ## All tests in Chromium, Firefox and WebKit
	$(PYTEST) -n $(WORKERS) --browser chromium --browser firefox --browser webkit --clean-alluredir

smoke: $(READY)           ## Short check
	$(PYTEST) -n $(WORKERS) -m smoke --browser $(BROWSER) --clean-alluredir

mocked: $(READY)          ## Only tests with stubbed market data
	$(PYTEST) -n $(WORKERS) -m mocked --browser $(BROWSER) --clean-alluredir

baselines: $(READY)       ## Rewrite visual baselines for this OS
	$(PYTEST) tests/visual --update-baselines --browser chromium --browser firefox --browser webkit

report:                   ## Build one HTML file from the last results (needs Node.js)
	npx --yes allure@3 awesome --single-file --output allure-report allure-results

lint: $(READY)            ## ruff, mypy and project rules
	$(VENV)/bin/ruff check .
	$(VENV)/bin/ruff format --check .
	$(VENV)/bin/mypy
	$(VENV)/bin/python scripts/check_tests.py

hooks: $(READY)           ## Run these checks before every commit
	$(VENV)/bin/pre-commit install

clean:
	rm -rf allure-results allure-results-* allure-report test-results test-results-*
