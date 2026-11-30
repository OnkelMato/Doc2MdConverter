# Repository Guidelines

## Project Structure

The service accepts documents over a REST API and returns their contents as Markdown and corresponding metadata. Keep application code under `src/`, organized into focused modules for API routes, document extraction, and shared configuration. Put automated tests under `tests/` and keep container build files, such as `Dockerfile`, at the repository root. Add fixtures only when they are small, non-sensitive sample documents.

## REST Endpoints

The initial service exposes `GET /heartbeat`, which returns `{"status": "alive"}` when running.

`POST /convert` accepts a raw document body with a `Content-Disposition` filename and currently converts UTF-8 `.txt`, `.md`, `.html`, `.htm`, `.pdf`, and `.docx` files using `src/doc2md/local_extraction.py`. HTML conversion uses `markdownify`; PDF text extraction uses `pypdf`; DOCX extraction uses `python-docx`. `GET /supported` lists local formats. Keep extraction logic in the local extractor rather than route handlers.

Clients may send `X-Document-ID`; the service returns its value in `metadata.document_id`. If omitted, the service generates a UUID.

The following command is used to invoke the service

    curl -X POST \
    -H "Content-Type: application/octet-stream" \
    -H 'Content-Disposition: attachment; filename="notes.txt"' \
    -H 'X-Document-ID: client-doc-123' \
    --data-binary "@notes.txt" \
    http://localhost:3243/convert

The result json is as follows

    {
        "contents": "<markdown contents>",
        "keywords": [
            "keyword 1",
            "keyword 2"
        ],
        "metadata": {
            "md5_hash": "hash",
            "size": 123,
            "filename": "name of the file",
            "document_id": "id of the document",
            "content_type": "content type of the document"
        }
    }

The following command is used to get a list of supported file types

    curl -X GET http://localhost:3243/supported

The result json is as follows

    {
        "metadata": [
        {
            "extensions": "extensions with dot and comma separated",
            "content_type": "content type",
            "processor": "local|ai"
        },
        {
            "extensions": "extensions with dot and comma separated",
            "content_type": "content type",
            "processor": "local|ai"
        },
        ]
    }


 
## Architectural Decision Records

Keep architecture decision records in lowercase `adr/` and follow the MADR format in `adr/template.md`. Copy the template to a zero-padded, sequential filename such as `0001-document-extraction-library.md`; set its status and date, explain the context and drivers, compare options, and record the outcome and consequences. Add each record to `adr/README.md`. When a decision is superseded, update its status and link the replacement without rewriting its historical rationale.

## Development and Docker Commands

Use a virtual environment for local work. Start the service from the repository root with `PYTHONPATH=src python -m doc2md`. Common project commands are:

- `python -m pytest` — run the test suite.
- `docker build -t doc2md .` — build the service image from the root `Dockerfile`.
- `docker run --rm -p 3243:3243 doc2md` — run the container and expose the API locally; adjust the port to match the configured server.

Run these from the repository root. Keep local secrets in environment variables or an ignored `.env` file; never bake credentials into the image.


## Python Style

Use four spaces for indentation, descriptive `snake_case` names for modules, functions, and variables, and `PascalCase` for classes. Keep route handlers thin and put format-specific extraction logic in separate functions or modules. Add type hints to public interfaces and document non-obvious extraction behavior. Follow any formatter or linter configuration added to the repository; none is configured yet.

## Testing

Use `pytest` for unit and API tests, with test files named `test_*.py`. Cover supported document formats, malformed or unsupported uploads, and Markdown output. Keep tests deterministic and avoid including confidential document content. Run `python -m pytest` before submitting changes.

## Commits and Pull Requests

The Git history contains only an initial commit, so no established commit convention is available. Use short, imperative commit subjects (for example, `Add PDF extraction endpoint`). Pull requests should explain the change, list validation performed, link any relevant issue, and include API examples when behavior or response formats change.
