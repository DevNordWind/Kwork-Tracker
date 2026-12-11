import pytest

from kworktracker.domain.common.exception import DomainPermissionDeniedError
from kworktracker.domain.common.value_object import Actor, SystemActor
from kworktracker.domain.kwork.exception import KworkProjectPermissionDeniedError
from kworktracker.domain.kwork.policy import KworkProjectAccessPolicy
from kworktracker.domain.user.enums import UserRole
from tests.factory.common import UserActorFactory


class TestKworkProjectAccessPolicySync:
    @pytest.mark.parametrize(
        "forbidden_actor", [UserActorFactory.build(role=UserRole.STRANGER)]
    )
    def test_reject_forbidden_actor(self, forbidden_actor: Actor) -> None:
        # Act & Assert
        with pytest.raises(KworkProjectPermissionDeniedError) as e:
            KworkProjectAccessPolicy.ensure_can_sync(actor=forbidden_actor)

        assert e.value.action == "sync"
        assert isinstance(e.value, DomainPermissionDeniedError)

    @pytest.mark.parametrize(
        "allowed_actor",
        [UserActorFactory.build(role=UserRole.ADMIN), SystemActor("test_service")],
    )
    def test_allow_forbidden_actor(self, allowed_actor: Actor) -> None:
        # Act
        result = KworkProjectAccessPolicy.ensure_can_sync(actor=allowed_actor)

        # Assert
        assert result is None
