from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Union
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier


class SettlementStatus(Enum):
    NEW = 0
    BANK_PROCESSING = 10
    PARTIALLY_DONE = 20
    DONE = 30
    FAILED = 40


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
    status: Union[int, SettlementStatus]
    provider_created_at: datetime
    provider_updated_at: datetime
    created_at: datetime
    updated_at: datetime
    api_response: str
    withdraw_request_id: int
