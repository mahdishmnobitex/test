from dataclasses import dataclass
from datetime import datetime
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier


@dataclass
class CobankSettlement(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "corporate_banking_cobanksettlement"

    id: int
    provider: int
    provider_settlement_id: str
    source_iban: str
    fulfilled_amount: float
    status: int
    provider_created_at: datetime
    provider_updated_at: datetime
    created_at: datetime
    updated_at: datetime
    api_response: str
    withdraw_request_id: int
