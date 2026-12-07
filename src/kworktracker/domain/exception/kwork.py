from typing import Final

from kworktracker.domain.exception.common import (
    DomainConflictError,
    DomainRuleViolationError,
)
from kworktracker.domain.value_object.kwork import (
    KworkProjectExternalId,
    KworkProjectId,
)

from .common import (
    DomainError,
    EntityNotFoundError,
)

_ENTITY_KIND: Final[str] = "KworkProject"


class KworkProjectError(DomainError): ...


class KworkProjectNotFoundError(KworkProjectError, EntityNotFoundError):
    def __init__(self, ident: KworkProjectId | KworkProjectExternalId) -> None:
        super().__init__(ident=str(ident), entity_kind=_ENTITY_KIND)


class KworkProjectConflictError(KworkProjectError, DomainConflictError):
    def __init__(self, reason: str) -> None:
        super().__init__(reason=reason, entity_kind=_ENTITY_KIND)


class KworkProjectAlreadyExistsErrorError(KworkProjectConflictError):
    def __init__(self) -> None:
        super().__init__(reason="Already exists")


class KworkProjectRuleViolationError(KworkProjectError, DomainRuleViolationError):
    def __init__(self, rule: str, action: str) -> None:
        super().__init__(rule=rule, action=action, entity_kind=_ENTITY_KIND)
