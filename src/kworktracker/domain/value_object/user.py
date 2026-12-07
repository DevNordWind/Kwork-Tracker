from typing import NewType
from uuid import UUID

UserId = NewType("UserId", UUID)
TelegramId = NewType("TelegramId", int)
