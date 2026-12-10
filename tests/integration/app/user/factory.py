from dataclasses import dataclass, field

from kworktracker.app.common.port import ActorProvider, DatabaseSession
from kworktracker.app.kwork.cmd.mark_bot_banned import MarkBotBanned
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.common.port import Clock
from tests.const import FIXED_DATETIME
from tests.integration.fake import FakeActorProvider
from tests.stub import StubClock


@dataclass(slots=True)
class MarkBotBannedFactory:
    user_repo: UserRepo
    session: DatabaseSession
    clock: Clock = field(default=StubClock(now=FIXED_DATETIME))
    actor_provider: ActorProvider = field(
        default_factory=FakeActorProvider.make_with_system
    )

    def make(self, actor_provider: ActorProvider | None = None) -> MarkBotBanned:
        return MarkBotBanned(
            user_repo=self.user_repo,
            session=self.session,
            clock=self.clock,
            actor_provider=actor_provider or self.actor_provider,
        )
