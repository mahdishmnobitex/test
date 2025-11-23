from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime
from typing import Union
from enum import Enum
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier

class StatementType(Enum):
    DEPOSIT = 1
    WITHDRAW = 2
    UNKNOWN = 3.0


class StatementStatus(Enum):
    NEW = 1
    VALIDATED = 2
    EXECUTED = 3
    REJECTED = 4
    PENDING_ADMIN = 5
    REFUNDED = 6


class BankTransactionType(Enum):
    A2A = 1
    C2C = 2
    C2A = 3
    POL = 4
    PAYA = 5
    SATNA = 6
    CASH = 7
    CORRECTIVE = 8
    OTHER = 9


class RejectionReason(Enum):
    INELIGIBLE_USER = 1
    SOURCE_ACCOUNT_NOT_FOUND = 2
    SHARED_SOURCE_ACCOUNT = 3
    OTHER = 4
    USER_NOT_FOUND = 5
    UNACCEPTABLE_AMOUNT = 6
    NO_FEATURE_FLAG = 7
    EMPTY_SOURCE_ACCOUNT = 8
    REPEATED_REFERENCE_CODE = 9
    OLD_TRANSACTION = 10
    CONSIDERED_IN_BALANCE = 11
    UNPROVEN_EFFECT_ON_BALANCE = 12
    UNCONSIDERED_IN_BALANCE = 13
    DISCLAIMER_NOT_SHOWN = 14
    DISCLAIMER_NOT_VIEWED = 15
    DISCLAIMER_NOT_ACCEPTED = 16
    DISCLAIMER_REJECTED = 17
    DISCLAIMER_NOT_FOUND = 18


@dataclass
class CobankStatement(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "corporate_banking_cobankstatement"

    id: int
    amount: Decimal
    tp: Union[StatementType, int]
    tracing_number: str
    transaction_datetime: datetime
    payment_id: str
    source_account: str
    status: Union[StatementStatus, int]
    rejection_reason: Union[RejectionReason, int]
    created_at: datetime
    provider_statement_id: str
    destination_account_id: str
    description: str
    source_iban: str
    source_card: str
    provider_created_at: datetime
    bank_transaction_tp: Union[BankTransactionType, int]
    destination_account_id: str
