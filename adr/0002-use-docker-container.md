---
status: accepted
date: 2026-11-30
decision-makers: [Project owner]
consulted: []
informed: []
---

# Run the Service in a Docker Container

## Context and Problem Statement

The document-to-Markdown REST service needs a runtime and deployment approach. Should it run directly on a host environment or be packaged and run as a Docker container?

## Decision Drivers

* Provide a consistent runtime for the Python service and its document extraction dependencies.
* Make the service straightforward to deploy across environments that support Docker.
* Keep the service's runtime configuration explicit and reproducible.

## Considered Options

* Run the service in a Docker container.
* Install and run the service directly on each host.

## Decision Outcome

Chosen option: "Run the service in a Docker container", because container packaging provides a consistent, portable runtime for the API and its document extraction toolchain.

### Consequences

* Good, because the Python runtime and application dependencies can be packaged together.
* Good, because deployment uses a consistent image across Docker-compatible environments.
* Bad, because the project must maintain the Docker build and account for container image size and updates.

### Confirmation

Provide a root-level `Dockerfile` and verify that the image starts the REST service and exposes its configured port. Keep runtime configuration external to the image where appropriate.

## Pros and Cons of the Options

### Run the service in a Docker container

* Good, because the runtime and dependencies can be packaged consistently.
* Good, because the same image can be promoted between Docker-compatible environments.
* Bad, because image builds and base image updates add maintenance work.

### Install and run the service directly on each host

* Good, because it avoids building and operating a container image.
* Bad, because runtime and dependency setup must be repeated and kept consistent on each host.

## More Information

The service is implemented in Python; see [ADR 0001](0001-use-python.md). This decision selects containerized runtime and packaging, not a specific deployment platform or orchestration system.
