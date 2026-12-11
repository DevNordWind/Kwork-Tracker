from dataclasses import dataclass

from kworktracker.app.common.port import ActorProvider, DatabaseSession
from kworktracker.app.kwork.port.data_provider import KworkProjectDataProvider
from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.domain.common.port import Clock
from kworktracker.domain.kwork.entity import KworkProject
from kworktracker.domain.kwork.exception import KworkProjectNotFoundError
from kworktracker.domain.kwork.policy import KworkProjectAccessPolicy
from kworktracker.domain.kwork.value_object import (
    KworkProjectExternalId,
)


@dataclass(slots=True, frozen=True)
class RefreshKworkProjectCmd:
    external_id: int


class RefreshKworkProject:
    def __init__(
        self,
        project_repo: KworkProjectRepo,
        data_provider: KworkProjectDataProvider,
        session: DatabaseSession,
        clock: Clock,
        actor_provider: ActorProvider,
    ) -> None:
        self._project_repo = project_repo
        self._data_provider = data_provider
        self._session = session
        self._clock = clock
        self._actor_prvider = actor_provider

    async def __call__(self, cmd: RefreshKworkProjectCmd) -> None:
        KworkProjectAccessPolicy.ensure_can_sync(actor=await self._actor_prvider.get())

        project = await self._get(cmd)
        external_id = project.external_id
        await self._session.commit()

        fetched = await self._data_provider.fetch(project_id=external_id)

        project = await self._get(cmd)
        project.sync(now=self._clock.now(), fetched=fetched)
        await self._session.commit()

    async def _get(self, cmd: RefreshKworkProjectCmd) -> KworkProject:
        project = await self._project_repo.get_by_external_id(
            external_id=KworkProjectExternalId(cmd.external_id)
        )
        if project is None:
            raise KworkProjectNotFoundError(
                ident=KworkProjectExternalId(cmd.external_id)
            )

        return project
