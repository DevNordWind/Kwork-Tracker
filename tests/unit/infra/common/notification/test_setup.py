import importlib
import inspect
import pkgutil
from typing import Any
from unittest.mock import create_autospec

import pytest

import kworktracker.app
from kworktracker.app.common.port.notification import Notification
from kworktracker.infra.common.notification.normalizer import TextNormalizer
from kworktracker.infra.common.notification.renderer.registry import RendererRegistry

# adjust the path to the actual module where setup_registry lives
from kworktracker.infra.common.notification.setup import setup_registry
from kworktracker.presentation.aiogram.port.text import Text


def _import_all_submodules(package: Any) -> None:  # noqa: ANN401
    for module_info in pkgutil.walk_packages(
        package.__path__, prefix=f"{package.__name__}."
    ):
        importlib.import_module(module_info.name)


def _all_subclasses(cls: type) -> set[type]:
    result: set[type] = set()
    stack = [cls]
    while stack:
        current = stack.pop()
        for sub in current.__subclasses__():
            if sub not in result:
                result.add(sub)
                stack.append(sub)
    return result


def _app_notification_types() -> set[type[Notification]]:
    _import_all_submodules(kworktracker.app)

    return {
        sub
        for sub in _all_subclasses(Notification)
        if sub.__module__.startswith("kworktracker.app") and not inspect.isabstract(sub)
    }


@pytest.fixture
def registry() -> RendererRegistry:
    return setup_registry(
        text=create_autospec(Text, instance=True),
        normalizer=create_autospec(TextNormalizer, instance=True),
    )


def test_all_app_notifications_are_registered(registry: RendererRegistry) -> None:
    expected = _app_notification_types()

    assert expected, "No Notification subtypes found; check the discovery logic"

    missing = expected - registry.registered

    assert not missing, (
        "No renderer registered for the following notifications: "
        + ", ".join(sorted(t.__qualname__ for t in missing))
    )
