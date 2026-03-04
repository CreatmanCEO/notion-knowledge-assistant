# Zhanna Notion Assistant

AI-powered Telegram bot for searching and querying Notion databases with OpenAI integration.

## Features

- **Natural Language Queries**: Ask questions in plain language
- **Smart Search**: Fuzzy matching with keyword extraction (Russian & English)
- **AI-Powered Answers**: GPT-4 analyzes content and provides structured responses
- **Source Attribution**: Always links back to original Notion pages
- **Query Optimization**: Automatically refines searches for better results
- **Caching**: Fast responses with intelligent caching
- **Rate Limiting**: Built-in protection against API limits

## Architecture

```
zhanna-notion-assistant/
├── src/
│   ├── ai/           # OpenAI integration
│   ├── bot/          # Telegram bot handlers
│   ├── core/         # Configuration & logging
│   ├── notion/       # Notion API client
│   └── main.py       # Entry point
├── tests/            # Test suite
├── Dockerfile        # Container build
└── docker-compose.yml
```

## Quick Start

### Prerequisites

- Python 3.11+
- Telegram Bot Token (from [@BotFather](https://t.me/BotFather))
- OpenAI API Key
- Notion Integration Token & Database ID

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/zhanna-notion-assistant.git
cd zhanna-notion-assistant
```

2. Create virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# or
.venv\Scripts\activate  # Windows
```

3. Install dependencies:
```bash
pip install -e .
```

4. Configure environment:
```bash
cp .env.example .env
# Edit .env with your API keys
```

5. Run the bot:
```bash
python -m src.main
```

### Docker Deployment

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f
```

## Configuration

| Variable | Description | Required |
|----------|-------------|----------|
| `TELEGRAM_BOT_TOKEN` | Telegram Bot API token | Yes |
| `OPENAI_API_KEY` | OpenAI API key | Yes |
| `NOTION_API_KEY` | Notion integration token | Yes |
| `NOTION_DATABASE_ID` | Target Notion database ID | Yes |
| `OPENAI_MODEL` | Model to use (default: gpt-4o-mini) | No |
| `LOG_LEVEL` | Logging level (default: INFO) | No |
| `CACHE_TTL` | Cache lifetime in seconds (default: 300) | No |

## Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message and instructions |
| `/help` | Detailed help |
| `/search <query>` | Direct search without AI processing |
| `/refresh` | Reload data from Notion |
| `/stats` | Database statistics |

## How It Works

1. **User sends a question** via Telegram
2. **Search Engine** performs fuzzy matching on Notion pages
3. **Query Optimizer** refines search if needed
4. **AI Assistant** analyzes found content
5. **Response** is sent with sources

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  Telegram   │────▶│ Search Engine│────▶│   Notion    │
│    User     │     │  (RapidFuzz) │     │   Database  │
└─────────────┘     └──────────────┘     └─────────────┘
       │                   │
       │                   ▼
       │            ┌──────────────┐
       │            │  AI Assistant│
       │            │   (OpenAI)   │
       │            └──────────────┘
       │                   │
       ◀───────────────────┘
         Structured Answer
```

## Development

### Setup

```bash
pip install -e ".[dev]"
pre-commit install
```

### Run Tests

```bash
pytest
pytest --cov=src
```

### Code Quality

```bash
ruff check .
mypy src
```

## Notion Setup

1. Create a Notion integration at https://www.notion.so/my-integrations
2. Copy the "Internal Integration Token"
3. Share your database with the integration
4. Copy the Database ID from the URL

## License

MIT License - see [LICENSE](LICENSE) for details.

## Author

**CREATMAN** - [Portfolio](https://creatman.site)
