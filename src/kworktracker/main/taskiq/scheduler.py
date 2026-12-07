import dature
from taskiq import TaskiqScheduler
from taskiq.schedule_sources import LabelScheduleSource

from kworktracker.config.config import Config
from kworktracker.infra.framework.taskiq_ import make_broker

config = dature.load(dature.Toml11Source(file="config.toml"), schema=Config)
config.log.setup()

broker = make_broker(config)

scheduler = TaskiqScheduler(
    broker=broker,
    sources=[
        LabelScheduleSource(broker),
    ],
)
