from dataclasses import dataclass

import pytest

from kworktracker.domain.common.entity import Entity


class _DummyEntity(Entity[str]): ...


class _AnotherDummy(Entity[str]): ...


@dataclass(slots=True, frozen=True)
class _MyEntity:
    id: str


class TestEntityEq:
    @pytest.mark.parametrize(
        ("original_id", "another_id", "is_equal"),
        [
            (
                "original-id",
                "original-id",
                True,
            ),
            (
                "original-id",
                "another-id",
                False,
            ),
        ],
    )
    def test_equal_to_another_task(
        self,
        original_id: str,
        another_id: str,
        is_equal: bool,  # noqa: FBT001
    ) -> None:
        # Arrange
        orig_entity = _DummyEntity(ident=original_id)
        another_entity = _DummyEntity(ident=another_id)

        # Act
        equality: bool = orig_entity == another_entity

        # Assert
        assert equality is is_equal

    def test_not_equal_on_another_entity_subtype(
        self,
    ) -> None:
        # Arrange
        orig_entity = _DummyEntity(ident="original_id")
        another_entity = _AnotherDummy(ident="original_id")

        # Act & Assert
        assert orig_entity != another_entity

    def test_not_equal_on_another_object(
        self,
    ) -> None:
        # Arrange
        orig_entity = _DummyEntity(ident="original_id")
        another_entity = _MyEntity(id="original_id")

        # Act & Assert
        assert orig_entity != another_entity


class TestEntityHash:
    def test_equal_entities_have_equal_hash(self) -> None:
        # Arrange
        first = _DummyEntity(ident="original_id")
        second = _DummyEntity(ident="original_id")

        # Act & Assert
        assert first == second
        assert hash(first) == hash(second)

    def test_hash_is_stable_between_calls(self) -> None:
        # Arrange
        entity = _DummyEntity(ident="original_id")

        # Act & Assert
        assert hash(entity) == hash(entity)


class TestEntityRepr:
    def test_repr_contains_type_name_and_id(self) -> None:
        # Arrange
        entity = _DummyEntity(ident="original_id")

        # Act & Assert
        assert repr(entity) == "_DummyEntity(id='original_id')"

    def test_repr_uses_subclass_name(self) -> None:
        # Arrange
        # pyrefly: ignore[bad-argument-type]
        entity = _AnotherDummy(ident=1)

        # Act & Assert
        assert repr(entity) == "_AnotherDummy(id=1)"
