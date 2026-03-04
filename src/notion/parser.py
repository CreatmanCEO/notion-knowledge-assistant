"""Notion block parser for extracting text content."""

import io
from typing import Any

from docx import Document
from pypdf import PdfReader

from src.core import get_logger

logger = get_logger(__name__)


class NotionBlockParser:
    """Parser for Notion blocks to extract text content."""

    # Block types that contain rich text
    TEXT_BLOCK_TYPES = {
        "paragraph",
        "heading_1",
        "heading_2",
        "heading_3",
        "bulleted_list_item",
        "numbered_list_item",
        "to_do",
        "toggle",
        "quote",
        "code",
        "callout",
    }

    def parse_blocks(self, blocks: list[dict[str, Any]]) -> str:
        """Parse blocks and extract all text content."""
        texts: list[str] = []

        for block in blocks:
            text = self._parse_block(block)
            if text:
                texts.append(text)

        return "\n".join(texts)

    def _parse_block(self, block: dict[str, Any]) -> str:
        """Parse a single block and return its text content."""
        block_type = block.get("type", "")

        if block_type in self.TEXT_BLOCK_TYPES:
            return self._extract_rich_text(block, block_type)

        if block_type == "child_page":
            return f"[Subpage: {block.get('child_page', {}).get('title', 'Untitled')}]"

        if block_type == "child_database":
            return f"[Database: {block.get('child_database', {}).get('title', 'Untitled')}]"

        if block_type == "table":
            return self._parse_table(block)

        if block_type == "file":
            return self._parse_file(block)

        if block_type == "image":
            caption = self._extract_caption(block, "image")
            return f"[Image: {caption}]" if caption else "[Image]"

        if block_type == "video":
            caption = self._extract_caption(block, "video")
            return f"[Video: {caption}]" if caption else "[Video]"

        if block_type == "bookmark":
            url = block.get("bookmark", {}).get("url", "")
            caption = self._extract_caption(block, "bookmark")
            return f"[Bookmark: {caption or url}]"

        if block_type == "equation":
            expression = block.get("equation", {}).get("expression", "")
            return f"[Equation: {expression}]"

        if block_type == "divider":
            return "---"

        return ""

    def _extract_rich_text(self, block: dict[str, Any], block_type: str) -> str:
        """Extract plain text from rich text array."""
        block_data = block.get(block_type, {})
        rich_text = block_data.get("rich_text", [])

        texts = [item.get("plain_text", "") for item in rich_text]
        text = "".join(texts)

        # Add prefix for certain block types
        if block_type == "to_do":
            checked = block_data.get("checked", False)
            prefix = "[x]" if checked else "[ ]"
            return f"{prefix} {text}"

        if block_type.startswith("heading_"):
            level = block_type[-1]
            return f"{'#' * int(level)} {text}"

        if block_type == "quote":
            return f"> {text}"

        if block_type == "code":
            language = block_data.get("language", "")
            return f"```{language}\n{text}\n```"

        return text

    def _extract_caption(self, block: dict[str, Any], block_type: str) -> str:
        """Extract caption from a block."""
        block_data = block.get(block_type, {})
        caption = block_data.get("caption", [])
        return "".join(item.get("plain_text", "") for item in caption)

    def _parse_table(self, block: dict[str, Any]) -> str:
        """Parse table block (simplified - just note it exists)."""
        return "[Table content]"

    def _parse_file(self, block: dict[str, Any]) -> str:
        """Parse file block and optionally extract content."""
        file_data = block.get("file", {})
        file_type = file_data.get("type", "")

        if file_type == "external":
            url = file_data.get("external", {}).get("url", "")
            return f"[External file: {url}]"

        if file_type == "file":
            file_info = file_data.get("file", {})
            url = file_info.get("url", "")
            name = file_data.get("name", "Unnamed file")

            # Note: In production, you might want to download and parse the file
            # This is a simplified version that just notes the file exists
            return f"[File: {name}]"

        return "[File]"

    @staticmethod
    def extract_text_from_pdf(content: bytes) -> str:
        """Extract text from PDF content."""
        try:
            reader = PdfReader(io.BytesIO(content))
            texts = [page.extract_text() or "" for page in reader.pages]
            return "\n".join(texts)
        except Exception as e:
            logger.error("Failed to parse PDF", error=str(e))
            return ""

    @staticmethod
    def extract_text_from_docx(content: bytes) -> str:
        """Extract text from DOCX content."""
        try:
            doc = Document(io.BytesIO(content))
            texts = [paragraph.text for paragraph in doc.paragraphs]
            return "\n".join(texts)
        except Exception as e:
            logger.error("Failed to parse DOCX", error=str(e))
            return ""
