from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier
from clicker.use_cases.cobank.models.models import (
    StatementType,
    StatementStatus,
    RejectionReason,
    BankTransactionType,
)
from clicker.use_cases.cobank.models.db_models.cobanktransfer import CobankTransfer


@dataclass
class CoBankTransferDiff(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "corporate_banking_cobanktransferdiff"

    transfer: CobankTransfer
    resolver: int
    is_resolved: bool
    created_at: datetime
    log: str
