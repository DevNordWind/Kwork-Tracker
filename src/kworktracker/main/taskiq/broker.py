import dature
from dishka import make_async_container
from dishka.integrations.taskiq import setup_dishka
from taskiq import AsyncBroker

from kworktracker.config.config import Config
from kworktracker.infra.framework.sql_a.table import map_all
from kworktracker.infra.framework.task_iq import make_broker
from kworktracker.main.ioc import PROVIDERS, TaskIqAdaptersProvider


def setup_broker() -> AsyncBroker:
    map_all()

    config = dature.load(dature.Toml11Source(file="config.toml"), schema=Config)
    config.log.setup()
    broker = make_broker(config=config)
    setup_dishka(
        container=make_async_container(*PROVIDERS, TaskIqAdaptersProvider()),
        broker=broker,
    )

    return broker


broker = setup_broker()
