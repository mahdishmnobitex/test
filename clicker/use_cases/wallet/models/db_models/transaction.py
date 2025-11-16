from decimal import Decimal
from dataclasses import dataclass
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier


@dataclass
class Transaction(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "wallet_transaction"

    id: int
    tp: int
    amount: Decimal
    created_at: str
    description: str
    wallet_id: int
    ref_id: int
    ref_module: int
    balance: Decimal
    service: str
