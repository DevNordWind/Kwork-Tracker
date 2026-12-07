from typing import Any

from kworktracker.app.common.port.notification import Notification

from .abc import NoRendererError, RenderedMessage, Renderer


class RendererRegistry:
    def __init__(
        self,
    ) -> None:
        self._renderers: dict[type[Notification], Renderer[Any]] = {}

    def register[NotificationT: Notification](
        self, kind: type[NotificationT], renderer: Renderer[NotificationT]
    ) -> None:
        self._renderers[kind] = renderer

    @property
    def registered(self) -> frozenset[type[Notification]]:
        return frozenset(self._renderers)

    def render(self, notification: Notification) -> RenderedMessage:
        try:
            renderer = self._renderers[type(notification)]
        except KeyError:
            raise NoRendererError(type(notification).__name__) from None

        return renderer(notification)
