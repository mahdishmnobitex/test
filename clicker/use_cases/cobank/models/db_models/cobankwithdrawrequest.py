from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier


@dataclass
class CoBankWithdrawRequestModel(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "corporate_banking_CoBankWithdrawRequest"

    id: int
    amount: float
    status: str
    created_at: datetime
    fee: Optional[float]
    updated_at: Optional[datetime]
    settlement_id: Optional[int]
    target_account_id: Optional[int]
    transaction_id: Optional[str]
    wallet_id: Optional[int]
