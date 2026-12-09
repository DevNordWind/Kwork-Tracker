from enum import StrEnum
from typing import override


class DomainError(Exception):
    """Base class for all domain-level errors."""


class EntityNotFoundError(DomainError):
    def __init__(self, entity_kind: str, ident: str) -> None:
        super().__init__(entity_kind, ident)
        self.entity_kind = entity_kind
        self.ident = ident

    @override
    def __str__(self) -> str:
        return f"{self.entity_kind} '{self.ident}' was not found"


class DomainConflictError(DomainError):
    def __init__(self, entity_kind: str, reason: str) -> None:
        super().__init__(entity_kind, reason)
        self.entity_kind = entity_kind
        self.reason = reason

    @override
    def __str__(self) -> str:
        return f"{self.entity_kind} conflict: {self.reason}"


class AlreadyExistsError(DomainConflictError):
    def __init__(self, entity_kind: str) -> None:
        super().__init__(reason="Already exits", entity_kind=entity_kind)


class DomainPermissionDeniedError(DomainError):
    def __init__(
        self,
        entity_kind: str,
        action: str,
        reason: str | None = None,
    ) -> None:
        super().__init__(entity_kind, action, reason)
        self.entity_kind = entity_kind
        self.action = action
        self.reason = reason

    @override
    def __str__(self) -> str:
        message = f"{self.entity_kind}: permission denied while trying to {self.action}"
        if self.reason is not None:
            message += f" ({self.reason})"
        return message


class DomainRuleViolationError(DomainError):
    def __init__(self, entity_kind: str, rule: str, action: str) -> None:
        super().__init__(entity_kind, rule, action)
        self.entity_kind = entity_kind
        self.rule = rule
        self.action = action

    @override
    def __str__(self) -> str:
        return f"{self.entity_kind}: rule '{self.rule}' violated while trying to {self.action}"  # noqa: E501


class ValueObjectError(DomainError, ValueError): ...


class LengthViolationKind(StrEnum):
    TOO_LONG = "TOO_LONG"
    TOO_SHORT = "TOO_SHORT"


class LengthViolationError(ValueObjectError):
    def __init__(self, kind: LengthViolationKind, allowed: int) -> None:
        super().__init__(kind, allowed)
        self.kind = kind
        self.allowed = allowed

    @override
    def __str__(self) -> str:
        match self.kind:
            case LengthViolationKind.TOO_LONG:
                return f"Length must not exceed {self.allowed} characters"
            case LengthViolationKind.TOO_SHORT:
                return f"Length must be at least {self.allowed} characters"
