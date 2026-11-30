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

## Run with Docker

```sh
docker build -t doc2mdconverter .
docker run --rm -p 3243:3243 doc2mdconverter
```

## Run from GitHub Container Registry

The GitHub Actions workflow publishes the `latest` tag for `ghcr.io/onkelmato/doc2mdconverter` when there is a push to `main`. You can also run the workflow manually from GitHub Actions.

```sh
docker pull ghcr.io/onkelmato/doc2mdconverter:latest
docker run --rm -p 3243:3243 ghcr.io/onkelmato/doc2mdconverter:latest
```

For anonymous pulls, set the published package visibility to Public in GitHub. For a private package, run `docker login ghcr.io` with an account that has package access before pulling.
