from kworktracker.domain.common.value_object import Actor, SystemActor, UserActor
from kworktracker.domain.kwork.exception import KworkProjectPermissionDeniedError
from kworktracker.domain.user.enums import UserRole


class KworkProjectAccessPolicy:
    @classmethod
    def ensure_can_sync(cls, actor: Actor) -> None:
        match actor:
            case SystemActor():
                return
            case UserActor():
                if actor.role == UserRole.ADMIN:
                    return

        raise KworkProjectPermissionDeniedError(
            action="sync",
            reason="only admins or system can sync projects",
        )
