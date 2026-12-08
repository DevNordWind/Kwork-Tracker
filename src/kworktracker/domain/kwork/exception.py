from typing import Final

from kworktracker.domain.common.exception import (
    DomainConflictError,
    DomainError,
    DomainPermissionDeniedError,
    DomainRuleViolationError,
    EntityNotFoundError,
)
from kworktracker.domain.kwork.value_object import (
    KworkProjectExternalId,
    KworkProjectId,
)

ENTITY_KIND: Final[str] = "KworkProject"


class KworkProjectError(DomainError): ...


class KworkProjectNotFoundError(KworkProjectError, EntityNotFoundError):
    def __init__(self, ident: KworkProjectId | KworkProjectExternalId) -> None:
        super().__init__(ident=str(ident), entity_kind=ENTITY_KIND)


class KworkProjectConflictError(KworkProjectError, DomainConflictError):
    def __init__(self, reason: str) -> None:
        super().__init__(reason=reason, entity_kind=ENTITY_KIND)


class KworkProjectPermissionDeniedError(KworkProjectError, DomainPermissionDeniedError):
    def __init__(self, action: str, reason: str | None = None) -> None:
        super().__init__(entity_kind=ENTITY_KIND, action=action, reason=reason)


class KworkProjectAlreadyExistsErrorError(KworkProjectConflictError):
    def __init__(self) -> None:
        super().__init__(reason="Already exists")


class KworkProjectRuleViolationError(KworkProjectError, DomainRuleViolationError):
    def __init__(self, rule: str, action: str) -> None:
        super().__init__(rule=rule, action=action, entity_kind=ENTITY_KIND)
