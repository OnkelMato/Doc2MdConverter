---
status: accepted
date: 2026-11-30
decision-makers: [Project owner]
consulted: []
informed: []
---

# Use a Hybrid Document Extraction Model

## Context and Problem Statement

The service accepts documents in different formats and returns their contents as Markdown. Some formats have suitable out-of-the-box local extraction tools, while complex formats or formats without suitable local tooling may need more advanced interpretation. Should every document use the same extraction approach, or should the service select an approach based on the document type and available tooling?

## Decision Drivers

* Use local extraction when suitable tools already support the document format.
* Support complex documents and formats without suitable out-of-the-box local tools.
* Balance extraction quality with operational cost and complexity.

## Considered Options

* Use local extraction tooling for all documents.
* Use an AI model for all documents.
* Use local extraction for supported formats and an AI model for complex or otherwise unsupported formats.

## Decision Outcome

Chosen option: "Use local extraction for supported formats and an AI model for complex or otherwise unsupported formats", because it uses available local tooling where it fits and provides an AI-based path for documents those tools cannot handle well.

### Consequences

* Good, because supported document types can be processed with local extraction tools.
* Good, because complex formats and formats without suitable local tools have an alternate extraction path.
* Bad, because the service must maintain routing logic and may produce differences in output between extraction paths.
* Bad, because AI-based extraction can add cost, latency, and external data handling requirements.

### Confirmation

Maintain an explicit mapping from supported document types to local extractors or the AI path. Test representative files through each path and verify that both produce the expected Markdown response structure. Review privacy, cost, and latency requirements before enabling an AI provider in a deployment.

## Pros and Cons of the Options

### Use local extraction tooling for all documents

* Good, because extraction can run locally for formats with suitable tools.
* Bad, because complex formats or formats without adequate local tooling may be unsupported or yield poor results.

### Use an AI model for all documents

* Good, because one extraction approach can support a broad range of document formats.
* Bad, because documents with suitable local tools would still incur AI processing cost and latency.
* Bad, because sending documents to an AI provider may require additional privacy and data handling controls.

### Use a hybrid extraction model

* Good, because local tools can handle formats they support, while AI can cover complex or unsupported formats.
* Bad, because routing, testing, and maintenance span multiple extraction paths.
* Bad, because output quality and operational characteristics can differ by path.

## More Information

This decision selects the high-level extraction strategy. It does not select specific local libraries, AI models or providers, or detailed routing criteria.
