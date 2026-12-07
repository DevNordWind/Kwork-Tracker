from collections.abc import Hashable


class Entity[IdentT: Hashable]:
    def __init__(self, ident: IdentT) -> None:
        self._id: IdentT = ident

    @property
    def id(self) -> IdentT:
        return self._id

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Entity) or type(self) is not type(other):
            return NotImplemented

        return self.id == other.id

    def __hash__(self) -> int:
        return hash((type(self), self.id))

    def __repr__(self) -> str:
        return f"{type(self).__name__}(id={self.id!r})"
