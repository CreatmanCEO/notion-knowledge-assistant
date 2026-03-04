"""Telegram bot command and message handlers."""

from telegram import Update
from telegram.constants import ChatAction, ParseMode
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from src.ai import NotionAssistant
from src.core import get_logger
from src.notion import NotionClient

logger = get_logger(__name__)


def setup_handlers(
    app: Application,
    notion_client: NotionClient,
    assistant: NotionAssistant,
) -> None:
    """Setup all bot handlers."""
    # Create handler instances with dependencies
    handler = BotHandlers(notion_client, assistant)

    # Register handlers
    app.add_handler(CommandHandler("start", handler.start_command))
    app.add_handler(CommandHandler("help", handler.help_command))
    app.add_handler(CommandHandler("search", handler.search_command))
    app.add_handler(CommandHandler("refresh", handler.refresh_command))
    app.add_handler(CommandHandler("stats", handler.stats_command))

    # Message handler for natural language queries
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handler.handle_message)
    )

    # Error handler
    app.add_error_handler(handler.error_handler)


class BotHandlers:
    """Bot command and message handlers."""

    def __init__(
        self,
        notion_client: NotionClient,
        assistant: NotionAssistant,
    ) -> None:
        """Initialize handlers with dependencies."""
        self.notion = notion_client
        self.assistant = assistant

    async def start_command(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
    ) -> None:
        """Handle /start command."""
        if not update.effective_message:
            return

        welcome_message = """
🔍 *Привет! Я Notion Knowledge Assistant*

Я помогу найти информацию в твоей базе знаний Notion и отвечу на вопросы.

*Как использовать:*
• Просто напиши свой вопрос
• Используй /search <запрос> для точного поиска
• Я проанализирую контент и дам развёрнутый ответ

*Команды:*
/help - Показать справку
/search <запрос> - Поиск по базе знаний
/refresh - Обновить кэш данных
/stats - Показать статистику

_Начни с любого вопроса!_
"""
        await update.effective_message.reply_text(
            welcome_message,
            parse_mode=ParseMode.MARKDOWN,
        )

    async def help_command(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
    ) -> None:
        """Handle /help command."""
        if not update.effective_message:
            return

        help_text = """
📚 *Справка по Notion Knowledge Assistant*

*Как задавать вопросы:*
1. Просто напиши вопрос на естественном языке
2. Я найду релевантную информацию в Notion
3. Сформирую понятный ответ с источниками

*Примеры запросов:*
• "Что такое когнитивные искажения?"
• "Техники работы с тревожностью"
• "Как проводить первичную сессию?"

*Команды:*
• `/search <запрос>` - Поиск без AI обработки
• `/refresh` - Обновить данные из Notion
• `/stats` - Статистика базы знаний

*Советы:*
• Формулируй вопросы конкретно
• Используй ключевые термины
• Если результат не точный - перефразируй
"""
        await update.effective_message.reply_text(
            help_text,
            parse_mode=ParseMode.MARKDOWN,
        )

    async def search_command(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
    ) -> None:
        """Handle /search command - direct search without AI."""
        if not update.effective_message:
            return

        # Get search query from command arguments
        query = " ".join(context.args) if context.args else ""

        if not query:
            await update.effective_message.reply_text(
                "❌ Укажи поисковый запрос: `/search твой запрос`",
                parse_mode=ParseMode.MARKDOWN,
            )
            return

        await update.effective_message.chat.send_action(ChatAction.TYPING)

        logger.info("Search command", user_id=update.effective_user.id, query=query)

        try:
            results = await self.notion.search(query)

            if not results:
                await update.effective_message.reply_text(
                    f"🔍 По запросу *{query}* ничего не найдено.\n\n"
                    "Попробуй другие ключевые слова.",
                    parse_mode=ParseMode.MARKDOWN,
                )
                return

            # Format results
            response_parts = [f"🔍 *Результаты поиска:* {query}\n"]

            for i, result in enumerate(results, 1):
                response_parts.append(
                    f"\n*{i}. {result.page.title}*\n"
                    f"📊 Релевантность: {result.score:.0f}%\n"
                    f"📝 {result.preview}\n"
                    f"🔗 [Открыть в Notion]({result.page.url})"
                )

            await update.effective_message.reply_text(
                "\n".join(response_parts),
                parse_mode=ParseMode.MARKDOWN,
                disable_web_page_preview=True,
            )

        except Exception as e:
            logger.error("Search command failed", error=str(e))
            await update.effective_message.reply_text(
                "❌ Произошла ошибка при поиске. Попробуй позже."
            )

    async def refresh_command(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
    ) -> None:
        """Handle /refresh command - clear cache and reload data."""
        if not update.effective_message:
            return

        await update.effective_message.chat.send_action(ChatAction.TYPING)

        logger.info("Refresh command", user_id=update.effective_user.id)

        try:
            self.notion.clear_cache()
            pages = await self.notion.get_database_pages()

            await update.effective_message.reply_text(
                f"✅ Данные обновлены!\n\n"
                f"📚 Загружено страниц: {len(pages)}",
            )
        except Exception as e:
            logger.error("Refresh command failed", error=str(e))
            await update.effective_message.reply_text(
                "❌ Не удалось обновить данные. Проверь подключение к Notion."
            )

    async def stats_command(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
    ) -> None:
        """Handle /stats command - show database statistics."""
        if not update.effective_message:
            return

        try:
            pages = await self.notion.get_database_pages()
            total_content = sum(len(p.content) for p in pages)

            stats_text = f"""
📊 *Статистика базы знаний*

📚 Страниц в базе: {len(pages)}
📝 Общий объём текста: {total_content:,} символов
💾 Кэш: активен
"""
            await update.effective_message.reply_text(
                stats_text,
                parse_mode=ParseMode.MARKDOWN,
            )
        except Exception as e:
            logger.error("Stats command failed", error=str(e))
            await update.effective_message.reply_text(
                "❌ Не удалось получить статистику."
            )

    async def handle_message(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
    ) -> None:
        """Handle natural language messages."""
        if not update.effective_message or not update.effective_message.text:
            return

        query = update.effective_message.text.strip()
        user_id = update.effective_user.id if update.effective_user else 0

        logger.info("Message received", user_id=user_id, query=query[:100])

        # Send typing indicator
        await update.effective_message.chat.send_action(ChatAction.TYPING)

        try:
            # Step 1: Search in Notion
            await update.effective_message.reply_text(
                "🔍 Ищу информацию в базе знаний..."
            )

            results = await self.notion.search(query)

            if not results:
                # Try optimized query
                optimized_query = await self.assistant.optimize_query(query)
                if optimized_query != query:
                    await update.effective_message.reply_text(
                        f"💡 Оптимизирую запрос: _{optimized_query}_",
                        parse_mode=ParseMode.MARKDOWN,
                    )
                    results = await self.notion.search(optimized_query)

            # Step 2: Generate AI response
            await update.effective_message.chat.send_action(ChatAction.TYPING)

            if results:
                await update.effective_message.reply_text(
                    f"📚 Найдено {len(results)} источников. Анализирую..."
                )

            answer = await self.assistant.answer_question(query, results)

            # Step 3: Send response
            # Split long messages if needed (Telegram limit is 4096 chars)
            if len(answer) > 4000:
                parts = [answer[i:i + 4000] for i in range(0, len(answer), 4000)]
                for part in parts:
                    await update.effective_message.reply_text(part)
            else:
                await update.effective_message.reply_text(answer)

            # Add source links if results found
            if results:
                sources = "\n".join(
                    f"• [{r.page.title}]({r.page.url})"
                    for r in results[:3]
                )
                await update.effective_message.reply_text(
                    f"📎 *Источники:*\n{sources}",
                    parse_mode=ParseMode.MARKDOWN,
                    disable_web_page_preview=True,
                )

        except Exception as e:
            logger.error("Message handling failed", error=str(e), user_id=user_id)
            await update.effective_message.reply_text(
                "❌ Произошла ошибка при обработке запроса. Попробуй ещё раз."
            )

    async def error_handler(
        self,
        update: object,
        context: ContextTypes.DEFAULT_TYPE,
    ) -> None:
        """Handle errors."""
        logger.error(
            "Bot error",
            error=str(context.error),
            update=str(update)[:200] if update else None,
        )
