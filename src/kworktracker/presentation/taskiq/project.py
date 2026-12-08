import asyncio
from asyncio import Semaphore
from typing import Final

from dishka import FromDishka
from dishka.integrations.taskiq import inject
from taskiq import AsyncBroker

from kworktracker.app.kwork.cmd.sync import (
    SyncKworkProject,
    SyncKworkProjectCmd,
)
from kworktracker.app.kwork.port.data_provider import (
    KworkProjectDataProvider,
    RetryableKworkProjectDataProviderError,
)
from kworktracker.config.kwork import KworkConfig
from kworktracker.domain.value_object.kwork import (
    FetchedProjectSnapshot,
)

SYNC_PROJECT_TASK_NAME: Final[str] = "SYNC_PROJECT_TASK"
FETCH_AND_EXECUTE_SYNCS_TASK_NAME: Final[str] = "FETCH_AND_EXECUTE_SYNCS"


def register_project_tasks(broker: AsyncBroker, config: KworkConfig) -> None:
    @broker.task(task_name=SYNC_PROJECT_TASK_NAME, retry_on_error=False)
    @inject(patch_module=True)
    async def sync_project(
        fetched: FetchedProjectSnapshot, handler: FromDishka[SyncKworkProject]
    ) -> None:
        await handler(SyncKworkProjectCmd(fetched=fetched))

    @broker.task(
        task_name=FETCH_AND_EXECUTE_SYNCS_TASK_NAME,
        schedule=[{"interval": config.refresh_projects_interval}],
        retry_on_error=True,
        max_retries=3,
        types_of_exceptions=[RetryableKworkProjectDataProviderError],
    )
    @inject(patch_module=True)
    async def fetch_and_execute_syncs(
        provider: FromDishka[KworkProjectDataProvider],
    ) -> None:
        fetched = await provider.fetch_many()
        if not fetched:
            return

        sem = Semaphore(value=50)

        async def _task(fetched_data: FetchedProjectSnapshot) -> None:
            async with sem:
                # pyrefly: ignore[no-matching-overload]
                await sync_project.kiq(fetched_data)

        await asyncio.gather(*(_task(fetched_data) for fetched_data in fetched))
