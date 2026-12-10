# Contributing

Thank you for considering a contribution.

## Development checks

- Backend: use the Python environment and dependencies documented in the README.
- Backend focused tests: `python -m pytest -q tests/test_services.py`
- Frontend: from `frontend/`, run `npm ci`, `npm run lint`, and `npm run build`.

## Pull requests

- Keep changes focused and explain the problem being solved.
- Add or update tests for behaviour changes.
- Never commit credentials, user documents, local vector databases, model weights, or generated uploads.
- Update documentation when setup, API behaviour, or limitations change.
- Describe any checks you ran and any checks that require external services.

## Scope

This project is under active development. CI checks do not replace end-to-end validation with PostgreSQL, ChromaDB, and the configured LLM runtime.
