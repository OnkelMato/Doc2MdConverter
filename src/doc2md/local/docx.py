"""DOCX to Markdown conversion strategy."""

from io import BytesIO
from zipfile import BadZipFile

from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from docx.table import Table
from docx.text.paragraph import Paragraph
from lxml.etree import XMLSyntaxError

from .base import InvalidDocxError, LocalConverter, NoExtractableTextError


class DocxConverter(LocalConverter):
    """Convert DOCX paragraphs, lists, and tables to Markdown."""

    extensions = (".docx",)
    content_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

    def convert(self, content: bytes) -> str:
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
            raise InvalidDocxError(
                "The uploaded file is not a readable DOCX document"
            ) from error

        markdown = "\n\n".join(blocks).strip()
        if not markdown:
            raise NoExtractableTextError(
                "The DOCX contains no extractable text; embedded images are not processed"
            )
        return markdown

    @staticmethod
    def _paragraph_to_markdown(paragraph: Paragraph) -> str:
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
        markdown_rows = [normalized_rows[0], ["---"] * column_count, *normalized_rows[1:]]
        return "\n".join("| " + " | ".join(row) + " |" for row in markdown_rows)
