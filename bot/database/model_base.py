from pydantic import BaseModel
import logging
from typing import Any

class UserBase(BaseModel):
    user_id: int
    username: str | None

