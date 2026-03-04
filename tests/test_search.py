"""Tests for Notion search engine."""

import pytest

from src.notion.models import NotionPage
from src.notion.search import NotionSearchEngine


@pytest.fixture
def search_engine() -> NotionSearchEngine:
    """Create search engine instance."""
    return NotionSearchEngine()


@pytest.fixture
def sample_pages() -> list[NotionPage]:
    """Create sample Notion pages for testing."""
    return [
        NotionPage(
            id="1",
            title="Когнитивные искажения",
            url="https://notion.so/1",
            content="Когнитивные искажения - это систематические ошибки мышления. "
            "Они влияют на принятие решений и восприятие реальности.",
        ),
        NotionPage(
            id="2",
            title="Техники релаксации",
            url="https://notion.so/2",
            content="Техники релаксации помогают снизить тревожность. "
            "Включают дыхательные упражнения и прогрессивную мышечную релаксацию.",
        ),
        NotionPage(
            id="3",
            title="Первичная консультация",
            url="https://notion.so/3",
            content="Первичная консультация - важный этап работы с клиентом. "
            "Необходимо установить раппорт и собрать анамнез.",
        ),
    ]


class TestNotionSearchEngine:
    """Tests for NotionSearchEngine."""

    def test_exact_match_in_title(
        self,
        search_engine: NotionSearchEngine,
        sample_pages: list[NotionPage],
    ) -> None:
        """Test exact match in title returns high score."""
        results = search_engine.search("Когнитивные искажения", sample_pages)

        assert len(results) > 0
        assert results[0].page.id == "1"
        assert results[0].score >= 90

    def test_partial_match_in_content(
        self,
        search_engine: NotionSearchEngine,
        sample_pages: list[NotionPage],
    ) -> None:
        """Test partial match in content."""
        results = search_engine.search("тревожность", sample_pages)

        assert len(results) > 0
        assert any(r.page.id == "2" for r in results)

    def test_keyword_extraction(
        self,
        search_engine: NotionSearchEngine,
    ) -> None:
        """Test keyword extraction removes stop words."""
        text = "Это тест для проверки работы алгоритма"
        keywords = search_engine._extract_keywords(text)

        assert "это" not in keywords
        assert "для" not in keywords
        assert "тест" in keywords or "проверки" in keywords

    def test_empty_query(
        self,
        search_engine: NotionSearchEngine,
        sample_pages: list[NotionPage],
    ) -> None:
        """Test empty query returns no results."""
        results = search_engine.search("", sample_pages)
        assert len(results) == 0

    def test_no_matches(
        self,
        search_engine: NotionSearchEngine,
        sample_pages: list[NotionPage],
    ) -> None:
        """Test query with no matches returns empty."""
        results = search_engine.search("xyz12345nonexistent", sample_pages)
        assert len(results) == 0

    def test_results_sorted_by_score(
        self,
        search_engine: NotionSearchEngine,
        sample_pages: list[NotionPage],
    ) -> None:
        """Test results are sorted by score descending."""
        results = search_engine.search("консультация клиент", sample_pages)

        if len(results) > 1:
            for i in range(len(results) - 1):
                assert results[i].score >= results[i + 1].score
