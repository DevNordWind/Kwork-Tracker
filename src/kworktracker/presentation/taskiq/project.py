import asyncio
from asyncio import Semaphore
from typing import Final

from dishka import FromDishka
from dishka.integrations.taskiq import inject
from taskiq import AsyncBroker

from kworktracker.app.kwork.cmd.refresh import (
    RefreshKworkProject,
    RefreshKworkProjectCmd,
)
from kworktracker.app.kwork.port.data_provider import (
    KworkProjectDataProvider,
    RetryableKworkProjectDataProviderError,
)
from kworktracker.config.kwork import KworkConfig
from kworktracker.domain.value_object.kwork import (
    FetchedProjectSnapshot,
)

REFRESH_PROJECT_TASK_NAME: Final[str] = "REFRESH_PROJECT_TASK"
FETCH_AND_EXECUTE_TASK_NAME: Final[str] = "FETCH_AND_EXECUTE"


def register_project_tasks(broker: AsyncBroker, config: KworkConfig) -> None:
    @broker.task(task_name=REFRESH_PROJECT_TASK_NAME, retry_on_error=False)
    @inject(patch_module=True)
    async def refresh_project(
        fetched: FetchedProjectSnapshot, handler: FromDishka[RefreshKworkProject]
    ) -> None:
        await handler(RefreshKworkProjectCmd(fetched=fetched))

    @broker.task(
        task_name=FETCH_AND_EXECUTE_TASK_NAME,
        schedule=[{"interval": config.refresh_projects_interval}],
        retry_on_error=True,
        max_retries=3,
        types_of_exceptions=[RetryableKworkProjectDataProviderError],
    )
    @inject(patch_module=True)
    async def fetch_and_execute_refreshes(
        provider: FromDishka[KworkProjectDataProvider],
    ) -> None:
        fetched = await provider.fetch()
        if not fetched:
            return

        sem = Semaphore(value=50)

        async def _task(fetched_data: FetchedProjectSnapshot) -> None:
            async with sem:
                # pyrefly: ignore[no-matching-overload]
                await refresh_project.kiq(fetched_data)

        await asyncio.gather(*(_task(fetched_data) for fetched_data in fetched))
