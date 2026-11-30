"""Minimal REST service entry point."""

import hashlib
import json
import uuid
from email.message import Message
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from .local_extraction import (
    EncryptedPdfError,
    InvalidDocumentEncodingError,
    InvalidDocxError,
    InvalidPdfError,
    LocalExtractor,
    NoExtractableTextError,
    UnsupportedFileTypeError,
)


HOST = "0.0.0.0"
PORT = 3243
LOCAL_EXTRACTOR = LocalExtractor()


class RequestHandler(BaseHTTPRequestHandler):
    """Handle HTTP requests for the service."""

    server_version = "Doc2MdConverter"
    sys_version = ""

    def do_GET(self) -> None:
        """Handle heartbeat and supported-format requests."""
        path = urlsplit(self.path).path
        if path == "/supported":
            self._send_json(200, {"metadata": LOCAL_EXTRACTOR.supported_file_types()})
            return

        if path != "/heartbeat":
            self._send_json(404, {"error": "not_found"})
            return

        self._send_json(200, {"status": "alive"})

    def do_POST(self) -> None:
        """Convert a raw document upload to Markdown."""
        if urlsplit(self.path).path != "/convert":
            self._send_json(404, {"error": "not_found"})
            return

        filename = self._uploaded_filename()
        if not filename:
            self._send_json(400, {"error": "filename_required"})
            return

        try:
            content_length = int(self.headers.get("Content-Length", ""))
            if content_length < 0:
                raise ValueError
        except ValueError:
            self._send_json(411, {"error": "valid_content_length_required"})
            return

        content = self.rfile.read(content_length)
        if len(content) != content_length:
            self._send_json(400, {"error": "incomplete_upload"})
            return

        try:
            markdown = LOCAL_EXTRACTOR.extract(filename, content)
            content_type = LOCAL_EXTRACTOR.content_type_for(filename)
        except UnsupportedFileTypeError as error:
            self._send_json(415, {"error": "unsupported_file_type", "detail": str(error)})
            return
        except InvalidDocumentEncodingError as error:
            self._send_json(400, {"error": "invalid_document_encoding", "detail": str(error)})
            return
        except InvalidPdfError as error:
            self._send_json(400, {"error": "invalid_pdf", "detail": str(error)})
            return
        except InvalidDocxError as error:
            self._send_json(400, {"error": "invalid_docx", "detail": str(error)})
            return
        except EncryptedPdfError as error:
            self._send_json(422, {"error": "encrypted_pdf", "detail": str(error)})
            return
        except NoExtractableTextError as error:
            self._send_json(422, {"error": "no_extractable_text", "detail": str(error)})
            return

        response = {
            "contents": markdown,
            "keywords": [],
            "metadata": {
                "md5_hash": hashlib.md5(content, usedforsecurity=False).hexdigest(),
                "size": len(content),
                "filename": filename,
                "document_id": self.headers.get("X-Document-ID") or str(uuid.uuid4()),
                "content_type": content_type,
            },
        }
        self._send_json(200, response)

    def _uploaded_filename(self) -> str | None:
        """Read a filename from common raw-upload headers."""
        filename = self.headers.get("X-Filename")
        if filename:
            return filename.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]

        disposition = self.headers.get("Content-Disposition")
        if not disposition:
            return None

        message = Message()
        message["content-disposition"] = disposition
        filename = message.get_filename()
        if filename:
            return filename.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
        return None

    def _send_json(self, status: int, payload: dict[str, object]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    """Start the HTTP server on the service port."""
    server = ThreadingHTTPServer((HOST, PORT), RequestHandler)
    print(f"Doc2MdConverter listening on {HOST}:{PORT}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Shutting down Doc2MdConverter", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
