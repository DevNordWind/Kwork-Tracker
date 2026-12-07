from kworktracker.domain.enums.user import UserRole
from kworktracker.domain.value_object.user import TelegramId, UserId
from tests.unit.factory.const import TELEGRAM_ID

from .fake import UserFactoryBuilder


class TestUserFactoryMake:
    def test_assign_stranger_role_if_not_present_in_admin_provider(
        self, user_factory: UserFactoryBuilder
    ) -> None:
        # Arrange
        factory = user_factory.make()
        telegram_id = TelegramId(2)
        now, uuid = user_factory.clock.now(), user_factory.uuid_provider()
        assert telegram_id != TELEGRAM_ID

        # Act
        user = factory.make(telegram_id=telegram_id)

        # Assert
        assert user.role == UserRole.STRANGER
        assert user.id == UserId(uuid)
        assert user.reg_at == now
        assert user.telegram_id == telegram_id

    def test_assign_admin_role_if_present_in_admin_provider(
        self, user_factory: UserFactoryBuilder
    ) -> None:
        # Arrange
        factory = user_factory.make()
        now, uuid = user_factory.clock.now(), user_factory.uuid_provider()

        # Act
        user = factory.make(telegram_id=TELEGRAM_ID)

        # Assert
        assert user.role == UserRole.ADMIN
        assert user.id == UserId(uuid)
        assert user.reg_at == now
        assert user.telegram_id == TELEGRAM_ID
