from enum import Enum
from typing import (
    List,
    Optional,
    Generic,
    TypeVar,
)
from dataclasses import dataclass, field
from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import uuid4
import random
from dataclasses import dataclass, field, asdict


class BankID(Enum):
    SHAHR = 1  # شهر
    MELLI = 2  # ملی
    MELLAT = 3  # ملت
    TEJARAT = 4  # تجارت
    KESHAVARZI = 5  # کشاورزی
    REFAH_KARGARAN = 6  # رفاه کارگران
    PASARGAD = 7  # پاسارگاد
    SEPAH = 8  # سپه
    SADERAT = 9  # صادرات
    RESALAT = 10  # رسالت
    AYANDE = 13  # آینده
    MASKAN = 14  # مسکن
    SAMAN = 15  # سامان
    PARSIAN = 18  # پارسیان


class TransferType(Enum):
    A2A = 0  # حساب به حساب
    PAYA = 1  # پایا
    SATNA = 2  # ساتنا


class TransferStatus(Enum):
    CREATED = 0  # ایجاد شده
    PENDING_SIGNATURE = 16  # در انتظار امضا
    PENDING_EXECUTION = 18  # در انتظار اجرا
    EXECUTING = 14  # در حال اجرا
    SUBMITTED = 2  # ارسال شده
    VERIFIED = 4  # تایید شده
    TRANSFERRED = 6  # منتقل شده
    FAILED = 8  # ناموفق
    SYSTEM_FAILED = 9  # خطای سیستمی
    CANCELED = 10  # لغو شده
    UNKNOWN = 12  # نا معلوم


class TransferReason(Enum):
    SALARY_DEPOSIT = 1  # واریز حقوق
    INSURANCE_SERVICES = 2  # امور بیمه خدمات
    MEDICAL_SERVICES = 3  # امور درمانی
    INVESTMENT_AND_STOCK = 4  # امور سرمایه گذاری و بورس
    FOREIGN_CURRENCY_OPERATIONS = 5  # امور ارزی در چهارچوب ضوابط و مقررات
    BILL_PAYMENT_DEBT_SETTLEMENT = 6  # پرداخت قبض و تادیه دیون(قرض الحسنه، بدهی، ...)
    RETIREMENT_SERVICES = 7  # امور بازنشستگی
    MOVABLE_ASSET_TRANSACTIONS = 8  # معاملات اموال منقول
    IMMOVABLE_ASSET_TRANSACTIONS = 9  # معاملات اموال غیر منقول
    LIQUIDITY_MANAGEMENT = 10  # مدیریت نقدینگی
    CUSTOMS_DUTIES = 11  # عوارض گمرکی
    TAX_SETTLEMENT = 12  # تسویه مالیاتی
    OTHER_GOVERNMENT_SERVICES = 13  # سایر خدمات دولتی
    FACILITIES_COMMITMENTS = 14  # تسهیلات و تعهدات
    COLLATERAL_DEPOSIT = 15  # تودیع وثیقه
    GENERAL_EXPENSES_DAILY_AFFAIRS = 16  # هزینه عمومی و امور روزمره
    CHARITABLE_DONATIONS = 17  # کمک های خیریه
    GOODS_PURCHASE = 18  # خرید کالا
    SERVICES_PURCHASE = 19  # خرید خدمات


class CreationType(Enum):
    SINGLE_BY_API = 0  # انتقال تکی از طریق API
    SINGLE_BY_WEB = 4  # انتقال تکی از طریق وب
    BULK_BY_API = 8  # انتقال گروهی از طریق API
    BULK_BY_WEB = 12  # انتقال گروهی از طریق وب
    REVERT = 16  # انتقال از طریق درخواست بازگشت
    CASH_OUT = 20  # انتقال از طریق سرویس تسویه آنی (cash out)


@dataclass
class BankAccount:
    id: int = field(default_factory=lambda: random.randint(10000000, 1000000000))
    bank_id: Optional[BankID] = field(default_factory=lambda: BankID.AYANDE.value)
    iban: str = ""
    account_number: Optional[str] = ""
    account_owner: Optional[str] = ""
    active: bool = False
    credential: List[int] = field(default_factory=list)
    opening_date: Optional[date] = ""
    balance: Optional[int] = 0
    last_update_balance_at: Optional[date] = ""
    pinned: bool = False


@dataclass
class Transfer:
    uuid: str = field(default_factory=lambda: str(uuid4()))
    bank_id: Optional[BankID] = field(default_factory=lambda: BankID.MELLI.value)
    account: Optional[int] = 0
    account_number_source: Optional[str] = ""
    iban_source: Optional[str] = ""
    transfer_type: Optional[TransferType] = field(
        default_factory=lambda: TransferType.A2A.value
    )
    status: Optional[TransferStatus] = field(
        default_factory=lambda: TransferStatus.CREATED.value
    )
    amount: Optional[int] = 0
    iban_destination: Optional[str] = ""
    account_number_destination: Optional[str] = ""
    card_number_destination: Optional[str] = ""
    description: Optional[str] = ""
    first_name: Optional[str] = ""
    last_name: Optional[str] = ""
    reason: Optional[TransferReason] = field(
        default_factory=lambda: TransferReason.BILL_PAYMENT_DEBT_SETTLEMENT.value
    )
    tracker_id: Optional[str] = ""
    created_at: Optional[datetime] = ""
    created_by: Optional[int] = 0
    creation_type: Optional[CreationType] = field(
        default_factory=lambda: CreationType.BULK_BY_API.value
    )
    bank_id_destination: Optional[BankID] = BankID.AYANDE.value
    follow_up_code: Optional[str] = ""
    payment_id: Optional[str] = ""


@dataclass
class Statement:
    id: int = field(default_factory=lambda: random.randint(10000000, 1000000000))
    amount: Decimal = field(default_factory=lambda: 0)
    side: bool = False
    tracing_number: str = ""
    transaction_datetime: Optional[datetime] = field(
        default_factory=lambda: datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )
    created_at: Optional[datetime] = field(
        default_factory=lambda: datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )
    payment_id: str = field(default_factory=lambda: str(uuid4()))
    source_account: str = ""
    source_iban: str = ""
    source_card: str = ""
    ref1: str = ""
    ref2: str = ""


class RevertStatus(Enum):
    CREATED = 0  # ساخته شده
    PROCESSING = 2  # در حال پردازش اطلاعات صورت حساب
    TRANSFER_CREATED = 4  # ساخت تراکنش
    SUCCESS = 6  # تراکنش موفق
    FAILED = 8  # تراکنش ناموفق


@dataclass
class RevertResponse:
    id: int = field(default_factory=lambda: random.randint(10000000, 1000000000))
    transfer: Transfer = field(default_factory=lambda: Transfer().__dict__)
    statement_id: int = field(
        default_factory=lambda: random.randint(10000000, 1000000000)
    )
    created_at: datetime = ""
    updated_at: datetime = ""
    status: RevertStatus = field(default_factory=lambda: RevertStatus.CREATED.value)
    account: int = 0
    created_by: int = 0
    partner: int = 0


T = TypeVar("T")


@dataclass
class PaginationSchema(Generic[T]):
    count: int = 0
    next: Optional[str] = None
    previous: Optional[str] = None
    results: List[T] = field(default_factory=list)

    def to_dict(self) -> dict:
        base_dict = asdict(self)
        base_dict["results"] = [
            (
                asdict(e)
                if hasattr(e, "__dataclass_fields__")
                else e.__dict__ if hasattr(e, "__dict__") else e
            )
            for e in self.results
        ]
        return base_dict
