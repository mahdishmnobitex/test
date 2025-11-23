from dataclasses import dataclass
from datetime import datetime
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier
from clicker.use_cases.cobank.models.db_models.cobankstatement import CobankStatement
from typing import Union, List
from enum import IntEnum

class RefundStatus(IntEnum):
    NEW = 1
    INVALID = 2
    SENT_TO_PROVIDER = 3
    PENDING = 4
    COMPLETED = 5
    UNKNOWN = 6
    PARTIAL_DONE = 7
    MAX_INQUIRY_EXCEEDED = 8
    SHOULD_PROCESS_MANUALLY = 9
    COMPLETED_MANUALLY = 10


@dataclass
class CoBankRefund(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "corporate_banking_cobankrefund"

    id: int
    statement_id: Union[int, "CobankStatement"]
    status: Union[int, "RefundStatus"]
    retry: int
    inquiry_retry: int
    provider_refund_id: str
    updated_at: datetime
    created_at: datetime
    provider_created_at: datetime
    provider_updated_at: datetime
