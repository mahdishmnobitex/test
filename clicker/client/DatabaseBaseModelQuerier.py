from dataclasses import dataclass, fields
from typing import Type, TypeVar, List, Self
from clicker.client.ExplorerHandler import ExplorerHandler 
from abc import ABC, abstractmethod


T = TypeVar("T", bound="DatabaseBaseModelQuerier")


@dataclass
class DatabaseBaseModelQuerier(ABC):
    """
    Base class for dataclasses that can generate SQL queries
    and fetch records dynamically based on provided filters.
    """

    def __init__(self, **kwargs):
        for f in fields(self):
            setattr(self, f.name, kwargs.get(f.name))

    @property
    @abstractmethod
    def table_name(self):
        """Return the table name, usually prefix + self.__name__.lower()"""
        pass

    @classmethod
    def fetch(self: Type[T], limit: int = 100, **filters) -> List[T | Self]:
        all_field_names = {f.name for f in fields(self)}
        conditions = []

        for key, value in filters.items():
            if key not in all_field_names:
                raise ValueError(f"Field '{key}' is not defined in {self.__name__}")
            value_str = f"'{value}'" if isinstance(value, str) else str(value)
            conditions.append(f"{key} = {value_str}")

        where_clause = " AND ".join(conditions) if conditions else "1=1"
        all_fields = ", ".join(f.name for f in fields(self))

        query = f"""
        SELECT {all_fields}
        FROM {self().table_name}
        WHERE {where_clause}
        LIMIT {limit}
        """.strip()

        results = ExplorerHandler().execute_sql_query(query)
        return [self(**r) for r in results]

    def fetch_by_id(self, id: int) -> T | Self:
        return self.fetch(id=id)[0]
