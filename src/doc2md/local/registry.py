"""Registry that selects a local converter strategy by file extension."""

from collections.abc import Sequence
from pathlib import Path

from .base import LocalConverter, UnsupportedFileTypeError
from .docx import DocxConverter
from .html import HtmlConverter
from .markdown import MarkdownFileConverter
from .pdf import PdfConverter
from .txt import TxtConverter


class LocalExtractor:
    """Dispatch document conversion to a strategy for its file type."""

    def __init__(self, converters: Sequence[LocalConverter] | None = None) -> None:
        strategies = converters if converters is not None else (
            TxtConverter(),
            MarkdownFileConverter(),
            HtmlConverter(),
            PdfConverter(),
            DocxConverter(),
        )
        self._converters_by_extension = {
            extension: converter
            for converter in strategies
            for extension in converter.extensions
        }
        if len(self._converters_by_extension) != sum(
            len(converter.extensions) for converter in strategies
        ):
            raise ValueError("Local converter strategies contain duplicate extensions")

    def extract(self, filename: str, content: bytes) -> str:
        """Convert a document using the strategy registered for its extension."""
        return self._converter_for(filename).convert(content)

    def content_type_for(self, filename: str) -> str:
        """Return the registered converter's content type for this filename."""
        return self._converter_for(filename).content_type

    def supported_file_types(self) -> list[dict[str, str]]:
        """Return supported local formats in registration order."""
        return [
            {
                "extensions": extension,
                "content_type": converter.content_type,
                "processor": "local",
            }
            for extension, converter in self._converters_by_extension.items()
        ]

    def _converter_for(self, filename: str) -> LocalConverter:
        extension = Path(filename).suffix.lower()
        try:
            return self._converters_by_extension[extension]
        except KeyError as error:
            raise UnsupportedFileTypeError(extension or "(no extension)") from error
