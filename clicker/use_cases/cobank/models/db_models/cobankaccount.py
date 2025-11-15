from dataclasses import dataclass
from typing import Optional
from clicker.use_cases.cobank.methods import Cobank


@dataclass
class CobankAccount:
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


def fetch_cobank_account(account_id: int) -> CobankAccount:
    """
    Fetch a CobankAccount entry by ID.
    """

    cobank = Cobank()

    query = f"""
        SELECT
            id,
            provider_is_active,
            provider_bank_id,
            bank,
            iban,
            account_number,
            account_owner,
            provider,
            is_active,
            transfer_mode,
            account_tp,
            is_for_instant_withdraw,
            is_deleted
        FROM corporate_banking_CoBankAccount
        WHERE id = {account_id}
        LIMIT 1
    """

    result = cobank.api.execute_sql_query(query)[0]
    return CobankAccount(**result)
