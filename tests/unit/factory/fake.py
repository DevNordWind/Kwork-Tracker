from collections.abc import Iterable
from dataclasses import dataclass
from typing import override

from kworktracker.domain.common.port import Clock, UUIDProvider
from kworktracker.domain.user.port import UserAdminsProvider
from kworktracker.domain.user.service import UserService
from kworktracker.domain.user.value_object import TelegramId


class FakeUserAdminsProvider(UserAdminsProvider):
    def __init__(self, telegram_ids: Iterable[TelegramId]) -> None:
        self._ids = frozenset(telegram_ids)

    @override
    def get(self) -> frozenset[TelegramId]:
        return self._ids


@dataclass(slots=True)
class UserFactoryBuilder:
    uuid_provider: UUIDProvider
    clock: Clock
    admins_provider: UserAdminsProvider

    def make(
        self,
        uuid_provider: UUIDProvider | None = None,
        clock: Clock | None = None,
        admins_provider: UserAdminsProvider | None = None,
    ) -> UserService:
        return UserService(
            uuid_provider=uuid_provider or self.uuid_provider,
            clock=clock or self.clock,
            admins_provider=admins_provider or self.admins_provider,
        )
