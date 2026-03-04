"""Notion API client with caching and rate limiting."""

import asyncio
from typing import Any

import httpx
from cachetools import TTLCache
from tenacity import retry, stop_after_attempt, wait_exponential

from src.core import get_logger, settings

from .models import NotionPage, SearchResult
from .parser import NotionBlockParser
from .search import NotionSearchEngine

logger = get_logger(__name__)


class NotionClient:
    """Async Notion API client."""

    BASE_URL = "https://api.notion.com/v1"

    def __init__(self) -> None:
        """Initialize Notion client."""
        self._client: httpx.AsyncClient | None = None
        self._cache: TTLCache[str, Any] = TTLCache(
            maxsize=settings.cache_max_size,
            ttl=settings.cache_ttl,
        )
        self._parser = NotionBlockParser()
        self._search_engine = NotionSearchEngine()
        self._semaphore = asyncio.Semaphore(settings.rate_limit_requests)

    @property
    def client(self) -> httpx.AsyncClient:
        """Get or create HTTP client."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.BASE_URL,
                headers={
                    "Authorization": f"Bearer {settings.notion_key}",
                    "Content-Type": "application/json",
                    "Notion-Version": settings.notion_api_version,
                },
                timeout=30.0,
            )
        return self._client

    async def close(self) -> None:
        """Close HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
    )
    async def _request(
        self,
        method: str,
        endpoint: str,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Make rate-limited request to Notion API."""
        async with self._semaphore:
            response = await self.client.request(method, endpoint, **kwargs)
            response.raise_for_status()
            return response.json()

    async def get_database_pages(self, database_id: str | None = None) -> list[NotionPage]:
        """Fetch all pages from a Notion database."""
        db_id = database_id or settings.notion_database_id
        cache_key = f"db_pages:{db_id}"

        if cache_key in self._cache:
            logger.debug("Cache hit for database pages", database_id=db_id)
            return self._cache[cache_key]

        logger.info("Fetching pages from Notion database", database_id=db_id)

        pages: list[NotionPage] = []
        has_more = True
        start_cursor: str | None = None

        while has_more:
            payload: dict[str, Any] = {}
            if start_cursor:
                payload["start_cursor"] = start_cursor

            data = await self._request(
                "POST",
                f"/databases/{db_id}/query",
                json=payload,
            )

            for result in data.get("results", []):
                page = await self._parse_page(result)
                pages.append(page)

            has_more = data.get("has_more", False)
            start_cursor = data.get("next_cursor")

        self._cache[cache_key] = pages
        logger.info("Fetched pages from database", count=len(pages))
        return pages

    async def _parse_page(self, page_data: dict[str, Any]) -> NotionPage:
        """Parse page data and fetch content."""
        page_id = page_data["id"]
        title = self._extract_title(page_data)
        url = page_data.get("url", "")

        # Fetch page content
        content = await self._get_page_content(page_id)

        return NotionPage(
            id=page_id,
            title=title,
            url=url,
            content=content,
            properties=page_data.get("properties", {}),
        )

    def _extract_title(self, page_data: dict[str, Any]) -> str:
        """Extract title from page properties."""
        properties = page_data.get("properties", {})
        for prop_value in properties.values():
            if prop_value.get("type") == "title":
                title_items = prop_value.get("title", [])
                if title_items:
                    return title_items[0].get("plain_text", "")
        return "Untitled"

    async def _get_page_content(self, page_id: str) -> str:
        """Fetch and parse page content blocks."""
        cache_key = f"page_content:{page_id}"

        if cache_key in self._cache:
            return self._cache[cache_key]

        blocks = await self._get_blocks_recursive(page_id)
        content = self._parser.parse_blocks(blocks)

        self._cache[cache_key] = content
        return content

    async def _get_blocks_recursive(
        self,
        block_id: str,
        depth: int = 0,
        max_depth: int = 3,
    ) -> list[dict[str, Any]]:
        """Recursively fetch all blocks including children."""
        if depth > max_depth:
            return []

        all_blocks: list[dict[str, Any]] = []
        has_more = True
        start_cursor: str | None = None

        while has_more:
            params: dict[str, Any] = {}
            if start_cursor:
                params["start_cursor"] = start_cursor

            data = await self._request(
                "GET",
                f"/blocks/{block_id}/children",
                params=params,
            )

            blocks = data.get("results", [])

            for block in blocks:
                all_blocks.append(block)

                # Recursively fetch children if block has children
                if block.get("has_children"):
                    children = await self._get_blocks_recursive(
                        block["id"],
                        depth=depth + 1,
                        max_depth=max_depth,
                    )
                    all_blocks.extend(children)

            has_more = data.get("has_more", False)
            start_cursor = data.get("next_cursor")

        return all_blocks

    async def search(self, query: str) -> list[SearchResult]:
        """Search pages in the database."""
        pages = await self.get_database_pages()
        results = self._search_engine.search(query, pages)

        logger.info(
            "Search completed",
            query=query,
            results_count=len(results),
        )

        return results[:settings.max_search_results]

    def clear_cache(self) -> None:
        """Clear all cached data."""
        self._cache.clear()
        logger.info("Cache cleared")
