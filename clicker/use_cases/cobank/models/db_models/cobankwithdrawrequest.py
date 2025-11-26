from dataclasses import dataclass
from datetime import datetime
from typing import Union

from enum import IntEnum
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier
from clicker.use_cases.wallet.models.db_models.transaction import Transaction


class WithdrawStatus(IntEnum):
    NEW = 0
    REJECTED = 10
    SENT_TO_PROVIDER = 20
    DONE = 30
    PARTIALLY_DONE = 40
    CANCELED = 50
    FAILED = 60
    BANK_PROCESSING = 70


@dataclass
class CoBankWithdrawRequest(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "corporate_banking_CoBankWithdrawRequest"

    id: int
    amount: float
    status: Union[str, WithdrawStatus]
    created_at: datetime
    fee: float
    updated_at: datetime
    target_account_id: Union[int, "Account"]
    transaction_id: Union[str, "Transaction"]
    wallet_id: Union[int, "Wallet"]
    user_id: int
    uuid: str