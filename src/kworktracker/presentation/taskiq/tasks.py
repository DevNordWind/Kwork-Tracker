from taskiq import AsyncBroker

from kworktracker.config.config import Config

from .notification import register_notification_tasks
from .project import register_project_tasks


def register_tasks(broker: AsyncBroker, config: Config) -> None:
    register_project_tasks(broker=broker, config=config.kwork)
    register_notification_tasks(broker=broker)
