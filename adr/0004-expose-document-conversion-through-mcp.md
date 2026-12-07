---
status: accepted
date: 2026-12-07
decision-makers: [Project maintainers]
consulted: []
informed: []
---

# Expose document conversion through MCP

## Context and Problem Statement

The service provides document conversion and supported-format discovery through REST. MCP clients also need to call these capabilities without changing the existing REST API or its startup behavior.

## Decision Drivers

* Make the existing conversion capabilities available to MCP clients.
* Keep conversion behavior and result fields consistent across REST and MCP.
* Support both local stdio clients and clients connecting over HTTP.
* Start REST and MCP HTTP together by default in the Docker image.
* Reuse the existing local converter registry.

## Considered Options

* Add an MCP server with stdio and Streamable HTTP transports, started with REST by the default container command.
* Replace or wrap the REST service with an MCP-only interface.
* Run REST and MCP HTTP in separate containers by default.

## Decision Outcome

Chosen option: "Add an MCP server with stdio and Streamable HTTP transports, started with REST by the default container command", because it serves local and remote MCP clients and makes both HTTP interfaces available from the standard container run command.

### Consequences

* Good, because MCP tools reuse the current converter registry and mirror the REST response shapes.
* Good, because stdio MCP clients can launch the server independently and HTTP clients can use a separate port.
* Good, because the default Docker command starts REST and MCP HTTP together and coordinates their shutdown.
* Bad, because the project now has an additional runtime dependency and deployment mode.
* Bad, because document bytes must be base64-encoded in MCP tool input.

### Confirmation

The MCP server registers `convert` and `supported` tools. `convert` accepts a filename and base64-encoded bytes, returns the REST conversion fields, and includes the supplied document ID or generates a UUID. The MCP module runs over stdio by default and offers Streamable HTTP on port 3244 when selected explicitly. The Docker image runs REST and MCP HTTP together by default, using `src/doc2md/run_services.py` to coordinate their lifecycle.

## Pros and Cons of the Options

### Add an MCP server with stdio and Streamable HTTP transports

* Good, because local and networked MCP clients are supported.
* Good, because REST remains available with its current startup command and port.
* Good, because the standard Docker invocation makes both HTTP services available together.
* Bad, because the server adds a dependency and a second deployment mode.

### Replace or wrap the REST service with an MCP-only interface

* Good, because there would be one interface to operate.
* Bad, because existing REST clients would lose their current integration or require a migration.
* Bad, because it would change the established service contract unnecessarily.

### Add only an HTTP MCP transport

* Good, because it would support networked MCP clients.
* Bad, because local clients would need an HTTP service instead of launching a stdio process.

### Run REST and MCP HTTP in separate containers by default

* Good, because each container has one service process to supervise.
* Bad, because users must build or start two containers to access both HTTP interfaces.

## More Information

The MCP server is implemented in `src/doc2md/mcp_server.py`. Install the official Python SDK with `mcp>=2.3.0,<3.0.0`. MCP uses Streamable HTTP at `/mcp` on port 3244; REST remains on port 3243. The default container launcher starts both HTTP services and stops the sibling service if either one exits. See the [README](../README.md#use-the-mcp-server) for invocation and client configuration examples.
