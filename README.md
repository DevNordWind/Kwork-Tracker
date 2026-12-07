# Kwork Tracker

🤖 Kwork Tracker is a simple Telegram bot that watches projects on the Kwork freelance marketplace. It is also inspired by Clean Architecture. As soon as a new project is detected, you will be notified right away.

---

## Setup and run

- [ ] Fill in `config.example.toml`, `docker/.env.example`, `docker/postgres/.env.example`
- [ ] `docker compose up -d`

---

## Development

```bash
pre-commit install
uv sync
uv run alembic upgrade head
uv run taskiq worker kworktracker.main.taskiq.broker:broker
uv run taskiq scheduler kworktracker.main.taskiq.scheduler:scheduler
uv run python -m kworktracker.main.aiogram.polling
```

## TL;DR

#### Stack:

- Python 3.14
- TaskIQ + Redis
- SQLAlchemy + Alembic
- Dishka
- Pyrefly/Ruff
