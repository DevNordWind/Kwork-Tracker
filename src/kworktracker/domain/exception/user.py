from typing import Final

from kworktracker.domain.exception.common import (
    DomainConflictError,
    DomainRuleViolationError,
)
from kworktracker.domain.value_object.user import UserId

from .common import (
    DomainError,
    EntityNotFoundError,
)

_ENTITY_KIND: Final[str] = "User"


class UserError(DomainError): ...


class UserNotFoundError(UserError, EntityNotFoundError):
    def __init__(self, ident: UserId) -> None:
        super().__init__(ident=str(ident), entity_kind=_ENTITY_KIND)


class UserConflictError(UserError, DomainConflictError):
    def __init__(self, reason: str) -> None:
        super().__init__(entity_kind=_ENTITY_KIND, reason=reason)


class UserAlreadyExistsError(UserConflictError):
    def __init__(self) -> None:
        super().__init__(reason="Already exists")


class UserRuleViolationError(UserError, DomainRuleViolationError):
    def __init__(self, rule: str, action: str) -> None:
        super().__init__(rule=rule, action=action, entity_kind=_ENTITY_KIND)
