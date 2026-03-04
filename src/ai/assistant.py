"""AI Assistant using OpenAI for intelligent responses."""

from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from src.core import get_logger, settings
from src.notion.models import SearchResult

logger = get_logger(__name__)


class NotionAssistant:
    """AI-powered assistant for Notion knowledge base."""

    SYSTEM_PROMPT = """Вы - интеллектуальный ассистент, который помогает находить и анализировать информацию из базы знаний Notion.

Ваши задачи:
1. Анализировать предоставленный контент из Notion
2. Отвечать на вопросы пользователя на основе этого контента
3. Всегда указывать источник информации (название страницы в Notion)
4. Если информация не найдена - честно об этом сообщать
5. Структурировать ответы для удобного восприятия

Правила:
- Отвечайте на том же языке, на котором задан вопрос
- Цитируйте релевантные части из источников
- Указывайте ссылки на страницы Notion когда это уместно
- Будьте точны и конкретны в ответах"""

    def __init__(self) -> None:
        """Initialize OpenAI client."""
        self._client = AsyncOpenAI(api_key=settings.openai_key)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
    )
    async def answer_question(
        self,
        question: str,
        search_results: list[SearchResult],
    ) -> str:
        """Generate an answer based on search results."""
        if not search_results:
            return await self._generate_no_results_response(question)

        # Prepare context from search results
        context = self._prepare_context(search_results)

        logger.info(
            "Generating AI response",
            question=question[:100],
            sources_count=len(search_results),
        )

        response = await self._client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": self.SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": self._build_prompt(question, context),
                },
            ],
            max_tokens=settings.openai_max_tokens,
            temperature=settings.openai_temperature,
        )

        answer = response.choices[0].message.content or "Не удалось сгенерировать ответ."

        logger.info("AI response generated", response_length=len(answer))
        return answer

    async def optimize_query(self, query: str) -> str:
        """Optimize search query for better results."""
        logger.debug("Optimizing search query", original=query)

        response = await self._client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {
                    "role": "system",
                    "content": """Вы - специалист по оптимизации поисковых запросов.
Ваша задача - преобразовать запрос пользователя в оптимальные ключевые слова для поиска.

Правила:
- Извлеките основные понятия и термины
- Уберите стоп-слова и общие фразы
- Добавьте синонимы если это улучшит поиск
- Верните только ключевые слова через пробел
- Не добавляйте объяснений, только ключевые слова""",
                },
                {"role": "user", "content": f"Оптимизируй запрос: {query}"},
            ],
            max_tokens=100,
            temperature=0.3,
        )

        optimized = response.choices[0].message.content or query
        logger.debug("Query optimized", original=query, optimized=optimized)
        return optimized

    async def summarize_content(self, content: str, max_length: int = 500) -> str:
        """Summarize long content."""
        if len(content) <= max_length:
            return content

        response = await self._client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {
                    "role": "system",
                    "content": "Кратко суммируйте предоставленный текст, сохраняя ключевую информацию.",
                },
                {"role": "user", "content": content},
            ],
            max_tokens=300,
            temperature=0.5,
        )

        return response.choices[0].message.content or content[:max_length]

    def _prepare_context(self, results: list[SearchResult]) -> str:
        """Prepare context string from search results."""
        context_parts: list[str] = []

        for i, result in enumerate(results, 1):
            part = f"""
--- Источник {i}: {result.page.title} ---
URL: {result.page.url}
Релевантность: {result.score:.1f}%

{result.page.content}
"""
            context_parts.append(part)

        return "\n".join(context_parts)

    def _build_prompt(self, question: str, context: str) -> str:
        """Build the prompt for the AI model."""
        return f"""На основе следующего контента из базы знаний Notion ответьте на вопрос пользователя.

КОНТЕНТ ИЗ NOTION:
{context}

ВОПРОС ПОЛЬЗОВАТЕЛЯ:
{question}

ИНСТРУКЦИИ:
1. Проанализируйте предоставленный контент
2. Найдите релевантную информацию для ответа
3. Сформулируйте четкий и структурированный ответ
4. Укажите источники информации (названия страниц)
5. Если информация неполная - укажите это"""

    async def _generate_no_results_response(self, question: str) -> str:
        """Generate response when no search results found."""
        response = await self._client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {
                    "role": "system",
                    "content": """Пользователь задал вопрос, но в базе знаний не найдено релевантной информации.
Ваша задача - вежливо сообщить об этом и предложить альтернативы.""",
                },
                {
                    "role": "user",
                    "content": f"Вопрос: {question}\n\nВ базе знаний Notion не найдено релевантной информации.",
                },
            ],
            max_tokens=300,
            temperature=0.7,
        )

        return response.choices[0].message.content or (
            "К сожалению, в базе знаний не найдено информации по вашему запросу. "
            "Попробуйте переформулировать вопрос или использовать другие ключевые слова."
        )
