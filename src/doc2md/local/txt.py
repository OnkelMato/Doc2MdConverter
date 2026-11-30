"""Plain-text to Markdown conversion strategy."""

from .base import LocalConverter, decode_utf8


class TxtConverter(LocalConverter):
    """Pass UTF-8 plain text through as Markdown-compatible text."""

    extensions = (".txt",)
    content_type = "text/plain"

    def convert(self, content: bytes) -> str:
        return decode_utf8(content, ".txt")
