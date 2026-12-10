from kworktracker.app.kwork.cmd.sync import NewProjectNotification
from kworktracker.infra.common.notification.renderer.registry import RendererRegistry
from kworktracker.presentation.aiogram.adapter.renderer.project import (
    NewProjectRenderer,
)
from kworktracker.presentation.aiogram.port import Text
from kworktracker.presentation.aiogram.util.normalizer import TextNormalizer


def setup_registry(text: Text, normalizer: TextNormalizer) -> RendererRegistry:
    registry = RendererRegistry()

    registry.register(
        kind=NewProjectNotification,
        renderer=NewProjectRenderer(text=text, normalizer=normalizer),
    )

    return registry
