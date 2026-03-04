"""Search engine for Notion pages with fuzzy matching."""

import re
from collections.abc import Iterable

from rapidfuzz import fuzz

from src.core import get_logger, settings

from .models import NotionPage, SearchResult

logger = get_logger(__name__)


class NotionSearchEngine:
    """Search engine with fuzzy matching and keyword extraction."""

    # Russian stop words (common words to ignore in search)
    STOP_WORDS = {
        "и", "в", "на", "с", "по", "для", "из", "к", "о", "от", "за", "при",
        "до", "без", "под", "над", "об", "про", "через", "между", "после",
        "перед", "у", "а", "но", "да", "или", "же", "бы", "ли", "что", "как",
        "это", "так", "все", "он", "она", "оно", "они", "мы", "вы", "я", "ты",
        "его", "её", "их", "наш", "ваш", "свой", "мой", "твой", "который",
        "какой", "такой", "этот", "тот", "весь", "сам", "один", "другой",
        "быть", "есть", "был", "была", "было", "были", "будет", "будут",
        "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "do", "does", "did", "will", "would", "could",
        "should", "may", "might", "must", "shall", "can", "of", "to", "in",
        "for", "on", "with", "at", "by", "from", "as", "into", "through",
        "during", "before", "after", "above", "below", "between", "under",
        "again", "further", "then", "once", "here", "there", "when", "where",
        "why", "how", "all", "each", "few", "more", "most", "other", "some",
        "such", "no", "nor", "not", "only", "own", "same", "so", "than",
        "too", "very", "just", "and", "but", "if", "or", "because", "until",
        "while", "although", "though", "this", "that", "these", "those",
    }

    def search(
        self,
        query: str,
        pages: Iterable[NotionPage],
    ) -> list[SearchResult]:
        """Search pages using fuzzy matching and keyword analysis."""
        query_lower = query.lower()
        query_keywords = self._extract_keywords(query)

        results: list[SearchResult] = []

        for page in pages:
            score, matched = self._calculate_relevance(
                query_lower,
                query_keywords,
                page,
            )

            if score >= settings.fuzzy_match_threshold:
                results.append(
                    SearchResult(
                        page=page,
                        score=score,
                        matched_keywords=matched,
                    )
                )

        # Sort by score descending
        results.sort(key=lambda r: r.score, reverse=True)
        return results

    def _calculate_relevance(
        self,
        query: str,
        query_keywords: set[str],
        page: NotionPage,
    ) -> tuple[float, list[str]]:
        """Calculate relevance score for a page."""
        title_lower = page.title.lower()
        content_lower = page.content.lower()
        full_text = page.full_text.lower()

        # Calculate different matching scores
        scores: list[float] = []
        matched_keywords: list[str] = []

        # 1. Exact match in title (highest weight)
        if query in title_lower:
            scores.append(100)

        # 2. Exact match in content
        if query in content_lower:
            scores.append(90)

        # 3. Fuzzy match on title
        title_ratio = fuzz.partial_ratio(query, title_lower)
        if title_ratio > settings.fuzzy_match_threshold:
            scores.append(title_ratio * 0.9)

        # 4. Fuzzy match on content
        content_ratio = fuzz.partial_ratio(query, content_lower)
        if content_ratio > settings.fuzzy_match_threshold:
            scores.append(content_ratio * 0.7)

        # 5. Keyword matching
        page_keywords = self._extract_keywords(full_text)
        common_keywords = query_keywords & page_keywords

        if common_keywords:
            keyword_score = (len(common_keywords) / len(query_keywords)) * 100
            scores.append(keyword_score * 0.8)
            matched_keywords = list(common_keywords)

        # 6. Token set ratio (handles word order differences)
        token_ratio = fuzz.token_set_ratio(query, full_text)
        if token_ratio > settings.fuzzy_match_threshold:
            scores.append(token_ratio * 0.6)

        # Return max score or 0 if no matches
        final_score = max(scores) if scores else 0
        return final_score, matched_keywords

    def _extract_keywords(self, text: str) -> set[str]:
        """Extract meaningful keywords from text."""
        # Tokenize: split on non-word characters
        words = re.findall(r"\b\w+\b", text.lower())

        # Filter out stop words and short words
        keywords = {
            word for word in words
            if word not in self.STOP_WORDS
            and len(word) > 2
            and not word.isdigit()
        }

        return keywords

    def highlight_matches(self, text: str, query: str) -> str:
        """Add highlighting markers around matched text."""
        pattern = re.compile(re.escape(query), re.IGNORECASE)
        return pattern.sub(f"**{query}**", text)
