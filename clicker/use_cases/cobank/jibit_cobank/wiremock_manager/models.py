from enum import Enum
from typing import List, Optional, Generic, TypeVar, Dict, Any
from dataclasses import dataclass, field, is_dataclass
from datetime import datetime, timezone
from uuid import uuid4
import random
from dataclasses import dataclass, field, asdict


class BankEnum(Enum):
    MARKAZI = "MARKAZI"
    SANAT_VA_MADAN = "SANAT_VA_MADAN"
    MELLAT = "MELLAT"
    REFAH = "REFAH"
    MASKAN = "MASKAN"
    SEPAH = "SEPAH"
    KESHAVARZI = "KESHAVARZI"
    MELI = "MELI"
    TEJARAT = "TEJARAT"
    SADERAT = "SADERAT"
    TOSEAH_SADERAT = "TOSEAH_SADERAT"
    POST = "POST"
    TOSEAH_TAAVON = "TOSEAH_TAAVON"
    TOSEAH = "TOSEAH"
    GHAVAMIN = "GHAVAMIN"
    KARAFARIN = "KARAFARIN"
    PARSIAN = "PARSIAN"
    EGHTESADE_NOVIN = "EGHTESADE_NOVIN"
    SAMAN = "SAMAN"
    PASARGAD = "PASARGAD"
    SARMAIEH = "SARMAIEH"
    SINA = "SINA"
    MEHR_IRANIAN = "MEHR_IRANIAN"
    SHAHR = "SHAHR"
    AYANDEH = "AYANDEH"
    ANSAR = "ANSAR"
    GARDESHGARI = "GARDESHGARI"
    HEKMAT_IRANIAN = "HEKMAT_IRANIAN"
    DEY = "DEY"
    IRANZAMIN = "IRANZAMIN"
    RESALAT = "RESALAT"
    MELAL = "MELAL"
    KAVARMIANEH = "KAVARMIANEH"
    KOSAR = "KOSAR"
    NOOR = "NOOR"
    IRAN_VENEZOELA = "IRAN_VENEZOELA"
    MEHR_EGHTESAD = "MEHR_EGHTESAD"
    UNKNOWN = "UNKNOWN"


@dataclass
class Account:
    id: int = field(default_factory=lambda: random.randint(100_000, 10_000_000))
    active: bool = False
    bank: BankEnum = BankEnum.UNKNOWN.value
    accountNumber: str = ""
    iban: str = ""
    ownerFirstName: str = ""
    ownerLastName: str = ""
    clientCode: str = ""
    merchantId: int = 0
    systemAccountIban: str = ""
    cif: str = ""
    manualBalanceActive: bool = False
    autoBalanceActive: bool = False
    manualCollectActive: bool = False
    autoCollectActive: bool = False
    autoCollectMinBalance: int = 0
    autoCollectSettleableBalanceThresholdActive: bool = False
    autoCollectMaximumSettleableBalanceThreshold: int = 0
    autoCollectMinimumSettleableBalanceThreshold: int = 0
    collectMaximumAmount: int = 0
    collectMinimumAmount: int = 0
    manualRawStatementActive: bool = False
    manualStatementCrawlerDuration: int = 0
    manualStatementCrawlerLength: int = 0
    augmentedStatementActive: bool = False
    augmentedStatementFetchNameActive: bool = False
    augmentedStatementKytActive: bool = False
    settlementActive: bool = False
    settlementAutoSourceActive: bool = False
    preferNormalBatchTransfer: bool = False
    preferAchBatchTransfer: bool = False
    preferRtgsBatchTransfer: bool = False
    refundActive: bool = False
    balanceActive: bool = False
    rawStatementActive: bool = False
    normalTransferActive: bool = False
    normalTransferInquiryActive: bool = False
    achTransferActive: bool = False
    achTransferInquiryActive: bool = False
    rtgsTransferActive: bool = False
    rtgsTransferInquiryActive: bool = False
    normalBatchTransferActive: bool = False
    normalBatchTransferInquiryActive: bool = False
    achBatchTransferActive: bool = False
    achBatchTransferInquiryActive: bool = False
    rtgsBatchTransferActive: bool = False
    rtgsBatchTransferInquiryActive: bool = False
    normalTransferMinAmount: int = 0
    normalTransferMaxAmount: int = 0
    achTransferMinAmount: int = 0
    achTransferMaxAmount: int = 0
    rtgsTransferMinAmount: int = 0
    rtgsTransferMaxAmount: int = 0
    description: str = ""
    createdAt: Optional[str] = ""
    updatedAt: Optional[str] = ""


T = TypeVar("T")


