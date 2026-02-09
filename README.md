# Karting Race Control

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000 for the UI and http://localhost:8000/docs for API docs.

## Notes
- Default JWT secret is `change-me` in `app/core/config.py`. Update for production.
- SQLite is used for local development.
