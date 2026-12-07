from dataclasses import dataclass
from datetime import timedelta


@dataclass(slots=True, frozen=True)
class KworkConfig:
    login: str
    password: str

    category_ids: tuple[int, ...]

    refresh_projects_interval: timedelta