@dataclass
class PaginationSchema(Generic[T]):
    pageNumber: int = 0
    size: int = 0
    numberOfElements: int = 0
    hasNext: bool = False
    hasPrevious: bool = False
    elements: List[T] = field(default_factory=list)
    metadata: Optional[Dict] = field(default_factory=dict)

    def to_dict(self) -> dict:
        base_dict = asdict(self)
        base_dict["elements"] = [
            (
                asdict(e)
                if hasattr(e, "__dataclass_fields__")
                else e.__dict__ if hasattr(e, "__dict__") else e
            )
            for e in self.elements
        ]
        return base_dict


class RecordTypeEnum(Enum):
    BARDASHT_UNKNOWN = "BARDASHT_UNKNOWN"
    BARDASHT_JIBIT_COLLECT = "BARDASHT_JIBIT_COLLECT"
    BARDASHT_NAGHDI = "BARDASHT_NAGHDI"
    BARDASHT_TRANSFER_INTERNAL = "BARDASHT_TRANSFER_INTERNAL"
    BARDASHT_TRANSFER_ACH = "BARDASHT_TRANSFER_ACH"
    BARDASHT_TRANSFER_ACH_BATCH = "BARDASHT_TRANSFER_ACH_BATCH"
    BARDASHT_TRANSFER_RTGS = "BARDASHT_TRANSFER_RTGS"
    BARDASHT_TRANSFER_POL = "BARDASHT_TRANSFER_POL"
    BARDASHT_FEE = "BARDASHT_FEE"
    BARDASHT_ESLAHI = "BARDASHT_ESLAHI"
    VARIZ_UNKNOWN = "VARIZ_UNKNOWN"
    VARIZ_BANK_CHECK = "VARIZ_BANK_CHECK"
    VARIZ_NAGHDI = "VARIZ_NAGHDI"
    VARIZ_INTERNAL = "VARIZ_INTERNAL"
    VARIZ_CARD = "VARIZ_CARD"
    VARIZ_CARD_TO_ACCOUNT = "VARIZ_CARD_TO_ACCOUNT"
    VARIZ_ACH = "VARIZ_ACH"
    VARIZ_RTGS = "VARIZ_RTGS"
    VARIZ_POL = "VARIZ_POL"
    VARIZ_SODE_HESAB = "VARIZ_SODE_HESAB"
    VARIZ_ESLAHI = "VARIZ_ESLAHI"
    VARIZ_SHAPARAK_IPG_SETTLEMENT = "VARIZ_SHAPARAK_IPG_SETTLEMENT"


class MerchantVerificationStatusEnum(Enum):
    SYSTEM_REVIEW = "SYSTEM_REVIEW"
    TO_BE_DECIDED = "TO_BE_DECIDED"
    VERIFIED = "VERIFIED"
    AUTO_VERIFIED = "AUTO_VERIFIED"
    REJECTED = "REJECTED"
    SYSTEM_NO_ACTION = "SYSTEM_NO_ACTION"
    NO_ACTION = "NO_ACTION"


class RefundTypeEnum(Enum):
    FULL_REFUND = "FULL_REFUND"
    FULL_REFUND_MANUAL = "FULL_REFUND_MANUAL"
    PARTIAL_REFUND = "PARTIAL_REFUND"


@dataclass
class Card:
    id: int = field(default_factory=lambda: random.randint(100_000, 10_000_000))
    cardNumber: str = ""
    iban: str = ""
    active: bool = False


@dataclass
class AugmentedStatement:
    referenceNumber: str = field(default_factory=lambda: str(uuid4()))  #
    accountIban: str = ""
    bankReferenceNumber: str = ""  #
    bankTransactionId: str = ""
    bankTrackingCode: str = ""
    balance: int = 0
    timestamp: Optional[datetime] = field(
        default_factory=lambda: datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )
    creditAmount: int = 0  #
    debitAmount: int = 0
    rawData: str = ""
    bankDescription: str = ""
    sourceIdentifier: str = ""  # اگه شماره
    destinationIdentifier: str = ""
    sourceIban: str = ""  # user
    destinationIban: str = ""  #
    sourceName: str = ""
    destinationName: str = ""
    payId: str = ""
    recordType: Optional[RecordTypeEnum] = RecordTypeEnum.BARDASHT_UNKNOWN.value
    merchantVerificationStatus: Optional[MerchantVerificationStatusEnum] = (
        MerchantVerificationStatusEnum.VERIFIED.value
    )
    kytStatus: List[str] = field(default_factory=list)
    refundType: Optional[RefundTypeEnum] = ""
    refundTrackId: str = ""
    relatedStatementRecord: str = ""
    feeAmount: int = 0
    createdAt: Optional[datetime] = field(
        default_factory=lambda: datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )


class TransferRequestChannel(str, Enum):
    PANEL = "PANEL"
    API = "API"
    SYSTEM = "SYSTEM"


class TransferType(str, Enum):
    SETTLEMENT = "SETTLEMENT"
    REFUND = "REFUND"
    IPG_REFUND = "IPG_REFUND"
    CASH_MANAGEMENT = "CASH_MANAGEMENT"


