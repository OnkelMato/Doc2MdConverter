# Architecture Decision Records

This directory contains the project's architecture decision records (ADRs), written in the [MADR](https://github.com/adr/madr) format.

## Creating a decision

1. Copy [`template.md`](template.md).
2. Name the record with the next zero-padded number and a short kebab-case title, for example `0001-document-extraction-library.md`.
3. Fill in the context, drivers, considered options, decision outcome, and consequences. Remove optional sections that do not add value.
4. Add the new record to the list below and link related decisions where useful.

Keep accepted decisions as historical records. When a decision changes, mark the earlier record as superseded and link the replacement.

## Decisions

- [0001: Use Python as the programming language](0001-use-python.md)
- [0002: Run the service in a Docker container](0002-use-docker-container.md)
- [0003: Use a hybrid document extraction model](0003-hybrid-document-extraction.md)
- [0004: Expose document conversion through MCP](0004-expose-document-conversion-through-mcp.md)
