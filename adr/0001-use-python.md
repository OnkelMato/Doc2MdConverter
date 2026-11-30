---
status: accepted
date: 2026-11-30
decision-makers: [Project owner]
consulted: []
informed: []
---

# Use Python as the Programming Language

## Context and Problem Statement

The service receives documents through a REST API, extracts their contents as Markdown, and runs in a Docker container. The project needs a primary programming language for implementing the API and document extraction pipeline. Should the service use Python or C#?

## Decision Drivers

* Access to a suitable document extraction toolchain.
* Support for implementing and operating the REST service in a Docker container.
* A language choice that fits the project's core document-to-Markdown purpose.

## Considered Options

* Python
* C#

## Decision Outcome

Chosen option: "Python", because its document extraction toolchain fits the service's core requirement to process varied documents and produce Markdown.

### Consequences

* Good, because the service can use Python's document processing ecosystem for extraction work.
* Good, because the API and extraction pipeline can be implemented in one language.
* Bad, because the project will not use the C# toolchain or its existing ecosystem.

### Confirmation

Keep the service implementation and its document extraction dependencies in Python. Review new extraction dependencies for format coverage and compatibility with the container build.

## Pros and Cons of the Options

### Python

* Good, because its document extraction toolchain aligns with the main purpose of the service.
* Good, because Python supports implementing both the REST API and extraction pipeline.
* Bad, because dependency and runtime versions need to be managed for reproducible container builds.

### C#

* Good, because it is a capable language for building REST services and containerized applications.
* Bad, because the project is choosing Python's document extraction toolchain instead.

## More Information

The service's primary output is Markdown extracted from uploaded documents. This decision covers the implementation language; it does not select a specific web framework or extraction library.
