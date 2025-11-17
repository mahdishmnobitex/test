from dataclasses import dataclass


@dataclass
class Settings:
    id: int
    key: str
    value: str
