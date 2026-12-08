from polyfactory.factories import DataclassFactory

from kworktracker.domain.common.value_object import UserActor
from kworktracker.domain.user.enums import UserRole


class UserActorFactory(DataclassFactory[UserActor]):
    role = UserRole.ADMIN
