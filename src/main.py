"""Main entry point for Notion Knowledge Assistant."""

import sys

from src.bot import NotionBot
from src.core import get_logger

logger = get_logger(__name__)


def main() -> None:
    """Run the bot."""
    logger.info("=" * 50)
    logger.info("Notion Knowledge Assistant v2.0.0")
    logger.info("=" * 50)

    try:
        bot = NotionBot()
        bot.run()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        sys.exit(0)
    except Exception as e:
        logger.error("Fatal error", error=str(e))
        sys.exit(1)


if __name__ == "__main__":
    main()
