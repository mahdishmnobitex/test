from dataclasses import dataclass
from typing import Union
from datetime import datetime
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier
from clicker.use_cases.cobank.models.db_models.cobanktransfer import CobankTransfer


@dataclass
class CoBankTransferDiff(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "corporate_banking_cobanktransferdiff"

    id: int
    transfer_id: Union[CobankTransfer, int]
    resolver_id: int
    is_resolved: bool
    created_at: datetime
    log: str
