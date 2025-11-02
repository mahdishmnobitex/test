from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime
from enum import Enum


class CobankTransferRecordStatus(Enum):
    NEW = "New"
    SENT_TO_PROVIDER = "Sent to provider"
    PENDING = "Pending"
    TRANSFERRED = "Transferred"
    FAILED = "Failed"
    CANCELED = "Canceled"
    UNKNOWN = "Unknown"
    TRANSFER_REVERTED = "Transfer reverted"
    FAILED_WRONG = "Failed wrong"
    REVERTED = "Reverted"
    FAILED_WRONG_RESOLVED = "Failed wrong resolved"


class CobankWithdrawRequestStatus(Enum):
    NEW = "New"
    REJECTED = "Rejected"
    SENT_TO_PROVIDER = "Sent to provider"
    DONE = "Done"
    PARTIALLY_DONE = "Partially done"
    CANCELED = "Canceled"
    FAILED = "Failed"
    BANK_PROCESSING = "Bank processing"


@dataclass
class CobankWithdrawRequestBody:
    destinationBankAccountId: int  # شناسه حساب‌بانکی کاربر
    amount: str  # monetary value as string


@dataclass
class CobankWithdrawRecordResponse:
    amount: str  # monetary value as string
    bankReferenceNumber: str
    status: CobankTransferRecordStatus
    providerUpdatedAt: datetime


@dataclass
class CobankWithdrawResponse:
    id: str  # The IRR withdrawal request ID, which is a string starting with 'W' or 'CW' followed by a number.
    # 'W' is used for withdrawal requests in the old flow, and 'CW' is used for withdrawal requests in the CoBank flow.
    createdAt: datetime
    status: CobankWithdrawRequestStatus
    amount: str  # monetary
    fulfilledAmount: str  # monetary
    bankAccountId: int
    records: Optional[List[CobankWithdrawRecordResponse]] = None


from enum import Enum


class CobankWithdrawErrorCode(Enum):
    UNACCEPTED_DISCLAIMER_ERROR = (
        "UnAcceptedDisclaimerError"  # کاربر دیسکلایمر کیف‌پول اسپات را تایید نکرده.
    )
    FEATURE_UNAVAILABLE = "FeatureUnavailable"  # کاربر هیچ‌کدا از فیچرفلگ‌های مربوط به این اندپوینت را ندارد.
    PARSE_ERROR = "ParseError"  # ورودی مشکل داره
    BANK_ACCOUNT_NOT_FOUND = "BankAccountNotFound"  # حساب‌بانکی پیدا نشد.
    TOO_MANY_REQUESTS = "TooManyRequests"  # تعداد درخواست‌ها بیش از حد مجاز است.
    WITHDRAW_UNAVAILABLE = "WithdrawUnavailable"  # برداشت کاربر محدود شده است.
    WITHDRAW_AMOUNT_LIMITATION = "WithdrawAmountLimitation"  # کاربر درخواست برداشت بیش‌ از سقف قابل برداشت را دارد.
    INSUFFICIENT_BALANCE = "InsufficientBalance"  # موجودی کاربر برای برداشت کافی نیست.
    AMOUNT_TOO_LOW = "AmountTooLow"  # مبلغ درخواستی کاربر از حداقل مبلغ کمتر است.
    INSUFFICIENT_BALANCE_OR_INACTIVE_WALLET = (
        "InsufficientBalanceOrInactiveWallet"  # کیف پول کاربر غیرفعال است.
    )
    WITHDRAW_LIMIT_REACHED = (
        "WithdrawLimitReached"  # محدودیت روی تعداد درخواست روزانه در فلوی قدیمی.
    )
    AMOUNT_TOO_HIGH = "AmountTooHigh"  # محدودیت سقف برداشت در فلوی قدیمی.
    SHABA_WITHDRAW_CANNOT_PROCEED = "ShabaWithdrawCannotProceed"  # محدودیت ۲۰۰ میلیون تومان برداشت روی هر شبا در فلوی قدیمی.


@dataclass
class CobankWithdrawPaginatedError:
    status: str = "failed"
    code: CobankWithdrawErrorCode = ""
    message: str = ""



class WithdrawRequestStatus(Enum):
    new = "New"
    verified = "Verified"
    accepted = "Accepted"
    sent = "Sent"
    done = "Done"
    rejected = "Rejected"
    processing = "Processing"
    canceled = "Canceled"
    waiting = "Waiting"
    manual_accepted = "Manual Accepted"


@dataclass
class UserWithdrawRequestHistory:
    id: int
    createdAt: datetime
    status: str
    amount: str
    currency: str
    address: str
    tag: Optional[str]
    wallet_id: int
    blockchain_url: str
    is_cancelable: bool
    network: str
    invoice: Optional[str]
