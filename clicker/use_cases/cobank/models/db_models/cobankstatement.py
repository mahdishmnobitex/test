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


@dataclass
class CobankStatement(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "corporate_banking_cobankstatement"

    id: int
    amount: Decimal
    tp: StatementType 
    tracing_number: str
    bank_transaction_tp: BankTransactionType
    transaction_datetime: datetime
    payment_id: str
    source_account: str
    source_iban: str
    source_card: str
    destination_account: str
    provider_statement_id: str
    description: str

    status: StatementStatus
    rejection_reason: RejectionReason
    provider_created_at: datetime
    created_at: datetime
