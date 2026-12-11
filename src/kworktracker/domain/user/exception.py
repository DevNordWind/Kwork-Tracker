from typing import Final

from kworktracker.domain.common.exception import (
    AlreadyExistsError,
    DomainError,
    DomainPermissionDeniedError,
    DomainRuleViolationError,
    EntityNotFoundError,
)
from kworktracker.domain.user.value_object import TelegramId, UserId

ENTITY_KIND: Final[str] = "User"


class UserError(DomainError): ...


class UserNotFoundError(UserError, EntityNotFoundError):
    def __init__(self, ident: UserId | TelegramId) -> None:
        super().__init__(ident=str(ident), entity_kind=ENTITY_KIND)


class UserAlreadyExistsError(UserError, AlreadyExistsError):
    def __init__(self) -> None:
        super().__init__(entity_kind=ENTITY_KIND)


class UserRuleViolationError(UserError, DomainRuleViolationError):
    def __init__(self, rule: str, action: str) -> None:
        super().__init__(rule=rule, action=action, entity_kind=ENTITY_KIND)


class UserPermissionDeniedError(UserError, DomainPermissionDeniedError):
    def __init__(self, action: str, reason: str | None = None) -> None:
        super().__init__(entity_kind=ENTITY_KIND, action=action, reason=reason)
