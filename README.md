# Doc2MdConverter

## Run locally

The REST service listens on port `3243`. Install its dependencies, then start it:

```sh
python -m pip install -r requirements.txt
PYTHONPATH=src python -m doc2md
```

Check the heartbeat endpoint:

```sh
curl http://localhost:3243/heartbeat
```

It returns `{"status": "alive"}` when the service is running.

## Convert a document

Local extraction currently supports UTF-8 `.txt`, `.md`, `.html`, `.htm`, `.pdf`, and `.docx` files through separate converter strategies in `src/doc2md/local/`. HTML files use `markdownify`; PDFs use `pypdf` text extraction; DOCX files use `python-docx` for paragraphs, headings, lists, and tables. Send the file as the raw request body and provide its name in `Content-Disposition`:

```sh
curl -X POST \
  -H 'Content-Type: application/octet-stream' \
  -H 'Content-Disposition: attachment; filename="README.md"' \
  -H 'X-Document-ID: client-doc-123' \
  --data-binary @README.md \
  http://localhost:3243/convert
```

The response contains the Markdown in `contents`, an empty `keywords` array, and document metadata. The value of `X-Document-ID` is returned as `metadata.document_id`; if the header is omitted, the service generates a UUID. `GET /supported` lists the currently configured local formats. Unsupported extensions return HTTP 415; invalid UTF-8 or malformed PDFs/DOCX files return HTTP 400. Encrypted or image-only PDFs return HTTP 422; image-only PDFs and embedded DOCX images are not OCR-processed.

## Use the MCP server

The MCP server exposes `convert` and `supported`, with the same result fields as the REST endpoints. It supports MCP over stdio for local clients and Streamable HTTP on port `3244` for remote clients. It uses the same local converters and supports `.txt`, `.md`, `.html`, `.htm`, `.pdf`, and `.docx` files.

For a stdio client, configure the command to run from the repository root:

```json
{
  "mcpServers": {
    "doc2md": {
      "command": "python",
      "args": ["-m", "doc2md.mcp_server"],
      "env": {"PYTHONPATH": "src"}
    }
  }
}
```

To run the HTTP MCP server separately from REST, use:

```sh
PYTHONPATH=src python -m doc2md.mcp_server --transport streamable-http
```

The endpoint is `http://localhost:3244/mcp`. You can override the bind host and port with `--host` and `--port`. HTTP MCP requests allow bodies up to 64 MiB to accommodate base64-encoded documents.

The `convert` tool accepts a filename, base64-encoded document bytes, and an optional document ID. For example, a client can pass `filename="notes.txt"`, `content_base64="SGVsbG8="`, and `document_id="client-doc-123"`. The returned object has `contents`, `keywords`, and `metadata`, matching `POST /convert`. Conversion failures are reported as MCP tool errors using the REST API's error codes. The `supported` tool returns the same `metadata` list as `GET /supported`.

## Run with Docker

The default container command starts both REST on port `3243` and MCP Streamable HTTP on port `3244`:

```sh
docker build -t doc2mdconverter .
docker run --rm -p 3243:3243 -p 3244:3244 doc2mdconverter
```

The MCP endpoint is available at `http://localhost:3244/mcp`. The container stops both services together if it receives a shutdown signal or if either service exits. To run only REST or only MCP, override the image command with `python -m doc2md` or `python -m doc2md.mcp_server --transport streamable-http --host 0.0.0.0` respectively.

To run only HTTP MCP in a separate container from the same image:

```sh
docker run --rm -p 3244:3244 --entrypoint python doc2mdconverter \
  -m doc2md.mcp_server --transport streamable-http --host 0.0.0.0
```

## Run from GitHub Container Registry

The GitHub Actions workflow publishes the `latest` tag for `ghcr.io/onkelmato/doc2mdconverter` when there is a push to `main`. You can also run the workflow manually from GitHub Actions.

```sh
docker pull ghcr.io/onkelmato/doc2mdconverter:latest
docker run --rm -p 3243:3243 -p 3244:3244 ghcr.io/onkelmato/doc2mdconverter:latest
```

For anonymous pulls, set the published package visibility to Public in GitHub. For a private package, run `docker login ghcr.io` with an account that has package access before pulling.
