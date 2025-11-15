from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from clicker.use_cases.cobank.methods import Cobank


@dataclass
class CoBankWithdrawRequestModel:
    id: int
    amount: float
    status: str
    created_at: datetime
    fee: Optional[float] = None
    updated_at: Optional[datetime] = None
    settlement_id: Optional[int] = None
    target_account_id: Optional[int] = None
    transaction_id: Optional[str] = None
    wallet_id: Optional[int] = None


def fetch_cobank_withdraw_request(request_id: int) -> CoBankWithdrawRequestModel:
    """
    Fetch a CoBankWithdrawRequestModel by its ID.
    """
    cobank = Cobank()

    query = f"""
        SELECT
            id,
            amount,
            status,
            created_at,
            fee,
            updated_at,
            settlement_id,
            target_account_id,
            transaction_id,
            wallet_id
        FROM corporate_banking_CoBankWithdrawRequest
        WHERE id = {request_id}
        LIMIT 1
    """

    result = cobank.api.execute_sql_query(query)[0]
    return CoBankWithdrawRequestModel(**result)
