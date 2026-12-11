from kworktracker.domain.user.enums import UserRole
from tests.const import FIXED_AWARE_DT
from tests.factory.user import UserFactory


class TestUserMarkBotBanned:
    def test_mark_bot_banned(
        self,
    ) -> None:
        # Act
        user = UserFactory.build(is_bot_banned=False)

        # Act
        user.mark_bot_banned(now=FIXED_AWARE_DT)

        # Assert
        assert user.refreshed_at == FIXED_AWARE_DT
        assert user.is_bot_banned is True

    def test_does_not_change_refreshed_at_if_already_banned(
        self,
    ) -> None:
        # Act
        user = UserFactory.build(is_bot_banned=True)

        # Act
        user.mark_bot_banned(now=FIXED_AWARE_DT)

        # Assert
        assert user.refreshed_at is None


class TestUserSync:
    def test_sync_user(
        self,
    ) -> None:
        # Arrange
        user = UserFactory.build(
            role=UserRole.STRANGER,
            is_bot_banned=True,
        )

        # Act
        user.sync(now=FIXED_AWARE_DT, new_role=UserRole.ADMIN)

        # Assert
        assert user.refreshed_at == FIXED_AWARE_DT
        assert user.is_bot_banned is False
        assert user.role == UserRole.ADMIN

    def test_does_not_change_refreshed_at_if_nothing_to_sync(
        self,
    ) -> None:
        # Arrange
        user = UserFactory.build(
            role=UserRole.ADMIN,
            is_bot_banned=False,
        )

        # Act
        user.sync(now=FIXED_AWARE_DT, new_role=UserRole.ADMIN)

        # Assert
        assert user.refreshed_at is None
