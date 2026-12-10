import pytest

from kworktracker.app.common.port import DatabaseSession
from kworktracker.app.kwork.cmd.mark_bot_banned import MarkBotBannedCmd
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.common.exception import (
    DomainPermissionDeniedError,
    EntityNotFoundError,
)
from kworktracker.domain.user.exception import (
    ENTITY_KIND,
    UserNotFoundError,
    UserPermissionDeniedError,
)
from tests.const import FIXED_AWARE_DT
from tests.factory.user import UserFactory
from tests.integration.app.user.factory import MarkBotBannedFactory
from tests.integration.fake import FakeActorProvider


@pytest.mark.asyncio
class TestMarkBotBannedHappyPath:
    async def test_mark_bot_banned(
        self,
        user_repo: UserRepo,
        session: DatabaseSession,
        mark_bot_banned: MarkBotBannedFactory,
    ) -> None:
        # Arrange
        user = UserFactory.build(is_bot_banned=False)
        telegram_id = user.telegram_id
        await user_repo.add(user)
        await session.commit()

        sut = mark_bot_banned.make()

        # Act
        await sut(MarkBotBannedCmd(telegram_id=telegram_id))

        # Assert
        refreshed_user = await user_repo.get_by_telegram_id(telegram_id=telegram_id)
        assert refreshed_user is not None

        assert refreshed_user.is_bot_banned is True
        assert refreshed_user.refreshed_at == FIXED_AWARE_DT


@pytest.mark.asyncio
class TestMarkBotBannedNegativePath:
    async def test_raises_not_found(
        self, mark_bot_banned: MarkBotBannedFactory
    ) -> None:
        # Arrange
        sut = mark_bot_banned.make()

        # Act & Assert
        with pytest.raises(UserNotFoundError) as e:
            await sut(MarkBotBannedCmd(telegram_id=123))

        assert e.value.entity_kind == ENTITY_KIND
        assert e.value.ident == "123"
        assert isinstance(e.value, EntityNotFoundError)

    async def test_raises_permission_denied(
        self,
        mark_bot_banned: MarkBotBannedFactory,
        user_repo: UserRepo,
        session: DatabaseSession,
    ) -> None:
        # Arrange
        user = UserFactory.build(is_bot_banned=False)
        telegram_id = user.telegram_id
        await user_repo.add(user)
        await session.commit()
        sut = mark_bot_banned.make(actor_provider=FakeActorProvider.make_with_user())

        # Act & Assert
        with pytest.raises(UserPermissionDeniedError) as e:
            await sut(MarkBotBannedCmd(telegram_id=telegram_id))

        assert e.value.entity_kind == ENTITY_KIND
        assert isinstance(e.value, DomainPermissionDeniedError)
