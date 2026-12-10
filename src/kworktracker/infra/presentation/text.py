import logging
from pathlib import Path
from typing import Any, override
from uuid import UUID

from fluent_compiler.bundle import FluentBundle  # type: ignore[import-untyped]

from kworktracker.presentation.aiogram.port import Text, TranslatorHub

NeedStringify = None | bool | UUID

logger = logging.getLogger(__name__)


class FluentText(Text):
    def __init__(self, bundle: FluentBundle) -> None:
        self.bundle: FluentBundle = bundle

    @override
    def __call__(self, key: str, **kwargs: Any) -> str:
        processed: dict[str, str] = self._handle_kwargs(kwargs) if kwargs else {}
        try:
            result, errors = self.bundle.format(key, processed)
        except KeyError:
            logger.exception("Key %s not found", key)
            return key
        if errors:
            logger.error(errors)
        return result  # type: ignore[no-any-return]

    @override
    def is_key_exist(self, key: str) -> bool:
        return key in self.bundle._compiled_messages  # noqa: SLF001

    @staticmethod
    def _handle_kwargs(kwargs: dict[str, Any]) -> dict[str, str]:
        return {
            k: str(v) if isinstance(v, NeedStringify) else v for k, v in kwargs.items()
        }


class FluentTranslatorHub(TranslatorHub):
    def __init__(
        self,
        base_dir: Path = Path("./texts"),
    ) -> None:
        self.base_dir: Path = base_dir
        self.bundle = FluentBundle.from_files(
            locale="ru-RU",
            filenames=list(self.base_dir.rglob("*.ftl")),
            use_isolating=False,
        )

    @override
    def __call__(self) -> FluentText:
        return FluentText(
            bundle=self.bundle,
        )

    def get_files(self, locale_dir: str | None = None) -> list[Path]:
        path = self.base_dir / locale_dir if locale_dir else self.base_dir

        if not path.exists():
            return []

        return list(path.rglob("*.ftl"))
