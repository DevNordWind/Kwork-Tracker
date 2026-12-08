import pytest

from kworktracker.app.common.port import DatabaseSession
from kworktracker.app.kwork.dto import KworkProjectDTO
from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.app.kwork.query.read import (
    ReadKworkProject,
    ReadKworkProjectQuery,
)
from kworktracker.domain.kwork.exception import KworkProjectNotFoundError
from tests.factory.kwork import KworkProjectFactory


@pytest.mark.asyncio
class TestReadKworkProject:
    async def test_raises_not_found(
        self,
        read_kwork: ReadKworkProject,
    ) -> None:
        with pytest.raises(KworkProjectNotFoundError) as e:
            await read_kwork(ReadKworkProjectQuery(external_id=123))

        assert e.value.ident == "123"
        assert e.value.entity_kind == "KworkProject"

    async def test_read_by_both_identifiers(
        self,
        read_kwork: ReadKworkProject,
        project_repo: KworkProjectRepo,
        session: DatabaseSession,
    ) -> None:
        # Arrange
        project = KworkProjectFactory.build()
        project_id, external_id = project.id, project.external_id
        expected: KworkProjectDTO = {
            "id": project.id,
            "external_id": project.external_id,
            "snapshot": {
                "name": project.snapshot.name,
                "description": project.snapshot.description,
                "link": project.snapshot.link,
                "offers": project.snapshot.offers,
                "desired_budget": project.snapshot.desired_budget,
                "permissible_budget": project.snapshot.permissible_budget,
                "created_at": project.snapshot.created_at.value,
                "hiring_percentage": project.snapshot.hiring_percentage,
            },
            "created_at": project.created_at.value,
            "refreshed_at": project.refreshed_at.value
            if project.refreshed_at
            else None,
        }
        await project_repo.add(project)
        await session.commit()

        # Act
        by_project_id = await read_kwork(ReadKworkProjectQuery(id=project_id))
        by_external_id = await read_kwork(
            ReadKworkProjectQuery(external_id=external_id)
        )

        # Assert
        assert by_project_id == expected
        assert by_external_id == expected
        assert by_project_id == by_external_id
