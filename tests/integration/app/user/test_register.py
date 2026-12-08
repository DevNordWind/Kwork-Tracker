import pytest

from kworktracker.app.user.cmd.register import RegisterUser, RegisterUserCmd
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.user.exception import UserAlreadyExistsError
from kworktracker.domain.user.value_object import TelegramId, UserId
from tests.factory.user import UserFactory


class TestRegisterUserHappyPath:
    async def test_creates_new_user(
        self, register_user: RegisterUser, user_repo: UserRepo
    ) -> None:
        # Act
        user_id = await register_user(RegisterUserCmd(telegram_id=123))

        # Assert
        refreshed_user = await user_repo.get(user_id=UserId(user_id))
        assert refreshed_user is not None
        assert refreshed_user.telegram_id == TelegramId(123)


class TestRegisterUserNegativePath:
    async def test_raises_if_user_already_exists(
        self, register_user: RegisterUser, user_repo: UserRepo
    ) -> None:
        # Arrange
        await user_repo.add(user=UserFactory.build(telegram_id=TelegramId(123)))

        # Act & Assert
        with pytest.raises(UserAlreadyExistsError):
            await register_user(RegisterUserCmd(telegram_id=123))
