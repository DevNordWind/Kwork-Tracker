from collections.abc import Iterable
from dataclasses import dataclass
from typing import override

from kworktracker.domain.factory.user import UserFactory
from kworktracker.domain.port.clock import Clock
from kworktracker.domain.port.user import UserAdminsProvider
from kworktracker.domain.port.uuid_provider import UUIDProvider
from kworktracker.domain.value_object.user import TelegramId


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
    ) -> UserFactory:
        return UserFactory(
            uuid_provider=uuid_provider or self.uuid_provider,
            clock=clock or self.clock,
            admins_provider=admins_provider or self.admins_provider,
        )
