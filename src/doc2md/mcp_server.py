"""MCP server exposing the local document conversion tools."""

import argparse
import base64
import binascii
import hashlib
import uuid

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from .local import (
    EncryptedPdfError,
    InvalidDocumentEncodingError,
    InvalidDocxError,
    InvalidPdfError,
    LocalExtractor,
    NoExtractableTextError,
    UnsupportedFileTypeError,
)


HOST = "0.0.0.0"
PORT = 3244
MAX_REQUEST_BODY_SIZE = 64 * 1024 * 1024
LOCAL_EXTRACTOR = LocalExtractor()
SERVER = MCPServer("Doc2MdConverter")


def _safe_filename(filename: str) -> str:
    """Match the REST API's filename handling for uploaded documents."""
    return filename.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]


def _conversion_error(error: Exception) -> ToolError:
    """Translate extraction errors to the REST API's error codes."""
    if isinstance(error, UnsupportedFileTypeError):
        code = "unsupported_file_type"
    elif isinstance(error, InvalidDocumentEncodingError):
        code = "invalid_document_encoding"
    elif isinstance(error, InvalidPdfError):
        code = "invalid_pdf"
    elif isinstance(error, InvalidDocxError):
        code = "invalid_docx"
    elif isinstance(error, EncryptedPdfError):
        code = "encrypted_pdf"
    elif isinstance(error, NoExtractableTextError):
        code = "no_extractable_text"
    else:
        raise error
    return ToolError(f"{code}: {error}")


@SERVER.tool()
def convert(
    filename: str,
    content_base64: str,
    document_id: str | None = None,
) -> dict[str, object]:
    """Convert a base64-encoded document to Markdown with REST-compatible metadata."""
    safe_filename = _safe_filename(filename)
    if not safe_filename:
        raise ToolError("filename_required")

    try:
        content = base64.b64decode(content_base64, validate=True)
    except (binascii.Error, ValueError) as error:
        raise ToolError(
            "invalid_base64: content_base64 must contain valid base64 data"
        ) from error

    try:
        markdown = LOCAL_EXTRACTOR.extract(safe_filename, content)
        content_type = LOCAL_EXTRACTOR.content_type_for(safe_filename)
    except (
        UnsupportedFileTypeError,
        InvalidDocumentEncodingError,
        InvalidPdfError,
        InvalidDocxError,
        EncryptedPdfError,
        NoExtractableTextError,
    ) as error:
        raise _conversion_error(error) from error

    return {
        "contents": markdown,
        "keywords": [],
        "metadata": {
            "md5_hash": hashlib.md5(content, usedforsecurity=False).hexdigest(),
            "size": len(content),
            "filename": safe_filename,
            "document_id": document_id or str(uuid.uuid4()),
            "content_type": content_type,
        },
    }


@SERVER.tool()
def supported() -> dict[str, object]:
    """List the locally supported document formats using the REST response shape."""
    return {"metadata": LOCAL_EXTRACTOR.supported_file_types()}


def main() -> None:
    """Run MCP over stdio (default) or Streamable HTTP."""
    parser = argparse.ArgumentParser(description="Doc2MdConverter MCP server")
    parser.add_argument(
        "--transport",
        choices=("stdio", "streamable-http"),
        default="stdio",
        help="MCP transport (default: stdio)",
    )
    parser.add_argument("--host", default=HOST, help=f"HTTP bind host (default: {HOST})")
    parser.add_argument("--port", type=int, default=PORT, help=f"HTTP port (default: {PORT})")
    args = parser.parse_args()

    if args.transport == "stdio":
        SERVER.run(transport="stdio")
    else:
        SERVER.run(
            transport="streamable-http",
            host=args.host,
            port=args.port,
            max_request_body_size=MAX_REQUEST_BODY_SIZE,
        )


if __name__ == "__main__":
    main()
