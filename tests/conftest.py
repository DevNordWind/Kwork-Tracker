import pytest

from kworktracker.domain.port.clock import Clock
from kworktracker.domain.port.uuid_provider import UUIDProvider
from tests.const import FIXED_DATETIME, FIXED_UUID
from tests.stub import StubClock


@pytest.fixture
def fixed_clock() -> Clock:
    return StubClock(now=FIXED_DATETIME)


@pytest.fixture
def fixed_uuid() -> UUIDProvider:
    return lambda: FIXED_UUID
