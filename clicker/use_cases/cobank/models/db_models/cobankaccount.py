from dataclasses import dataclass
from typing import Optional
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier


@dataclass
class CobankAccount(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "corporate_banking_CoBankAccount"

    id: int
    provider_is_active: bool
    provider_bank_id: Optional[int]
    bank: Optional[int]
    iban: str
    account_number: str
    account_owner: str
    provider: str
    is_active: bool
    transfer_mode: Optional[str]
    account_tp: Optional[str]
    is_for_instant_withdraw: bool
    is_deleted: bool
