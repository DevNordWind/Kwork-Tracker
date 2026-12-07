from dishka import Provider, Scope, provide

from kworktracker.infra.presentation.text import FluentTranslatorHub
from kworktracker.presentation.aiogram.port.text import Text, TranslatorHub


class TextProvider(Provider):
    scope = Scope.APP

    @provide
    async def t_hub(self) -> TranslatorHub:
        return FluentTranslatorHub()

    @provide
    async def text(self, t_hub: TranslatorHub) -> Text:
        return t_hub()
