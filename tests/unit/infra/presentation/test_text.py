import logging
from pathlib import Path
from typing import Any
from unittest.mock import patch
from uuid import UUID

import pytest

from kworktracker.infra.presentation.text import FluentText, FluentTranslatorHub

MODULE_PATH = "kworktracker.infra.presentation.text"


class FakeFluentBundle:
    def __init__(
        self,
        format_result: tuple[str, list[Any]] | Exception = ("", []),
        compiled_messages: dict[str, Any] | None = None,
    ) -> None:
        self._format_result = format_result
        self._compiled_messages: dict[str, Any] = (
            compiled_messages if compiled_messages is not None else {}
        )
        self.format_calls: list[tuple[str, dict[str, Any]]] = []

    def format(self, key: str, kwargs: dict[str, Any]) -> tuple[str, list[Any]]:
        self.format_calls.append((key, kwargs))
        if isinstance(self._format_result, Exception):
            raise self._format_result
        return self._format_result


# ===============================================================
# FluentText
# ===============================================================


class TestFluentText:
    def test_call_formats_message_with_kwargs(self) -> None:
        # Arrange
        bundle = FakeFluentBundle(format_result=("Hello, World!", []))
        # pyrefly: ignore[bad-argument-type]
        sut = FluentText(bundle)

        # Act
        result = sut("greeting", name="World")

        # Assert
        assert result == "Hello, World!"
        assert bundle.format_calls == [("greeting", {"name": "World"})]

    def test_call_without_kwargs_passes_empty_dict_to_bundle(self) -> None:
        # Arrange
        bundle = FakeFluentBundle(format_result=("Hi", []))
        # pyrefly: ignore[bad-argument-type]
        sut = FluentText(bundle)

        # Act
        result = sut("hi")

        # Assert
        assert result == "Hi"
        assert bundle.format_calls == [("hi", {})]

    def test_call_stringifies_none_kwarg(self) -> None:
        # Arrange
        bundle = FakeFluentBundle(format_result=("", []))
        # pyrefly: ignore[bad-argument-type]
        sut = FluentText(bundle)

        # Act
        sut("key", value=None)

        # Assert
        assert bundle.format_calls == [("key", {"value": "None"})]

    def test_call_stringifies_bool_kwarg(self) -> None:
        # Arrange
        bundle = FakeFluentBundle(format_result=("", []))
        # pyrefly: ignore[bad-argument-type]
        sut = FluentText(bundle)

        # Act
        sut("key", flag=True)

        # Assert
        assert bundle.format_calls == [("key", {"flag": "True"})]

    def test_call_stringifies_uuid_kwarg(self) -> None:
        # Arrange
        bundle = FakeFluentBundle(format_result=("", []))
        # pyrefly: ignore[bad-argument-type]
        sut = FluentText(bundle)
        value = UUID("12345678-1234-5678-1234-567812345678")

        # Act
        sut("key", id=value)

        # Assert
        assert bundle.format_calls == [("key", {"id": str(value)})]

    def test_call_does_not_stringify_int_kwarg(self) -> None:
        # Arrange
        bundle = FakeFluentBundle(format_result=("", []))
        # pyrefly: ignore[bad-argument-type]
        sut = FluentText(bundle)

        # Act
        sut("key", count=42)

        # Assert
        assert bundle.format_calls == [("key", {"count": 42})]

    def test_call_mixes_stringified_and_passthrough_kwargs(self) -> None:
        # Arrange
        bundle = FakeFluentBundle(format_result=("", []))
        # pyrefly: ignore[bad-argument-type]
        sut = FluentText(bundle)
        uid = UUID("12345678-1234-5678-1234-567812345678")

        # Act
        sut("key", a=None, b=1, c=uid, d="raw")

        # Assert
        assert bundle.format_calls == [
            ("key", {"a": "None", "b": 1, "c": str(uid), "d": "raw"})
        ]

    def test_call_returns_key_and_logs_when_key_not_found(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        # Arrange
        bundle = FakeFluentBundle(format_result=KeyError("missing"))
        # pyrefly: ignore[bad-argument-type]
        sut = FluentText(bundle)

        # Act
        with caplog.at_level(logging.ERROR):
            result = sut("missing.key")

        # Assert
        assert result == "missing.key"
        assert "missing.key" in caplog.text

    def test_call_logs_errors_but_returns_formatted_result(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        # Arrange
        bundle = FakeFluentBundle(format_result=("broken", ["some error"]))
        # pyrefly: ignore[bad-argument-type]
        sut = FluentText(bundle)

        # Act
        with caplog.at_level(logging.ERROR):
            result = sut("key")

        # Assert
        assert result == "broken"
        assert "some error" in caplog.text

    def test_is_key_exist_returns_true_for_existing_key(self) -> None:
        # Arrange
        bundle = FakeFluentBundle(compiled_messages={"hello": object()})
        # pyrefly: ignore[bad-argument-type]
        sut = FluentText(bundle)

        # Act
        result = sut.is_key_exist("hello")

        # Assert
        assert result is True

    def test_is_key_exist_returns_false_for_missing_key(self) -> None:
        # Arrange
        bundle = FakeFluentBundle(compiled_messages={"hello": object()})
        # pyrefly: ignore[bad-argument-type]
        sut = FluentText(bundle)

        # Act
        result = sut.is_key_exist("missing")

        # Assert
        assert result is False


# ===============================================================
# FluentTranslatorHub
# ===============================================================


class TestFluentTranslatorHub:
    def test_init_loads_bundle_from_base_dir(self, tmp_path: Path) -> None:
        # Arrange
        ftl_file = tmp_path / "messages.ftl"
        ftl_file.write_text("hello = Hello", encoding="utf-8")

        with patch(f"{MODULE_PATH}.FluentBundle") as bundle_cls:
            # Act
            sut = FluentTranslatorHub(base_dir=tmp_path)

        # Assert
        bundle_cls.from_files.assert_called_once_with(
            locale="ru-RU",
            filenames=[ftl_file],
            use_isolating=False,
        )
        assert sut.bundle is bundle_cls.from_files.return_value

    def test_call_returns_fluent_text_wrapping_the_bundle(self, tmp_path: Path) -> None:
        # Arrange
        with patch(f"{MODULE_PATH}.FluentBundle"):
            sut = FluentTranslatorHub(base_dir=tmp_path)

            # Act
            text = sut()

        # Assert
        assert isinstance(text, FluentText)
        assert text.bundle is sut.bundle

    def test_get_files_returns_all_ftl_files_recursively(self, tmp_path: Path) -> None:
        # Arrange
        (tmp_path / "a.ftl").write_text("a = A", encoding="utf-8")
        (tmp_path / "b.ftl").write_text("b = B", encoding="utf-8")
        (tmp_path / "ignored.txt").write_text("nope", encoding="utf-8")
        sub = tmp_path / "sub"
        sub.mkdir()
        (sub / "c.ftl").write_text("c = C", encoding="utf-8")

        with patch(f"{MODULE_PATH}.FluentBundle"):
            sut = FluentTranslatorHub(base_dir=tmp_path)

            # Act
            result = sut.get_files()

        # Assert
        assert set(result) == {
            tmp_path / "a.ftl",
            tmp_path / "b.ftl",
            sub / "c.ftl",
        }

    def test_get_files_with_locale_dir_returns_only_files_from_subdir(
        self, tmp_path: Path
    ) -> None:
        # Arrange
        (tmp_path / "a.ftl").write_text("a = A", encoding="utf-8")
        en = tmp_path / "en"
        en.mkdir()
        (en / "b.ftl").write_text("b = B", encoding="utf-8")

        with patch(f"{MODULE_PATH}.FluentBundle"):
            sut = FluentTranslatorHub(base_dir=tmp_path)

            # Act
            result = sut.get_files(locale_dir="en")

        # Assert
        assert result == [en / "b.ftl"]

    def test_get_files_returns_empty_list_when_base_dir_missing(
        self, tmp_path: Path
    ) -> None:
        # Arrange
        missing = tmp_path / "does-not-exist"

        with patch(f"{MODULE_PATH}.FluentBundle"):
            sut = FluentTranslatorHub(base_dir=missing)

            # Act
            result = sut.get_files()

        # Assert
        assert result == []

    def test_get_files_returns_empty_list_when_locale_dir_missing(
        self, tmp_path: Path
    ) -> None:
        # Arrange
        with patch(f"{MODULE_PATH}.FluentBundle"):
            sut = FluentTranslatorHub(base_dir=tmp_path)

            # Act
            result = sut.get_files(locale_dir="missing")

        # Assert
        assert result == []
