from dataclasses import dataclass
from enum import Enum



class AdminCRUDActionMode(Enum):
    CREATE = "CREATE"
    DELETE = "DELETE"
    UPDATE = "UPDATE"


@dataclass
class UserRecord:
    id: int
    username: str
    email: str
    mobile: str
    national_code: str
    user_type: str
    uid: str
