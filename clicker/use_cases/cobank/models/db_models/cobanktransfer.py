from dataclasses import dataclass
from datetime import datetime
from typing import Union, Dict, Any
from enum import Enum
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier


class CobankTransferStatus(Enum):
    NEW = 0
    SENT_TO_PROVIDER = 1
    PENDING = 2
    TRANSFERRED = 3
    FAILED = 4
    CANCELED = 5
    UNKNOWN = 6
    TRANSFER_REVERTED = 7
    FAILED_WRONG = 8
    REVERTED = 9
    FAILED_WRONG_RESOLVED = 10
    BANK_PROCESSING = 11 


class CobankTransferRecordType(Enum):
    ARCHIVE = 0
    PRIME = 1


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
    transfer_type: Union[CobankTransferStatus, int]
    status: int
    bank_reference_number: str
    bank: int
    provider_info: Dict[str, Any]
    parent_transfer_id: int
    record_type: Union[int, CobankTransferRecordType]
    refund_request_id: int
    settlement_id: int
    entity_type: int
    provider_created_at: datetime
    provider_updated_at: datetime
    updated_at: datetime
    provider: int
    fail_reason: str
