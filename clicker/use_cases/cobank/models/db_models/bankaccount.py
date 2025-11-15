from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Any, Dict
from clicker.use_cases.cobank.methods import Cobank


@dataclass
class BankAccountModel:
    id: int
    account_number: str
    shaba_number: str
    owner_name: str
    bank_name: str
    confirmed: bool
    user_id: int
    created_at: datetime
    status: int
    considerations: Optional[str] = None
    api_verification: Optional[Dict[str, Any]] = field(default_factory=dict)
    kv_data: Optional[Any] = None
    bank_id: Optional[int] = None
    is_deleted: bool = False
    is_temporary: bool = False
    is_from_bank_card: bool = False


def fetch_cobank_bankaccount(bank_account_id: int) -> BankAccountModel:
    """
    Fetch a BankAccountModel from the CoBank system by ID.
    """
    cobank = Cobank()

    query = f"""
        SELECT
            id,
            account_number,
            shaba_number,
            owner_name,
            bank_name,
            confirmed,
            user_id,
            created_at,
            status,
            considerations,
            api_verification,
            kv_data,
            bank_id,
            is_deleted,
            is_temporary,
            is_from_bank_card
        FROM accounts_bankaccount
        WHERE id = {bank_account_id}
        LIMIT 1
    """

    result = cobank.api.execute_sql_query(query)[0]
    return BankAccountModel(**result)
