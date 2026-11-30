"""HTML to Markdown conversion strategy."""

from markdownify import markdownify

from .base import LocalConverter, decode_utf8


class HtmlConverter(LocalConverter):
    """Convert HTML documents to Markdown with markdownify."""

    extensions = (".html", ".htm")
    content_type = "text/html"

    def convert(self, content: bytes) -> str:
        html = decode_utf8(content, self.extensions[0])
        return markdownify(
            html,
            heading_style="ATX",
            bullets="-",
            strip=["head", "script", "style", "noscript"],
        ).strip()
