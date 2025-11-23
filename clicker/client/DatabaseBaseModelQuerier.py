from dataclasses import dataclass, fields
from typing import Type, TypeVar, List, Self, get_args
from clicker.client.admin.AdminExplorerHandler import AdminExplorerHandler
from abc import ABC, abstractmethod
from decimal import Decimal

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

    def _convert_raw_results_to_typed(
        self: Type[T], raw_results: List[dict]
    ) -> List[T | Self]:

        converters = {
            int: int,
            float: float,
            str: str,
            Decimal: Decimal,
        }

        typed_results = []

        for r in raw_results:
            typed_record = {}

            for field in fields(self):
                raw_value = r.get(field.name)
                field_type = field.type

                # Extract types from Optional[T] or Union types
                args = get_args(field_type)
                if args:
                    # remove None from Union (Optional, etc.)
                    non_none_args = [a for a in args if a is not type(None)]
                    if len(non_none_args) == 1:
                        field_type = non_none_args[0]  # Optional[T] -> T

                # Determine final type(s)
                union_args = get_args(field_type) or (field_type,)

                # If missing just assign raw
                if raw_value is None:
                    typed_record[field.name] = None
                    continue

                # Try primitive converters
                converted = raw_value
                for t in union_args:
                    if t in converters:
                        try:
                            converted = converters[t](raw_value)
                        except (TypeError, ValueError):
                            pass
                        break
                    elif t == bool:
                        if raw_value in ("False", "false", "0"):
                            converted = False
                        elif raw_value in ("True", "True", "1"):
                            converted = True
                    else:
                        pass
                typed_record[field.name] = converted

            typed_results.append(typed_record)

        return [self(**r) for r in typed_results]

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
        print(query)
        results = AdminExplorerHandler().execute_sql_query(query)
        print(results)
        return self._convert_raw_results_to_typed(self, raw_results=results)

    def fetch_by_id(self, id: int) -> T | Self:
        return self.fetch(id=id)[0]
