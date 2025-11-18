from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier
from clicker.use_cases.cobank.models.models import (
    StatementType,
    StatementStatus,
    RejectionReason,
    BankTransactionType,RefundStatus
)
from clicker.use_cases.cobank.models.db_models.cobankstatement import CobankStatement


@dataclass
class CoBankRefund(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "corporate_banking_cobankrefund"

    id: int
    statement: CobankStatement
    status: RefundStatus
    retry: int
    inquiry_retry: int
    provider_response: str
    provider_refund_id: str
    updated_at: datetime
    created_at: datetime
    provider_created_at: datetime
    provider_updated_at: datetime
