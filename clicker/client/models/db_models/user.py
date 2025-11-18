from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    id: int
    username: str
    email: str
    mobile: str
    national_code: str
    user_type: str
    uid: str
