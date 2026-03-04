"""Main Telegram bot class."""

from telegram.ext import Application

from src.ai import NotionAssistant
from src.core import get_logger, settings
from src.notion import NotionClient

from .handlers import setup_handlers

logger = get_logger(__name__)


class NotionBot:
    """Main Telegram bot for Notion Assistant."""

    def __init__(self) -> None:
        """Initialize bot with all dependencies."""
        self.notion_client = NotionClient()
        self.assistant = NotionAssistant()
        self._application: Application | None = None

    @property
    def application(self) -> Application:
        """Get or create Telegram application."""
        if self._application is None:
            self._application = (
                Application.builder()
                .token(settings.telegram_token)
                .build()
            )
            setup_handlers(self._application, self.notion_client, self.assistant)
        return self._application

    async def start(self) -> None:
        """Start the bot."""
        logger.info("Starting Notion Knowledge Assistant bot...")

        # Pre-load Notion data
        try:
            await self.notion_client.get_database_pages()
            logger.info("Notion data preloaded successfully")
        except Exception as e:
            logger.error("Failed to preload Notion data", error=str(e))

        # Start polling
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling(drop_pending_updates=True)

        logger.info("Bot is running. Press Ctrl+C to stop.")

    async def stop(self) -> None:
        """Stop the bot gracefully."""
        logger.info("Stopping bot...")

        if self._application:
            await self._application.updater.stop()
            await self._application.stop()
            await self._application.shutdown()

        await self.notion_client.close()
        logger.info("Bot stopped")

    def run(self) -> None:
        """Run the bot (blocking)."""
        import asyncio

        async def _run() -> None:
            await self.start()
            # Keep running until interrupted
            try:
                while True:
                    await asyncio.sleep(1)
            except asyncio.CancelledError:
                pass
            finally:
                await self.stop()

        try:
            asyncio.run(_run())
        except KeyboardInterrupt:
            logger.info("Bot interrupted by user")
