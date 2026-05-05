# Contributing to Notion Knowledge Assistant

Issues and PRs are welcome. The bot is in production for one user; changes that risk regressions there are reviewed carefully.

## Priority list

1. Semantic search option (embeddings) as alternative to fuzzy
2. Multi-database / multi-workspace support
3. User-level access control / per-user Notion tokens
4. Switchable LLM backend (Claude, local models) — reduce OpenAI lock-in
5. Better PDF extraction quality (current path has known edge cases)
6. Test coverage for `src/notion/` and `src/ai/`
7. Observability: structured request traces, token-cost metrics

## Dev setup

```bash
git clone https://github.com/CreatmanCEO/notion-knowledge-assistant.git
cd notion-knowledge-assistant
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env
pytest
```

## PR checklist

- [ ] Branch from `main`, named `feat/...` or `fix/...`
- [ ] `ruff check .` passes
- [ ] `mypy src` passes
- [ ] `pytest` passes locally
- [ ] `CHANGELOG.md` updated under `[Unreleased]`
- [ ] No secrets, real Notion DB IDs, or screenshots with private data committed
- [ ] PR description explains the *why*, not just the *what*

## Commit style

Conventional Commits — `feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`.

## Reporting issues

Include: Python version, OS, redacted bot logs, and a minimal reproduction.
