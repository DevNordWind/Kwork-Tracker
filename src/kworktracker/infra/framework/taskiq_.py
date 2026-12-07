from typing import Any, Final

from taskiq import AsyncBroker, SmartRetryMiddleware
from taskiq.abc.serializer import TaskiqSerializer
from taskiq.serializers import ORJSONSerializer
from taskiq_redis import RedisAsyncResultBackend, RedisStreamBroker

from kworktracker.config.config import Config
from kworktracker.presentation.taskiq import register_tasks

MAX_LEN: Final[int] = 99_999
RESULT_EX_TIME: Final[int] = 3600
SERIALIZER: Final[TaskiqSerializer] = ORJSONSerializer()


def make_broker(config: Config) -> AsyncBroker:
    redis_url = config.redis.url

    backend: RedisAsyncResultBackend[Any] = RedisAsyncResultBackend(
        redis_url=redis_url,
        result_ex_time=RESULT_EX_TIME,
        serializer=SERIALIZER,
    )
    broker: AsyncBroker = (
        RedisStreamBroker(
            url=redis_url,
            maxlen=MAX_LEN,
        )
        .with_middlewares(SmartRetryMiddleware())
        .with_result_backend(backend)
    )

    register_tasks(broker=broker, config=config)
    return broker