class TransferRecordType(str, Enum):
    PRIME = "PRIME"
    ARCHIVE = "ARCHIVE"


class TransferMethod(str, Enum):
    NORMAL = "NORMAL"
    ACH = "ACH"
    RTGS = "RTGS"


class TransferState(str, Enum):
    RECEIVED = "RECEIVED"
    WAITING_FOR_FEE = "WAITING_FOR_FEE"
    WAITING_FOR_BALANCE = "WAITING_FOR_BALANCE"
    SOURCE_PROCESSING = "SOURCE_PROCESSING"
    DESTINATION_PROCESSING = "DESTINATION_PROCESSING"
    TRANSFERRED = "TRANSFERRED"
    FAILED = "FAILED"
    TRANSFERRED_REVERTED = "TRANSFERRED_REVERTED"
    FAILED_WRONG = "FAILED_WRONG"


class TransferFailReason(str, Enum):
    UNKNOWN = "UNKNOWN"
    JIBIT_INTERNAL_ERROR = "JIBIT_INTERNAL_ERROR"
    JIBIT_AMOUNT_BELOW_MINIMUM = "JIBIT_AMOUNT_BELOW_MINIMUM"
    JIBIT_AMOUNT_ABOVE_MAXIMUM = "JIBIT_AMOUNT_ABOVE_MAXIMUM"
    JIBIT_ACCOUNT_NOT_ACTIVE = "JIBIT_ACCOUNT_NOT_ACTIVE"
    JIBIT_INSUFFICIENT_FEE_BALANCE = "JIBIT_INSUFFICIENT_FEE_BALANCE"
    JIBIT_INSUFFICIENT_MEMO_BALANCE = "JIBIT_INSUFFICIENT_MEMO_BALANCE"
    JIBIT_TRANSFER_WITH_PAY_ID_NOT_ACTIVE = "JIBIT_TRANSFER_WITH_PAY_ID_NOT_ACTIVE"
    JIBIT_MANUALLY_FAILED_BY_ADMIN = "JIBIT_MANUALLY_FAILED_BY_ADMIN"
    USER_MANUALLY_FAILED = "USER_MANUALLY_FAILED"
    USER_MANUALLY_FAILED_ON_WAITING_FOR_FEE = "USER_MANUALLY_FAILED_ON_WAITING_FOR_FEE"
    USER_MANUALLY_FAILED_ON_WAITING_FOR_BALANCE = (
        "USER_MANUALLY_FAILED_ON_WAITING_FOR_BALANCE"
    )
    BANK_NOT_RESPOND = "BANK_NOT_RESPOND"
    BANK_ACCOUNT_NOT_ACTIVE = "BANK_ACCOUNT_NOT_ACTIVE"
    BANK_INSUFFICIENT_BALANCE = "BANK_INSUFFICIENT_BALANCE"
    BANK_LIMIT_EXCEEDED = "BANK_LIMIT_EXCEEDED"


class TransferFeeStatus(str, Enum):
    NO_PAY = "NO_PAY"
    TO_PAY = "TO_PAY"
    PAID = "PAID"
    REFUNDED = "REFUNDED"


@dataclass
class TransferRecord:
    referenceNumber: str = "{{request.pathSegments.[6]}}"
    bankReferenceNumber: str = ""
    trackId: str = ""
    recordType: TransferRecordType = TransferRecordType.PRIME.value
    sourceAccountIban: str = ""
    destinationIban: str = ""
    destinationAccountNumber: str = ""
    destinationFirstName: str = ""
    destinationLastName: str = ""
    amount: int = 0
    payId: str = ""
    transferMethod: TransferMethod = TransferMethod.NORMAL.value
    state: TransferState = TransferState.TRANSFERRED.value
    failReason: TransferFailReason = TransferFailReason.UNKNOWN.value
    feeAmount: int = 0
    feeStatus: TransferFeeStatus = TransferFeeStatus.NO_PAY.value
    lastSubmitSuccessAt: Optional[datetime] = field(
        default_factory=lambda: datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )
    createdAt: Optional[datetime] = field(
        default_factory=lambda: datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )
    updatedAt: Optional[datetime] = field(
        default_factory=lambda: datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )


@dataclass
class TransferResponse:
    referenceNumber: str = "{{request.pathSegments.[6]}}"
    trackId: str = ""
    ownerCode: str = ""
    requestChannel: TransferRequestChannel = TransferRequestChannel.API.value
    transferType: TransferType = TransferType.SETTLEMENT.value
    sourceIban: str = ""
    destinationIban: str = ""
    totalAmount: int = 0
    primeCount: int = 0
    createdAt: Optional[datetime] = field(
        default_factory=lambda: datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )
    updatedAt: Optional[datetime] = field(
        default_factory=lambda: datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )
    records: List[TransferRecord] = field(default_factory=lambda: [TransferRecord()])