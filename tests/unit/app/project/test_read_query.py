from uuid import UUID

import pytest

from kworktracker.app.common.exception import InvalidValueError
from kworktracker.app.kwork.query.read import (
    ReadKworkProjectQuery,
    ReadKworkProjectQueryError,
)
from kworktracker.domain.value_object.kwork import (
    KworkProjectExternalId,
    KworkProjectId,
)
from tests.const import FIXED_UUID


class TestReadKworkProjectQuery:
    def test_rejects_query_without_identifier(self) -> None:
        # Act & Assert
        with pytest.raises(ReadKworkProjectQueryError) as e:
            ReadKworkProjectQuery()

        assert isinstance(e.value, InvalidValueError)

    def test_rejects_query_with_both_identifiers(self) -> None:
        # Act & Assert
        with pytest.raises(ReadKworkProjectQueryError) as e:
            ReadKworkProjectQuery(external_id=1, id=FIXED_UUID)

        assert isinstance(e.value, InvalidValueError)

    def test_unwrap_returns_project_id_when_id_given(self) -> None:
        # Arrange
        query = ReadKworkProjectQuery(id=FIXED_UUID)

        # Act
        ident = query.unwrap()

        # Assert
        assert ident == KworkProjectId(FIXED_UUID)
        assert isinstance(ident, UUID)

    def test_unwrap_returns_external_id_when_external_id_given(self) -> None:
        # Arrange
        query = ReadKworkProjectQuery(external_id=1)

        # Act
        ident = query.unwrap()

        # Assert
        assert ident == KworkProjectExternalId(1)
        assert isinstance(ident, int)
