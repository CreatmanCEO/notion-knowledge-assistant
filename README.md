# Notion Knowledge Assistant

AI-powered Telegram bot for searching and querying personal Notion knowledge bases. Think of it as your own **NotebookLM** — but for Notion.

## Background

This project was originally created in early 2024 for a crisis psychologist and mental coach who needed a way to quickly search through her extensive knowledge base stored in Notion. The database contained text notes, PDF files, and e-books on psychology, coaching techniques, and therapeutic methods.

At that time, Google's NotebookLM didn't exist yet, and there was no easy way to have an AI assistant that could:
- Search through a personal Notion database
- Understand context and nuance in queries
- Provide answers with citations to original sources

This bot solved that problem by combining Notion's API with OpenAI's GPT models to create a "second brain" assistant.

## Features

- **Natural Language Queries**: Ask questions in plain language (Russian & English)
- **Smart Search**: Fuzzy matching with keyword extraction
- **AI-Powered Answers**: GPT-4 analyzes content and provides structured responses
- **Source Attribution**: Always links back to original Notion pages
- **Document Support**: Handles text, PDF, and DOCX files in Notion
- **Query Optimization**: Automatically refines searches for better results
- **Caching**: Fast responses with intelligent caching
- **Rate Limiting**: Built-in protection against API limits

## Use Cases

- **Knowledge Workers**: Search through research notes and documentation
- **Coaches & Therapists**: Quick access to techniques, methods, and case studies
- **Students**: Query study materials and textbooks
- **Writers**: Search through research and reference materials
- **Anyone with a Notion knowledge base**: Turn your notes into a queryable AI assistant

## Architecture

```
notion-knowledge-assistant/
├── src/
│   ├── ai/           # OpenAI integration
│   ├── bot/          # Telegram bot handlers
│   ├── core/         # Configuration & logging
│   ├── notion/       # Notion API client & search engine
│   └── main.py       # Entry point
├── tests/            # Test suite
├── Dockerfile        # Container build
└── docker-compose.yml
```

## How It Works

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
           with Sources
```

1. **User sends a question** via Telegram
2. **Search Engine** performs fuzzy matching on Notion pages
3. **Query Optimizer** refines search if needed
4. **AI Assistant** analyzes found content and generates response
5. **Response** is sent with source links

## Quick Start

### Prerequisites

- Python 3.11+
- Telegram Bot Token (from [@BotFather](https://t.me/BotFather))
- OpenAI API Key
- Notion Integration Token & Database ID

### Installation

1. Clone the repository:
```bash
git clone https://github.com/CreatmanCEO/notion-knowledge-assistant.git
cd notion-knowledge-assistant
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
| `FUZZY_MATCH_THRESHOLD` | Min match score 0-100 (default: 70) | No |

## Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message and instructions |
| `/help` | Detailed help |
| `/search <query>` | Direct search without AI processing |
| `/refresh` | Reload data from Notion |
| `/stats` | Database statistics |

## Notion Setup

1. Go to [Notion Integrations](https://www.notion.so/my-integrations)
2. Create a new integration
3. Copy the "Internal Integration Token"
4. Open your Notion database
5. Click "..." → "Add connections" → Select your integration
6. Copy the Database ID from the URL:
   ```
   https://notion.so/workspace/DATABASE_ID?v=...
   ```

## Tech Stack

- **Python 3.11+** with full async/await
- **python-telegram-bot** v21 for Telegram integration
- **OpenAI SDK** v1.x for GPT-4 integration
- **httpx** for async HTTP requests
- **Pydantic** for configuration management
- **RapidFuzz** for fuzzy string matching
- **structlog** for structured logging
- **Docker** for containerization

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Code quality
ruff check .
mypy src
```

## License

MIT License - see [LICENSE](LICENSE) for details.

## Author

**CREATMAN** - [creatman.site](https://creatman.site)

---

*Originally created as a personal project to help a friend. Now open-sourced for anyone who wants their own AI-powered knowledge assistant.*
