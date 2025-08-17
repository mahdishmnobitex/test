from enum import Enum


class DirectDebitPaymanStatus(Enum):
    CREATED = "Created"
    INITIALIZING = "Initializing"
    ACTIVE = "Active"
    WAITING_FOR_CONFIRM = "Waiting_for_confirm"
    CANCELLED = "Cancelled"
    EXPIRED = "Expired"
    FAILED = "Failed"
    DEACTIVE = "Deactive"
    WAITING_FOR_UPDATE = "Waiting_for_update"
    REPLACED = "Replaced"


class DirectDebitPaymanChangeStatus(Enum):
    ACTIVE = "active"
    DEACTIVE = "deactive"
    CANCELLED = "cancelled"

    @staticmethod
    def map_with_payman_status(status) -> DirectDebitPaymanStatus:
        if status == DirectDebitPaymanChangeStatus.ACTIVE.value:
            return DirectDebitPaymanStatus.ACTIVE.value
        elif status == DirectDebitPaymanChangeStatus.DEACTIVE.value:
            return DirectDebitPaymanStatus.DEACTIVE.value
        elif status == DirectDebitPaymanChangeStatus.CANCELLED.value:
            return DirectDebitPaymanStatus.CANCELLED.value
        pass


class PaymanCreationCallbackStatus(Enum):
    CREATED = "Created"
    CANCELLED = "Cancelled"
    INTERNAL_ERROR = "InternalError"
    TIMEOUT = "Timeout"
