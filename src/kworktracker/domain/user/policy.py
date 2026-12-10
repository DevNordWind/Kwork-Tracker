from kworktracker.domain.common.value_object import Actor, SystemActor
from kworktracker.domain.user.exception import UserPermissionDeniedError


class UserAccessPolicy:
    @classmethod
    def ensure_can_mark_bot_banned(cls, actor: Actor) -> None:
        if not isinstance(actor, SystemActor):
            raise UserPermissionDeniedError(
                action="mark_bot_banned",
                reason="only system can mark user as bot banned",
            )
