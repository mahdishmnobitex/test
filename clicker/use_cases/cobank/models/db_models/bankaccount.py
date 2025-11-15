from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Any, Dict
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier


@dataclass
class BankAccount(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "accounts_bankaccount"

    id: int
    account_number: str
    shaba_number: str
    owner_name: str
    bank_name: str
    confirmed: bool
    user_id: int
    created_at: datetime
    status: int
    considerations: Optional[str]
    api_verification: Optional[Dict[str, Any]]
    kv_data: Optional[Any]
    bank_id: Optional[int]
    is_deleted: bool
    is_temporary: bool
    is_from_bank_card: bool
