"""Local document-to-Markdown extractors."""

from io import BytesIO
from pathlib import Path

from markdownify import markdownify
from pypdf import PdfReader
from pypdf.errors import PdfReadError


class UnsupportedFileTypeError(ValueError):
    """Raised when no local extractor supports the document extension."""


class InvalidDocumentEncodingError(ValueError):
    """Raised when a text document is not valid UTF-8."""


class InvalidPdfError(ValueError):
    """Raised when a PDF cannot be read."""


class EncryptedPdfError(ValueError):
    """Raised when a PDF requires a password."""


class NoExtractableTextError(ValueError):
    """Raised when a PDF contains no text that can be extracted locally."""


class LocalExtractor:
    """Extract text from document formats supported by local tooling."""

    _EXTRACTORS = {
        ".txt": "text/plain",
        ".md": "text/markdown",
        ".html": "text/html",
        ".htm": "text/html",
        ".pdf": "application/pdf",
    }

    def supported_file_types(self) -> list[dict[str, str]]:
        """Return the local file types supported by this extractor."""
        return [
            {
                "extensions": extension,
                "content_type": content_type,
                "processor": "local",
            }
            for extension, content_type in self._EXTRACTORS.items()
        ]

    def extract(self, filename: str, content: bytes) -> str:
        """Convert a supported local document to Markdown text."""
        extension = Path(filename).suffix.lower()
        if extension not in self._EXTRACTORS:
            raise UnsupportedFileTypeError(extension or "(no extension)")

        if extension == ".pdf":
            return self._extract_pdf(content)

        try:
            # utf-8-sig also removes a UTF-8 byte-order mark when present.
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError as error:
            raise InvalidDocumentEncodingError(
                f"{extension} documents must use UTF-8 encoding"
            ) from error

        if extension in {".html", ".htm"}:
            return markdownify(
                text,
                heading_style="ATX",
                bullets="-",
                strip=["head", "script", "style", "noscript"],
            ).strip()

        return text

    def _extract_pdf(self, content: bytes) -> str:
        """Extract text from a PDF and return it as Markdown-compatible text."""
        try:
            reader = PdfReader(BytesIO(content))
            if reader.is_encrypted:
                raise EncryptedPdfError("Password-protected PDFs are not supported")

            pages = [page.extract_text() or "" for page in reader.pages]
        except PdfReadError as error:
            raise InvalidPdfError("The uploaded file is not a readable PDF") from error

        markdown = "\n\n".join(page.strip() for page in pages if page.strip())
        if not markdown:
            raise NoExtractableTextError(
                "The PDF contains no extractable text; scanned PDFs require OCR"
            )
        return markdown

    def content_type_for(self, filename: str) -> str:
        """Return the canonical content type for a supported filename."""
        extension = Path(filename).suffix.lower()
        try:
            return self._EXTRACTORS[extension]
        except KeyError as error:
            raise UnsupportedFileTypeError(extension or "(no extension)") from error
