from kworktracker.app.common.port import DatabaseSession
from kworktracker.app.user.cmd.sync import SyncUser, SyncUserCmd
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.common.value_object import UserActor
from kworktracker.domain.user.enums import UserRole
from kworktracker.domain.user.value_object import TelegramId
from tests.factory.user import UserFactory
from tests.integration.fake import DEFAULT_ADMIN_TG_ID


class TestSyncUserHappyPath:
    async def test_creates_new_user_if_not_exists(
        self, register_user: SyncUser, user_repo: UserRepo
    ) -> None:
        # Act
        actor = await register_user(SyncUserCmd(telegram_id=123))

        # Assert
        refreshed_user = await user_repo.get(user_id=actor.id)
        assert refreshed_user is not None
        assert refreshed_user.telegram_id == TelegramId(123)

    async def test_sync_if_already_exists(
        self, register_user: SyncUser, user_repo: UserRepo, session: DatabaseSession
    ) -> None:
        # Act
        user = UserFactory.build(
            is_bot_banned=True, role=UserRole.STRANGER, telegram_id=DEFAULT_ADMIN_TG_ID
        )
        telegram_id = user.telegram_id
        expected_actor = UserActor(role=UserRole.ADMIN, id=user.id)
        await user_repo.add(user)
        await session.commit()

        # Act
        actor = await register_user(cmd=SyncUserCmd(telegram_id=telegram_id))

        # Assert
        assert actor == expected_actor
        refreshed_user = await user_repo.get(user_id=actor.id)
        assert refreshed_user is not None
        assert refreshed_user.is_bot_banned is False
        assert refreshed_user.role == UserRole.ADMIN
