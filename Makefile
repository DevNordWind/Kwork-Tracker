.DEFAULT_GOAL := check
RUN := uv run --frozen

.PHONY: fix lint typecheck test check slotscheck test-unit ci

fix:
	$(RUN) ruff check --fix
	$(RUN) ruff format
	$(RUN) tombi format

slotscheck:
	$(RUN) slotscheck -m kworktracker

lint:
	$(RUN) ruff check --no-fix
	$(RUN) ruff format --check
	$(RUN) typos
	$(RUN) tombi format --check
	$(RUN) tombi lint
	uv lock --check

typecheck:
	$(RUN) pyrefly check --no-progress-bar

test-unit:
	$(RUN) pytest tests/unit

test:
	$(RUN) pytest tests --cov

check: lint typecheck test-unit slotscheck

ci: lint typecheck slotscheck test
