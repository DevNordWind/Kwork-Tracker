from typing import Final

from dishka import Provider

from .common import CommonAdaptersProvider
from .config import ConfigProvider
from .framework import (
    AiogramProvider,
    KworkProvider,
    SqlAlchemyProvider,
    TaskIqProvider,
)
from .kwork import (
    KworkProjectAdaptersProvider,
    KworkProjectHandlersProvider,
)
from .presentation import TextProvider
from .user import UserAdaptersProvider, UserDomainProvider, UserHandlersProvider

PROVIDERS: Final[tuple[Provider, ...]] = (
    KworkProjectAdaptersProvider(),
    KworkProjectHandlersProvider(),
    CommonAdaptersProvider(),
    SqlAlchemyProvider(),
    ConfigProvider(),
    UserAdaptersProvider(),
    UserDomainProvider(),
    UserHandlersProvider(),
    TaskIqProvider(),
    TextProvider(),
    AiogramProvider(),
    KworkProvider(),
)
