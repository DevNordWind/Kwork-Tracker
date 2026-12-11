from collections import deque
from collections.abc import AsyncGenerator
from typing import Any, override

from aiogram import Bot
from aiogram.client.session.base import BaseSession
from aiogram.methods import TelegramMethod
from aiogram.methods.base import Response
from aiogram.types import User


class MockedSession(BaseSession):
    def __init__(self) -> None:
        super().__init__()
        self.responses: deque[Response[Any]] = deque()
        self.requests: deque[TelegramMethod[Any]] = deque()

    def add_result(self, response: Response[Any]) -> None:
        self.responses.append(response)

    def get_request(self) -> TelegramMethod[Any]:
        return self.requests.pop()

    @override
    async def close(self) -> None:
        return None

    @override
    async def make_request(
        self,
        bot: Bot,
        method: TelegramMethod[Any],
        timeout: int | None = None,
    ) -> Any:
        self.requests.append(method)
        response = self.responses.pop()
        self.check_response(
            bot=bot,
            method=method,
            status_code=response.error_code or 200,
            content=response.model_dump_json(),
        )
        return response.result

    @override
    async def stream_content(  # type: ignore[override]
        self,
        *args: Any,
        **kwargs: Any,
    ) -> AsyncGenerator[bytes]:
        yield b""


class MockedBot(Bot):
    session: MockedSession  # type: ignore[assignment]

    def __init__(self) -> None:
        super().__init__("42:TEST", session=MockedSession())
        # pyrefly: ignore[bad-assignment]
        self._me = User(
            id=self.id,
            is_bot=True,
            first_name="FirstName",
            username="tbot",
        )

    def add_result_for(
        self,
        method: type[TelegramMethod[Any]],
        *,
        ok: bool,
        result: Any = None,  # noqa: ANN401
        description: str | None = None,
        error_code: int = 200,
    ) -> None:
        self.session.add_result(
            Response[method.__returning__](  # type: ignore[name-defined]
                ok=ok,
                result=result,
                description=description,
                error_code=error_code,
            )
        )

    def get_request(self) -> TelegramMethod[Any]:
        return self.session.get_request()

    @property
    def sent_requests_count(self) -> int:
        return len(self.session.requests)
