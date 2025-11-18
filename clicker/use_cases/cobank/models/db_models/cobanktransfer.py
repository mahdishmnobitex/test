from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Any, Dict
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier
from clicker.use_cases.cobank.models.db_models.cobankrefund import CoBankRefund
from clicker.use_cases.cobank.models.db_models.cobanksettlement import CobankSettlement


@dataclass
class CobankTransfer(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "corporate_banking_CoBankTransfer"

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
    provider_info: Optional[Dict[str, Any]]
    parent_transfer_id: Optional[int]
    record_type: int
    refund_request_id: CoBankRefund
    settlement_id: CobankSettlement
    entity_type: Optional[int]
    provider_created_at: Optional[datetime]
    provider_updated_at: Optional[datetime]
    updated_at: Optional[datetime]
    provider: Optional[int]
    fail_reason: Optional[str]
