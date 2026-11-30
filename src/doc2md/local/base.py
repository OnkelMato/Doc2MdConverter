"""Base class and errors shared by local conversion strategies."""

from abc import ABC, abstractmethod


class LocalConversionError(ValueError):
    """Base error for local document conversion failures."""


class UnsupportedFileTypeError(LocalConversionError):
    """Raised when no local converter supports the document extension."""


class InvalidDocumentEncodingError(LocalConversionError):
    """Raised when a text document is not valid UTF-8."""


class InvalidPdfError(LocalConversionError):
    """Raised when a PDF cannot be read."""


class InvalidDocxError(LocalConversionError):
    """Raised when a DOCX file cannot be read."""


class EncryptedPdfError(LocalConversionError):
    """Raised when a PDF requires a password."""


class NoExtractableTextError(LocalConversionError):
    """Raised when a document contains no text that can be extracted locally."""


class LocalConverter(ABC):
    """Strategy interface implemented by each local file converter."""

    extensions: tuple[str, ...] = ()
    content_type = "application/octet-stream"

    @abstractmethod
    def convert(self, content: bytes) -> str:
        """Convert document bytes into Markdown text."""


def decode_utf8(content: bytes, extension: str) -> str:
    """Decode text-based documents as UTF-8, removing an optional BOM."""
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise InvalidDocumentEncodingError(
            f"{extension} documents must use UTF-8 encoding"
        ) from error
