from kworktracker.app.kwork.cmd.refresh import NewProjectNotification
from kworktracker.infra.common.notification.normalizer import TextNormalizer
from kworktracker.infra.common.notification.renderer.project import NewProjectRenderer
from kworktracker.presentation.aiogram.port.text import Text

from .renderer.registry import RendererRegistry


def setup_registry(text: Text, normalizer: TextNormalizer) -> RendererRegistry:
    registry = RendererRegistry()

    registry.register(
        kind=NewProjectNotification,
        renderer=NewProjectRenderer(text=text, normalizer=normalizer),
    )

    return registry
