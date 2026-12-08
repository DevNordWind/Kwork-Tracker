from datetime import datetime

from kworktracker.domain.common.exception import ValueObjectError


class NaiveDatetimeError(ValueObjectError):
    def __init__(self, value: datetime) -> None:
        self.value = value
        super().__init__(f"NaiveDatetimeError: value='{value.isoformat()}'")

    def __reduce__(self) -> tuple[type[NaiveDatetimeError], tuple[datetime]]:
        return type(self), (self.value,)
