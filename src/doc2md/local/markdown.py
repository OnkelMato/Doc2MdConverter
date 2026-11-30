"""Markdown file pass-through conversion strategy."""

from .base import LocalConverter, decode_utf8


class MarkdownFileConverter(LocalConverter):
    """Pass UTF-8 Markdown through unchanged."""

    extensions = (".md",)
    content_type = "text/markdown"

    def convert(self, content: bytes) -> str:
        return decode_utf8(content, ".md")
