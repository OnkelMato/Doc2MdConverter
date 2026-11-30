"""PDF text extraction conversion strategy."""

from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from .base import (
    EncryptedPdfError,
    InvalidPdfError,
    LocalConverter,
    NoExtractableTextError,
)


class PdfConverter(LocalConverter):
    """Extract text from PDF pages and join it as Markdown-compatible text."""

    extensions = (".pdf",)
    content_type = "application/pdf"

    def convert(self, content: bytes) -> str:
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
