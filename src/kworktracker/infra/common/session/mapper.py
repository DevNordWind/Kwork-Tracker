from collections.abc import Mapping
from types import MappingProxyType

from kworktracker.app.common.exception import AppError
from kworktracker.domain.common.exception import DomainError
from kworktracker.domain.kwork.exception import KworkProjectAlreadyExistsErrorError
from kworktracker.domain.user.exception import UserAlreadyExistsError


class IntegrityErrorMapper:
    MAPPING: Mapping[str, type[DomainError | AppError]] = MappingProxyType(
        {
            "ix_KworkProject_external_id": KworkProjectAlreadyExistsErrorError,
            "ix_User_telegram_id": UserAlreadyExistsError,
            "pk_User": UserAlreadyExistsError,
        },
    )

    @classmethod
    def to_domain(cls, constraint: str | None) -> type[DomainError | AppError] | None:
        if constraint is None:
            return None

        exc: type[DomainError | AppError] | None = cls.MAPPING.get(constraint)
        if not exc:
            return None

        return exc
