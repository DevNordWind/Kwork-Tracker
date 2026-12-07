from .kwork import map_project
from .user import map_user


def map_all() -> None:
    map_user()
    map_project()
