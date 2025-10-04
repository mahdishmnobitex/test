from enum import Enum
from dataclasses import dataclass, field, fields
from datetime import datetime, timedelta
from typing import Optional
from clicker.use_cases.direct_debit.wiremock_manager.models import PaymanBankCode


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

    @staticmethod
    def map_with_payman_status(status) -> DirectDebitPaymanStatus:
        if status == PaymanCreationCallbackStatus.CREATED.value:
            return DirectDebitPaymanStatus.ACTIVE.value
        elif status == PaymanCreationCallbackStatus.CANCELLED.value:
            return DirectDebitPaymanStatus.FAILED.value
        elif status == PaymanCreationCallbackStatus.INTERNAL_ERROR.value:
            return DirectDebitPaymanStatus.FAILED.value


@dataclass
class Bank:
    id: int
    bankName: str = None  # PaymanBankCode FA
    bankID: PaymanBankCode = None
    isActive: bool = True
    dailyMaxTransactionAmount: Optional[str] = None
    dailyMaxTransactionCount: Optional[int] = None
    maxTransactionAmount: Optional[str] = None


@dataclass
class Contract:
    id: int = None
    status: DirectDebitPaymanStatus = None  # Nobitex party status
    callback_creation_status: PaymanCreationCallbackStatus = None  # Third party status
    callback_creation_location: str = None  # Third party URL
    callback_creation_url: str = None  # Nobitex callback URL
    createdAt: datetime = None
    contractCode: str = None
    trace_id: str = None
    contract_payman_id: str = None
    startedAt: datetime = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    )
    expiresAt: datetime = field(
        default_factory=lambda: (datetime.now().date() + timedelta(days=90)).strftime(
            "%Y-%m-%d"
        )
    )
    dailyMaxTransactionCount: int = None
    dailyMaxTransactionAmount: str = None
    maxTransactionAmount: str = None
    bank: Bank = None
    todayTransactionCount: int = None
    todayTransactionAmount: str = None

    @staticmethod
    def assert_contract_creation(
        contract: "Contract", expected_contract: "Contract", check_nulls: bool = False,fields_to_skip: set= {}
    ) -> bool:
        skip_fields = {
            "callback_creation_status",
            "callback_creation_location",
            "callback_creation_url",
            "trace_id",
            "contract_payman_id",
            "startedAt",
            "expiresAt",
        }
        skip_fields.update(fields_to_skip)

        for field_info in fields(expected_contract):
            field_name = field_info.name
            # Skip callback fields
            if field_name in skip_fields:
                continue

            expected_value = getattr(expected_contract, field_name)
            actual_value = getattr(contract, field_name)

            # Skip check if expected is None and check_nulls is False
            if not check_nulls and expected_value is None:
                continue
            assert actual_value == expected_value, (
                f"Mismatch in field '{field_name}': "
                f"expected={expected_value}, actual={actual_value}"
            )
        return True

    def contract_from_dict(data: dict) -> "Contract":
        datetime_fields = {"createdAt", "startedAt", "expiresAt"}
        parsed_data = {}
        for key, value in data.items():
            if key in datetime_fields and value is not None:
                parsed_data[key] = datetime.fromisoformat(value.replace("Z", "+00:00"))
            elif key == "bank" and value is not None:
                parsed_data[key] = Bank(**value)
            else:
                parsed_data[key] = value

        return Contract(**parsed_data)
