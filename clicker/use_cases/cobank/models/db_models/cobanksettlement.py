from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Any, Dict
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier


@dataclass
class CobankSettlement(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "corporate_banking_cobanksettlement"

    id: int
    provider: Optional[int]
    provider_settlement_id: Optional[str]
    source_iban: Optional[str]
    fulfilled_amount: Optional[float]
    status: Optional[int]
    provider_created_at: Optional[datetime]
    provider_updated_at: Optional[datetime]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    api_response: Optional[Dict[str, Any]]
