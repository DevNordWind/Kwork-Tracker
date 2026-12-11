<div align="center">

# 🤖 Kwork Tracker

Telegram-бот, уведомляющий о новых проектах на бирже Kwork, *вдохновленный принципами чистой архитектуры*

[![CI](https://img.shields.io/github/actions/workflow/status/DevNordWind/Kwork-Tracker/ci.yaml?branch=main&label=CI)](https://github.com/DevNordWind/Kwork-Tracker/actions/workflows/ci.yaml)
[![coverage](https://img.shields.io/codecov/c/github/DevNordWind/Kwork-Tracker/main)](https://codecov.io/gh/DevNordWind/Kwork-Tracker)<br>
**Русский** · [**English**](docs/README_en.md)

</div>

> [!NOTE]
> Проект создан прежде всего как личный эксперимент-исследование чистой архитектуры, а его прикладной смысл является вторичным. Это обстоятельство обуславливает намеренный оверинжиниринг

---

> [!WARNING]
> Kwork Tracker не использует официальный API Kwork.

---


## Настройка и запуск

1. Заполните конфиги

```bash
cp .env.example .env
```

`.env.example` - содержит только `COMPOSE_FILE` переменную, и необходим только для docker compose, чтобы явно не указывать путь до `docker-compose.yml`

```bash
cp config.example.toml config.toml
```

Параметры, нуждающиеся в разъяснении:

| Секция | Параметр                  | Описание                                                                                                                      |
| ------ | ------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| bot    | token                     | Токен бота из [@BotFather](https://t.me/BotFather)                                                                            |
| bot    | admins                    | Список Telegram-id администраторов бота, например `[123456789]`. Свой id можно узнать у [@userinfobot](https://t.me/userinfobot) |
| kwork  | category_ids              | Список id категорий на бирже Kwork, которые нуждаются в отслеживании                                                          |
| kwork  | refresh_projects_interval | Интервал опроса Kwork. [Поддерживаемые форматы](https://dature.readthedocs.io/en/v0.22.0/supported_types/#timedelta)          |

> [!NOTE]
> Рекомендуется оставить `[db.sql_alchemy]` как есть

```bash
cp docker/.env.example docker/.env && cp docker/postgres/.env.example docker/postgres/.env
```

[Список поддерживаемых переменных postgres](https://www.postgresql.org/docs/current/libpq-envars.html)

2. Запустите проект

```bash
docker compose up -d
```

---

## Разработка

```bash
pre-commit install
uv sync
uv run alembic upgrade head
uv run taskiq worker kworktracker.main.taskiq.broker:broker
uv run taskiq scheduler kworktracker.main.taskiq.scheduler:scheduler
uv run python -m kworktracker.main.aiogram.polling
```

---

## Стек

- Python 3.14
- TaskIQ + Redis
- SQLAlchemy + Alembic
- Dishka
- Pyrefly/Ruff
