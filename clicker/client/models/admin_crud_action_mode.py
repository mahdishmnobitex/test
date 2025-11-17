from dataclasses import dataclass
from enum import Enum


class AdminCRUDActionMode(Enum):
    CREATE = "CREATE"
    DELETE = "DELETE"
    UPDATE = "UPDATE"
