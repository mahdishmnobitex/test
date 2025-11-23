from dataclasses import dataclass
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
    provider_bank_id: int
    bank: int
    iban: str
    account_number: str
    account_owner: str
    provider: str
    is_active: bool
    transfer_mode: str
    account_tp: str
    is_for_instant_withdraw: bool
    is_deleted: bool
