from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Any, Dict
from clicker.use_cases.cobank.methods import Cobank


@dataclass
class CobankTransfer:
    id: int
    amount: float
    source_account_iban: str
    reference_number: str
    track_id: str
    destination_iban: str
    destination_account_number: str
    pay_id: str
    created_at: datetime
    transfer_type: int
    status: int
    bank_reference_number: Optional[str]
    bank: Optional[int]
    provider_info: Optional[Dict[str, Any]] = None
    parent_transfer_id: Optional[int] = None
    record_type: int = 0
    refund_request_id: Optional[int] = None
    settlement_id: Optional[int] = None
    entity_type: Optional[int] = None
    provider_created_at: Optional[datetime] = None
    provider_updated_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    provider: Optional[int] = None
    fail_reason: Optional[str] = None


def fetch_cobank_transfer(transfer_id: int) -> CobankTransfer:
    """
    Fetch a CobankTransfer by ID.
    """
    cobank = Cobank()

    query = f"""
        SELECT
            id,
            amount,
            source_account_iban,
            reference_number,
            track_id,
            destination_iban,
            destination_account_number,
            pay_id,
            created_at,
            transfer_type,
            status,
            bank_reference_number,
            bank,
            provider_info,
            parent_transfer_id,
            record_type,
            refund_request_id,
            settlement_id,
            entity_type,
            provider_created_at,
            provider_updated_at,
            updated_at,
            provider,
            fail_reason
        FROM corporate_banking_CoBankTransfer
        WHERE id = {transfer_id}
        LIMIT 1
    """

    result = cobank.api.execute_sql_query(query)[0]
    return CobankTransfer(**result)
