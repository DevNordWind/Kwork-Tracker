from kworktracker.domain.entity.kwork import KworkProject
from kworktracker.domain.port.clock import Clock
from kworktracker.domain.port.uuid_provider import UUIDProvider
from kworktracker.domain.value_object.kwork import KworkProjectData, KworkProjectId


class KworkProjectFactory:
    def __init__(self, clock: Clock, uuid_provider: UUIDProvider) -> None:
        self._clock = clock
        self._uuid_provider = uuid_provider

    def make(self, data: KworkProjectData) -> KworkProject:
        return KworkProject.make(
            project_id=KworkProjectId(self._uuid_provider()),
            data=data,
            created_at=self._clock.now(),
        )
