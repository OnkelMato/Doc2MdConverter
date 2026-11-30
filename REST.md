# REST API Specification

The service exposes an HTTP REST API on port **3243**. Documents are sent as the **raw request body**; `multipart/form-data` is not supported.

## Endpoints

| Method and path | Purpose |
|---|---|
| `GET /heartbeat` | Check whether the service is available |
| `GET /supported` | List supported file formats |
| `POST /convert` | Convert a document to Markdown |

### Check service availability

```http
GET /heartbeat
```

Response: `200 OK`

```json
{"status": "alive"}
```

### List supported formats

```http
GET /supported
```

Response: `200 OK`

```json
{
  "metadata": [
    {"extensions": ".txt", "content_type": "text/plain", "processor": "local"},
    {"extensions": ".md", "content_type": "text/markdown", "processor": "local"},
    {"extensions": ".html", "content_type": "text/html", "processor": "local"},
    {"extensions": ".htm", "content_type": "text/html", "processor": "local"},
    {"extensions": ".pdf", "content_type": "application/pdf", "processor": "local"},
    {
      "extensions": ".docx",
      "content_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
      "processor": "local"
    }
  ]
}
```

## Convert a document

```http
POST /convert
Content-Type: application/octet-stream
Content-Disposition: attachment; filename="report.docx"
X-Document-ID: import-2026-001

<raw file bytes>
```

A filename is required. It can be supplied using `X-Filename` instead; if both filename headers are present, `X-Filename` takes precedence. The file extension determines which converter is used. `X-Document-ID` is optional: the service returns the supplied value or generates a UUID if the header is omitted.

Successful response: `200 OK`, `Content-Type: application/json; charset=utf-8`

```json
{
  "contents": "# Report\n\nDocument contents as Markdown.",
  "keywords": [],
  "metadata": {
    "md5_hash": "e2fc714c4727ee9395f324cd2e7f331f",
    "size": 18342,
    "filename": "report.docx",
    "document_id": "import-2026-001",
    "content_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
  }
}
```

`size` is the number of uploaded bytes. `md5_hash` is calculated from the original file. `content_type` is determined from the file extension; the incoming `Content-Type` header does not select the converter.

### cURL example

```sh
curl -X POST \
  -H 'Content-Type: application/octet-stream' \
  -H 'Content-Disposition: attachment; filename="report.pdf"' \
  -H 'X-Document-ID: import-2026-001' \
  --data-binary @report.pdf \
  http://localhost:3243/convert
```

### Python example

```python
import requests

with open("report.pdf", "rb") as document:
    response = requests.post(
        "http://localhost:3243/convert",
        headers={
            "Content-Disposition": 'attachment; filename="report.pdf"',
            "X-Document-ID": "import-2026-001",
        },
        data=document,
        timeout=120,
    )

response.raise_for_status()
result = response.json()
markdown = result["contents"]
document_id = result["metadata"]["document_id"]
```

## Errors

Errors are returned as JSON with an `error` field and, when available, a `detail` field.

| HTTP status | Meaning |
|---|---|
| `400` | Filename missing, incomplete upload, invalid UTF-8, or malformed PDF/DOCX |
| `411` | Valid `Content-Length` is missing |
| `415` | File extension is not supported |
| `422` | PDF is password-protected or contains no locally extractable text |
| `404` | Unknown path |

TXT and Markdown files must use UTF-8 encoding. PDF text extraction does not perform OCR; images embedded in DOCX files are not OCR-processed either.
