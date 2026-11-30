"""Local document-to-Markdown extractors."""

from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile

from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from docx.table import Table
from docx.text.paragraph import Paragraph
from lxml.etree import XMLSyntaxError
from markdownify import markdownify
from pypdf import PdfReader
from pypdf.errors import PdfReadError


class UnsupportedFileTypeError(ValueError):
    """Raised when no local extractor supports the document extension."""


class InvalidDocumentEncodingError(ValueError):
    """Raised when a text document is not valid UTF-8."""


class InvalidPdfError(ValueError):
    """Raised when a PDF cannot be read."""


class InvalidDocxError(ValueError):
    """Raised when a DOCX file cannot be read."""


class EncryptedPdfError(ValueError):
    """Raised when a PDF requires a password."""


class NoExtractableTextError(ValueError):
    """Raised when a document contains no text that can be extracted locally."""


class LocalExtractor:
    """Extract text from document formats supported by local tooling."""

    _EXTRACTORS = {
        ".txt": "text/plain",
        ".md": "text/markdown",
        ".html": "text/html",
        ".htm": "text/html",
        ".pdf": "application/pdf",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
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
        if extension == ".docx":
            return self._extract_docx(content)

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

    def _extract_docx(self, content: bytes) -> str:
        """Convert DOCX paragraphs, lists, and tables to Markdown."""
        try:
            document = Document(BytesIO(content))
            blocks = []
            for element in document.iter_inner_content():
                if isinstance(element, Paragraph):
                    block = self._paragraph_to_markdown(element)
                elif isinstance(element, Table):
                    block = self._table_to_markdown(element)
                else:
                    continue
                if block:
                    blocks.append(block)
        except (BadZipFile, KeyError, PackageNotFoundError, ValueError, XMLSyntaxError) as error:
            raise InvalidDocxError("The uploaded file is not a readable DOCX document") from error

        markdown = "\n\n".join(blocks).strip()
        if not markdown:
            raise NoExtractableTextError(
                "The DOCX contains no extractable text; embedded images are not processed"
            )
        return markdown

    @staticmethod
    def _paragraph_to_markdown(paragraph: Paragraph) -> str:
        """Convert a DOCX paragraph and its common semantic styles."""
        text = paragraph.text.strip()
        if not text:
            return ""

        style_name = paragraph.style.name if paragraph.style else ""
        if style_name.startswith("Heading "):
            try:
                level = int(style_name.split(maxsplit=1)[1])
            except (IndexError, ValueError):
                level = 1
            return f"{'#' * max(1, min(level, 6))} {text}"
        if style_name == "Title":
            return f"# {text}"
        if style_name.startswith("List Bullet"):
            return f"- {text}"
        if style_name.startswith("List Number"):
            return f"1. {text}"
        return text

    @staticmethod
    def _table_to_markdown(table: Table) -> str:
        """Convert a DOCX table to a Markdown table."""
        rows = [
            [
                cell.text.strip().replace("|", "\\|").replace("\n", "<br>")
                for cell in row.cells
            ]
            for row in table.rows
        ]
        if not rows:
            return ""

        column_count = max(len(row) for row in rows)
        normalized_rows = [row + [""] * (column_count - len(row)) for row in rows]
        header = normalized_rows[0]
        separator = ["---"] * column_count
        markdown_rows = [header, separator, *normalized_rows[1:]]
        return "\n".join("| " + " | ".join(row) + " |" for row in markdown_rows)

    def content_type_for(self, filename: str) -> str:
        """Return the canonical content type for a supported filename."""
        extension = Path(filename).suffix.lower()
        try:
            return self._EXTRACTORS[extension]
        except KeyError as error:
            raise UnsupportedFileTypeError(extension or "(no extension)") from error
