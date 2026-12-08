import pytest

from kworktracker.domain.common.port import Clock, UUIDProvider
from tests.unit.factory.const import TELEGRAM_ID
from tests.unit.factory.fake import FakeUserAdminsProvider, UserFactoryBuilder


@pytest.fixture
def user_factory(fixed_uuid: UUIDProvider, fixed_clock: Clock) -> UserFactoryBuilder:
    return UserFactoryBuilder(
        clock=fixed_clock,
        uuid_provider=fixed_uuid,
        admins_provider=FakeUserAdminsProvider(telegram_ids=[TELEGRAM_ID]),
    )
