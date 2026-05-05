# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- README rewrite: badges row, why/how/limitations, tech stack table, production screenshots, Related ecosystem block
- `docs/screenshots/` — 3 production screenshots from `@ai_zhanna_assistant`
- `CONTRIBUTING.md` with priority list and PR checklist
- `.github/workflows/validate.yml` — Python compile, meta-files presence, README sections, pyproject TOML validation
- `CHANGELOG.md`

## [2.0.0] — Initial public release

### Added
- Initial release of the project under the previous name *Zhanna Notion Assistant*
- Telegram bot interface (python-telegram-bot v21)
- OpenAI integration (default `gpt-4o-mini`) with structured answers and source attribution
- Notion API client with fuzzy search via RapidFuzz
- Document support: text pages, PDFs, DOCX
- Query optimization for low-recall searches
- Caching layer with configurable TTL
- Built-in rate limiting
- Bilingual (RU / EN) prompts
- Docker + `docker-compose.yml`
- pydantic-settings configuration
- structlog structured logging
- Test suite under `tests/`
- MIT License

### Changed
- Project renamed from *Zhanna Notion Assistant* to *Notion Knowledge Assistant* to reflect generic use cases beyond the original deployment

[Unreleased]: https://github.com/CreatmanCEO/notion-knowledge-assistant/compare/v2.0.0...HEAD
[2.0.0]: https://github.com/CreatmanCEO/notion-knowledge-assistant/releases/tag/v2.0.0
