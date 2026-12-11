<div align="center">

# 🤖 Kwork Tracker

A Telegram bot that notifies you about new projects on the Kwork marketplace, *inspired by the principles of clean architecture*

[![CI](https://img.shields.io/github/actions/workflow/status/DevNordWind/Kwork-Tracker/ci.yaml?branch=main&label=CI)](https://github.com/DevNordWind/Kwork-Tracker/actions/workflows/ci.yaml)
[![coverage](https://img.shields.io/codecov/c/github/DevNordWind/Kwork-Tracker/main)](https://codecov.io/gh/DevNordWind/Kwork-Tracker)<br>

[**Русский**](../README.md) · **English**

</div>

> [!NOTE]
> This project was created first and foremost as a personal experiment in studying clean architecture; its practical purpose is secondary. This is why it is deliberately over-engineered.

---

> [!WARNING]
> Kwork Tracker does not use the official Kwork API.

---


## Setup and launch

1. Fill in the configs

```bash
cp .env.example .env
```

`.env.example` contains only the `COMPOSE_FILE` variable. It is needed solely for docker compose, so you don't have to pass the path to `docker-compose.yml` explicitly.

```bash
cp config.example.toml config.toml
```

Parameters that need an explanation:

| Section | Parameter                 | Description                                                                                                                       |
| ------- | ------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| bot     | token                     | Bot token from [@BotFather](https://t.me/BotFather)                                                                               |
| bot     | admins                    | List of Telegram ids of the bot's administrators, e.g. `[123456789]`. You can find your id via [@userinfobot](https://t.me/userinfobot) |
| kwork   | category_ids              | List of Kwork category ids to track                                                                                               |
| kwork   | refresh_projects_interval | Kwork polling interval. [Supported formats](https://dature.readthedocs.io/en/v0.22.0/supported_types/#timedelta)                  |

> [!NOTE]
> It is recommended to leave `[db.sql_alchemy]` as is.

```bash
cp docker/.env.example docker/.env && cp docker/postgres/.env.example docker/postgres/.env
```

[List of supported postgres variables](https://www.postgresql.org/docs/current/libpq-envars.html)

2. Start the project

```bash
docker compose up -d
```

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

---

## Stack

- Python 3.14
- TaskIQ + Redis
- SQLAlchemy + Alembic
- Dishka
- Pyrefly/Ruff
