from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime
from enum import Enum


class CobankCronCodeNames(Enum):
    RefreshTokenCron = ""
    GetStatementsCron = ""
    GetDailyStatementsCron = ""
    GetAccountsCron = ""
    SettleDepositsCron = ""
    SettlePendingDepositsAutomaticallyCron = ""
    GetCardsCron = ""
    RefundRequestsHandlerCron = "send_refund_requests"
    RefundInquiryRequestsHandlerCron = "inquiry_refund_requests"
    RefreshJibitTokenCron = ""
    CobakTransferDiffCron = ""
    SettleWithdrawRequestsCron = ""
    UpdateSettlementsCron = ""


class CobankSettingCode(Enum):
    COBANK_CHECK_FEATURE_FLAG = "cobank_check_feature_flag"
    COBANK_CARD_CHECK_FEATURE_FLAG = "cobank_card_check_feature_flag"
    COBANK_QA_TEST_SERVER = "cobank_qa_test_server"
    COBANK_TOMAN_ACCESS_TOKEN = "cobank_toman_access_token"
    COBANK_TOMAN_REFRESH_TOKEN = "cobank_toman_refresh_token"
    COBANK_SETTLE_WITH_BANK_CARD = "cobank_settle_with_bank_card"
    COBANK_DEPOSIT_THRESHOLD = "cobank_deposit_threshold"
    COBANK_DEPOSIT_COUNT = "cobank_deposit_count"
    SHETAB_DEPOSIT_AMOUNT_THRESHOLD_FOR_COBANK = (
        "shetab_deposit_amount_threshold_for_cobank"
    )
    COBANK_AMOUNT_LAST_DAY = "cobank_amount_last_day"
    COBANK_COUNT_REGISTRATION = "cobank_count_registration"
    COBANK_ENABLE_REGISTRATION = "cobank_enable_registration"
    COBANK_JIBIT_ACCESS_TOKEN = "cobank_jibit_access_token"
    COBANK_JIBIT_REFRESH_TOKEN = "cobank_jibit_refresh_token"
    COBANK_DEPOSIT_COUNT_LEVEL_ONE = "cobank_deposit_count_level_one"
    SHETAB_DEPOSIT_AMOUNT_THRESHOLD_FOR_COBANK_LEVEL_ONE = (
        "shetab_deposit_amount_threshold_for_cobank_level_one"
    )
    COBANK_AMOUNT_LAST_DAY_LEVEL_ONE = "cobank_amount_last_day_level_one"
    COBANK_COUNT_REGISTRATION_LEVEL_ONE = "cobank_count_registration_level_one"
    COBANK_ENABLE_REGISTRATION_LEVEL_ONE = "cobank_enable_registration_level_one"
    COBANK_MAX_REFUND_INQUIRY_RETRIES = "cobank_max_refund_inquiry_retries"
    COBANK_WITHDRAW_BANKS = "cobank_withdraw_banks"
    COBANK_DEPOSIT_FEE = "cobank_deposit_fee"
    COBANK_WITHDRAW_CHECK_FEATURE_FLAG = "cobank_withdraw_check_feature_flag"
    COBANK_WITHDRAW_ENABLED = "cobank_withdraw_enabled"
    COBANK_WITHDRAW_LIMITS = "cobank_withdraw_limits"
    COBANK_WITHDRAW_FEE = "cobank_withdraw_fee"


class WithdrawSettingCode(Enum):
    MAX_VERIFIED_WITHDRAWAL_REQUEST = "max_verified_withdrawal_request"
    MAX_NEW_WITHDRAWAL_REQUEST = "max_new_withdrawal_request"


class BankID(Enum):
    CENTRALBANK = (10, "centralbank", "بانک‌مرکزی")
    SANATOMADAN = (11, "sanatomadan", "صنعت‌و‌معدن")
    MELLAT = (12, "mellat", "ملت")
    REFAH = (13, "refah", "رفاه")
    MASKAN = (14, "maskan", "مسکن")
    SEPAH = (15, "sepah", "سپه")
    KESHAVARZI = (16, "keshavarzi", "کشاورزی")
    MELLI = (17, "melli", "ملی")
    TEJARAT = (18, "tejarat", "تجارت")
    SADERAT = (19, "saderat", "صادرات")
    TOSEESADERAT = (20, "toseesaderat", "توسعه‌صادرات")
    POSTBANK = (21, "postbank", "پست‌بانک")
    TOSEETAAVON = (22, "toseetaavon", "توسعه‌تعاون")
    TOSEE = (51, "tosee", "موسسه‌اعتباری‌توسعه")
    GHAVAMIN = (52, "ghavamin", "قوامین")
    KARAFARIN = (53, "karafarin", "کار‌آفرین")
    PARSIAN = (54, "parsian", "پارسیان")
    EGHTESADENOVIN = (55, "eghtesadenovin", "اقتصاد‌نوین")
    SAMAN = (56, "saman", "سامان")
    PASARGAD = (57, "pasargad", "پاسارگاد")
    SARMAYEH = (58, "sarmayeh", "سرمایه")
    SINA = (59, "sina", "سینا")
    MEHREIRAN = (60, "mehreiran", "مهر‌ایران")
    SHAHR = (61, "shahr", "شهر")
    AYANDEH = (62, "ayandeh", "آینده")
    ANSAR = (63, "ansar", "انصار")
    GARDESHgARI = (64, "gardeshgari", "گردشگری")
    HEKMATEIRANINAN = (65, "hekmateiraninan", "حکمت‌ایرانیان")
    DEY = (66, "dey", "دی")
    IRANZAMIN = (69, "iranzamin", "ایران‌زمین")
    RESALAT = (70, "resalat", "رسالت")
    KOWSAR = (73, "kowsar", "کوثر")
    MELAL = (75, "melal", "موسسه‌ملل")
    KHAVARMIANE = (78, "khavarmiane", "خاورمیانه")
    MEHREEGHTESAD = (79, "mehreeghtesad", "مهراقتصاد")
    NOOR = (80, "noor", "موسسه‌نور")
    IRANVENEZUELA = (95, "iranvenezuela", "ایران ونزوئلا")
    PAYIR = (997, "payir", "پی")
    JIBIT = (998, "jibit", "جیبیت")
    VANDAR = (999, "vandar", "وندار")

    @property
    def id(self):
        return self.value[0]

    @property
    def fa_name(self):
        return self.value[1]


@dataclass
class CobankWithdrawLimitsValues:
    min_amount: str = str(150_000)
    max_amount: str = str(1_000_000_000)
    should_check_max_amount: bool = True


@dataclass
class CobankWithdrawFeeValues:
    rate: str = str(0.0002)
    min: str = str(20_000)
    max: str = str(400_000)
    chunk_size: str = str(2_000_000_000)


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
