"""Notion data models."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class NotionPage:
    """Represents a Notion page."""

    id: str
    title: str
    url: str
    content: str = ""
    properties: dict[str, Any] = field(default_factory=dict)

    @property
    def full_text(self) -> str:
        """Get full searchable text."""
        return f"{self.title}\n\n{self.content}"


@dataclass
class SearchResult:
    """Search result with relevance score."""

    page: NotionPage
    score: float
    matched_keywords: list[str] = field(default_factory=list)

    @property
    def preview(self) -> str:
        """Get preview of content (first 200 chars)."""
        content = self.page.content[:200]
        return f"{content}..." if len(self.page.content) > 200 else content
