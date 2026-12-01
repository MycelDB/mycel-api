.PHONY: breaking contracts-check format format-check generate-semantic-operation-map lint test

BUF ?= buf
BREAKING_AGAINST ?=

lint:
	$(BUF) lint

format:
	$(BUF) format -w

format-check:
	$(BUF) format --diff --exit-code

breaking:
ifndef BREAKING_AGAINST
	$(error set BREAKING_AGAINST=<baseline>, for example a release tag, branch, or Buf module reference)
endif
	$(BUF) breaking --against $(BREAKING_AGAINST)

generate-semantic-operation-map:
	python3 scripts/generate-semantic-operation-map.py

contracts-check:
	python3 scripts/generate-semantic-operation-map.py --check
	python3 scripts/check-semantic-refactoring-contracts.py

test: lint format-check contracts-check
