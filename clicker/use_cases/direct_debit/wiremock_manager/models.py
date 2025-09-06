from enum import Enum
from typing import NamedTuple
import uuid
from decimal import Decimal
from datetime import datetime
from dataclasses import dataclass, field
from typing import List
import random
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from uuid import uuid4
import random
from typing import Union, Optional


class PaymanErrorCodeBuilder:

    def to_dict(self):
        return self.value

    @property
    def code(self):
        return self.value["code"]

    @property
    def message(self):
        return self.value["message"]


class ContractCreationErrorCode(PaymanErrorCodeBuilder, Enum):
    INVALID_INPUT = {
        "code": "071",
        "message": "ورودی ها صحیح نیستند.",
    }
    DUPLICATE_CUSTOMER_ID = {
        "code": "133",
        "message": "شناسه مشتری تکراری است.",
    }
    INVALID_NATIONAL_ID = {
        "code": "1028",
        "message": "کد ملی نامعتبر است.",
    }
    INTERNAL_ERROR = {
        "code": "2000",
        "message": "خطای داخلی بوم",
    }
    SERVER_ERROR = {
        "code": "2001",
        "message": "خطای سرور",
    }
    INVALID_OR_NOT_FOUND_ID = {
        "code": "2002",
        "message": "شناسه مورد نظر یافت نشد/نامعتبر است.",
    }
    CONTRACT_EXPIRED = {
        "code": "2006",
        "message": "قرارداد پی مان منقضی شده است.",
    }
    INVALID_DATE = {
        "code": "2008",
        "message": "تاریخ نامعتبر است.",
    }
    TOO_MANY_TRANSACTIONS = {
        "code": "2013",
        "message": "تعداد تراکنش ها بیش از حد مجاز است.",
    }
    INVALID_ASSIGNMENT = {
        "code": "2014",
        "message": "واگذاری یافت نشد/نامعتبر است.",
    }
    INVALID_INSTITUTE_STATUS = {
        "code": "2015",
        "message": "وضعیت موسسه نامعتبر است.",
    }
    INVALID_CONSTANT = {
        "code": "2017",
        "message": "مقدار ثابت وارد شده نامعتبر است.",
    }
    BANK_NOT_FOUND = {
        "code": "2023",
        "message": "بانک مورد نظر یافت نشد.",
    }
    INVALID_BANK_STATUS = {
        "code": "2024",
        "message": "وضعیت بانک نامعتبر است.",
    }
    UNAUTHORIZED_USER = {
        "code": "2026",
        "message": "کاربر مجاز به انجام عملیات نیست.",
    }
    CONTRACT_ALREADY_ACTIVE = {
        "code": "2046",
        "message": "این پیمان قبلاً فعال شده است.",
    }
    DUPLICATE_TRACE_NUMBER = {
        "code": "2049",
        "message": "شماره پیگیری تکراری است.",
    }
    DISABLED_GROUP_FOR_INSTITUTE = {
        "code": "2050",
        "message": "گروه متناظر برای این موسسه غیر فعال است.",
    }
    BANK_TOKEN_ERROR = {
        "code": "2051",
        "message": "خطا در دریافت توکن بانک رخ داده است.",
    }
    INSTITUTE_ACCESS_ERROR = {
        "code": "2053",
        "message": "خطای دسترسی موسسه رخ داده است.",
    }
    ASSIGNMENT_NOT_FOR_CURRENT_INSTITUTE = {
        "code": "2055",
        "message": "واگذاری مورد نظر به موسسه جاری تعلق ندارد.",
    }
    HEADER_INFORMATION_MISSING = {
        "code": "2066",
        "message": "اطلاعات مورد نیاز در هدر ارسال نشده است.",
    }
    ERROR_FETCHING_CUSTOMER_ACCOUNT = {
        "code": "2074",
        "message": "دریافت اطلاعات حساب مشتری با خطا مواجه شده است.",
    }
    MOBILE_REQUIRED = {
        "code": "2077",
        "message": "شماره موبایل الزامیست.",
    }
    INVALID_MOBILE = {
        "code": "2078",
        "message": "شماره موبایل نامعتبر است.",
    }
    ASSIGNMENT_NOT_PENDING = {
        "code": "2081",
        "message": "وضعیت واگذاری در حالت انتظار نمی‌باشد.",
    }
    ASSIGNMENT_NOT_CREATED = {
        "code": "2085",
        "message": "وضعیت واگذاری در حالت ایجاد شده نمی‌باشد.",
    }
    ERROR_SAVING_CUSTOMER_INFO = {
        "code": "2087",
        "message": "ذخیره مشخصات مشتری با خطا مواجه شده است.",
    }
    NO_DEFAULT_CONTRACT_WITH_BANK = {
        "code": "2089",
        "message": "موسسه مورد نظر با بانک مربوطه قرارداد پیش‌فرضی ندارد.",
    }
    NO_DEFAULT_CONTRACT = {
        "code": "2090",
        "message": "موسسه مورد نظر قرارداد پیش‌فرض ندارد.",
    }
    DAILY_AMOUNT_EXCEEDED = {
        "code": "2108",
        "message": "مبلغ تراکنش روزانه برای این کاربر از مقدار مجاز تعریف‌شده، بیشتر است.",
    }
    NO_ACTIVE_ACCOUNT = {
        "code": "2110",
        "message": "شماره حساب فعالی برای این کاربر یافت نشد.",
    }
    EMPTY_CONTRACT_ID = {
        "code": "2122",
        "message": "شناسه قرارداد نباید خالی باشد.",
    }
    DAILY_LIMIT_LESS_THAN_PER_TRANSACTION = {
        "code": "2126",
        "message": "حداکثر مقدار مجاز تراکنش روزانه باید بزرگ‌تر از حداکثر مقدار مجاز هر تراکنش باشد.",
    }
    EMPTY_DEPOSIT_NUMBER = {
        "code": "2130",
        "message": "شماره سپرده خالی است.",
    }
    CONTRACT_CANCELLED_BY_USER = {
        "code": "2156",
        "message": "کنسل شدن پی مان توسط کاربر در صفحه OAuth",
    }
    CONTRACT_DURATION_TOO_LONG = {
        "code": "2167",
        "message": "بازه پیمان در این بانک نمی‌تواند بیشتر از یک سال باشد.",
    }
    ERROR_CHANGING_CONTRACT_STATUS = {
        "code": "2182",
        "message": "خطا در تغییر وضعیت قرارداد پیمان",
    }
    ERROR_CHANGING_ASSIGNER = {
        "code": "2184",
        "message": "تغییر واگذارکننده در قرارداد پیمان با خطا مواجه شد.",
    }
    INSTITUTE_CONTRACT_NOT_FOUND = {
        "code": "2187",
        "message": "شماره قرارداد موسسه برای بلو بانک یافت نشد.",
    }
    ERROR_SAVING_CARD_NUMBER = {
        "code": "2197",
        "message": "ذخیره شماره کارت در قرارداد پیمان با خطا مواجه شد.",
    }
    CALLBACK_URL_NOT_FOUND = {
        "code": "2203",
        "message": "آدرس بازگشتی وارد شده یافت نشد.",
    }
    NO_ACCESS_TO_BANK = {
        "code": "2205",
        "message": "موسسه به بانک مورد نظر دسترسی ندارد.",
    }
    BOTH_LIMITS_EMPTY = {
        "code": "2226",
        "message": "مقادیر حداکثر مقدار مجاز هر تراکنش و حداکثر مقدار مجاز تراکنش روزانه نمی‌توانند همزمان خالی باشند.",
    }


class ContractCreationRedirectErrorCodes(PaymanErrorCodeBuilder, Enum):
    SERVER_ERROR = {
        "code": "2001",
        "message": "خطای سرور",
    }

    BANK_TOKEN_ERROR = {
        "code": "2051",
        "message": "خطا در توکن بانک رخ داده است.",
    }

    CUSTOMER_INFO_SAVE_ERROR = {
        "code": "2087",
        "message": "ذخیره اطلاعات مشتری با خطا مواجه شده است.",
    }

    CONTRACT_NOT_ALLOWED_FOR_SHARED_ACCOUNTS = {
        "code": "2110",
        "message": "امکان ایجاد قرارداد بر روی حساب های مشترک و جاری وجود ندارد.",
    }

    CANCELLED_BY_USER = {
        "code": "2156",
        "message": "کنسل توسط کاربر در صفحه OAuth",
    }

    CALLBACK_URL_NOT_FOUND = {
        "code": "2203",
        "message": "آدرس بازگشتی وارد شده یافت نشد.",
    }


class PaymanGetIDErrorCodes(PaymanErrorCodeBuilder, Enum):
    INVALID_INPUT_PARAMETERS = {
        "code": "071",
        "message": "پارامترهای ورودی به درستی وارد نشده‌اند.",
    }

    SERVER_ERROR = {
        "code": "2001",
        "message": "خطای سرور",
    }

    INSTITUTE_ID_NOT_FOUND_OR_INVALID = {
        "code": "2002",
        "message": "شناسه موسسه مورد نظر یافت نشده/نامعتبر است.",
    }

    CONTRACT_EXPIRED = {
        "code": "2006",
        "message": "پیمان منقضی شده است.",
    }

    INVALID_CONTRACT_STATUS = {
        "code": "2010",
        "message": "وضعیت پیمان نامعتبر است.",
    }

    CONTRACT_CODE_NOT_FOUND_OR_INVALID = {
        "code": "2014",
        "message": "کد پیمان مورد نظر یافت نشد/نامعتبر است.",
    }

    MISSING_REQUIRED_HEADER_INFO = {
        "code": "2066",
        "message": "اطلاعات مورد نیاز در هدر ارسال نشده است.",
    }


class PaymanChangeStatusErrorCodes(PaymanErrorCodeBuilder, Enum):
    INVALID_INPUT_PARAMETERS = {
        "code": "071",
        "message": "پارامترهای ورودی به درستی وارد نشده اند.",
    }
    INTERNAL_CONTRACT_ERRORS = {"code": "2001", "message": "خطاهای داخلی پیمان"}
    INSTITUTION_ID_NOT_FOUND_OR_INVALID = {
        "code": "2002",
        "message": "شناسه موسسه مورد نظر یافت نشده/نامعتبر است.",
    }
    CONTRACT_NUMBER_NOT_FOUND_OR_INVALID = {
        "code": "2014",
        "message": "شماره پیمان مورد نظر یافت نشد/نامعتبر است.",
    }
    CONTRACT_STATUS_CANNOT_BE_CHANGED = {
        "code": "2016",
        "message": "وضعیت این پیمان قابل تغییر نیست.",
    }
    INVALID_FIXED_VALUE = {"code": "2017", "message": "مقدار نادرست برای مقادیر ثابت."}
    USER_NOT_AUTHORIZED = {
        "code": "2026",
        "message": "کاربر مجاز به انجام عملیات نیست.",
    }
    ASSIGNMENT_NOT_BELONG_TO_CURRENT_INSTITUTION = {
        "code": "2055",
        "message": "واگذاری مورد نظر به موسسه جاری تعلق ندارد.",
    }
    HEADER_INFORMATION_MISSING = {
        "code": "2066",
        "message": "اطلاعات مورد نیاز در هدر ارسال نشده است.",
    }
    EXPIRATION_TIME_MUST_BE_GREATER_THAN_NOW = {
        "code": "2165",
        "message": "مقدار فیلد زمان انقضا می بایست بزرگتر از زمان فعلی باشد.",
    }
    INVALID_STATUS_NEW_VALUE = {
        "code": "2183",
        "message": "مقدار Status new نامعتبر است.",
    }
    CONTRACT_ALREADY_CANCELLED = {
        "code": "2185",
        "message": "قرارداد پیمان قبلاً لغو شده است.",
    }


class PaymanUpdateErrorCode(PaymanErrorCodeBuilder, Enum):
    USER_ACCOUNT_ACCESS_DENIED = {
        "code": "004",
        "message": "سپرده متعلق به کاربر نیست/عدم امکان دسترسی به سپرده/عدم وجود حق برداشت/برداشت امکان پذیر نیست.",
    }
    INVALID_INPUT_PARAMETERS = {
        "code": "071",
        "message": "پارامترهای ورودی به درستی وارد نشده اند.",
    }
    INTERNAL_PLATFORM_ERROR = {
        "code": "2000",
        "message": "خطای داخلی بوم",
    }
    INTERNAL_PAYMAN_ERROR = {
        "code": "2001",
        "message": "خطاهای داخلی پیمان",
    }
    INSTITUTION_ID_NOT_FOUND_OR_INVALID = {
        "code": "2002",
        "message": "شناسه موسسه مورد نظر یافت نشد/نامعتبر است.",
    }
    INVALID_CONTRACT_DATE = {
        "code": "2008",
        "message": "تاریخ ورودی برای این قرارداد نامعتبر است.",
    }
    INVALID_ASSIGNMENT_STATUS = {
        "code": "2010",
        "message": "وضعیت واگذاری نامعتبر است.",
    }
    TRACE_ID_NOT_FOUND_OR_INVALID = {
        "code": "2011",
        "message": "شماره پیگیری مورد نظر یافت نشد/نامعتبر است.",
    }
    TRANSACTION_COUNT_EXCEEDED_LIMIT = {
        "code": "2013",
        "message": "تعداد تراکنش ها بیش از حد مجاز است.",
    }
    CONTRACT_NUMBER_NOT_FOUND_OR_INVALID = {
        "code": "2014",
        "message": "شماره پیمان یافت نشد/نامعتبر است.",
    }
    INVALID_INSTITUTION_STATUS = {
        "code": "2015",
        "message": "وضعیت موسسه نامعتبر است.",
    }
    INVALID_CONSTANT_VALUE = {
        "code": "2017",
        "message": "مقدار نادرست برای مقادیر ثابت.",
    }
    BANK_NOT_FOUND = {
        "code": "2023",
        "message": "بانک مورد نظر یافت نشد.",
    }
    INVALID_BANK_STATUS = {
        "code": "2024",
        "message": "وضعیت بانک نامعتبر است.",
    }
    USER_NOT_AUTHORIZED = {
        "code": "2026",
        "message": "کاربر مجاز به انجام عملیات نیست.",
    }
    NATIONAL_CODE_MISMATCH_WITH_MOBILE_OWNER = {
        "code": "2035",
        "message": "کدملی که برای صاحب شماره موبایل ثبت شده است، با کدملی الگاین کننده مغایرت دارد.",
    }
    MISSING_REQUIRED_HEADER_INFORMATION = {
        "code": "2066",
        "message": "اطلاعات مورد نیاز در هدر ارسال نشده است.",
    }
    MOBILE_NUMBER_MISMATCH = {
        "code": "2098",
        "message": "عدم تطابق شماره موبایل رخ داده است.",
    }
    NATIONAL_CODE_MISMATCH = {
        "code": "2097",
        "message": "عدم تطابق کد ملی رخ داده است.",
    }
    DAILY_TRANSACTION_AMOUNT_EXCEEDED = {
        "code": "2108",
        "message": "مبلغ تراکنش روزانه برای این کاربر از مقدار مجاز تعریف شده، بیشتر است.",
    }
    DAILY_LIMIT_MUST_EXCEED_SINGLE_TRANSACTION_LIMIT = {
        "code": "2126",
        "message": "حداکثر مقدار مجاز تراکنش روزانه باید بزرگتر از حداکثر مقدار مجاز هر تراکنش باشد.",
    }
    TRANSACTION_LIMITS_CANNOT_BOTH_BE_EMPTY = {
        "code": "2226",
        "message": "مقادیر حداکثر مقدار مجاز هر تراکنش و حداکثر مقدار مجاز تراکنش روزانه نمی‌توانند همزمان خالی باشند.",
    }
    DEPOSIT_ACCOUNT_NOT_FOUND = {
        "code": "10110",
        "message": "شماره سپرده مورد نظر وجود ندارد.",
    }
    DIRECT_WITHDRAWAL_PERMISSION_PREVIOUSLY_REVOKED = {
        "code": "20952",
        "message": "مجوز برداشت مستقیم قبلاً لغو شده است.",
    }


class PaymanPayErrorCode(Enum):
    CURRENCY_MISMATCH_OR_UNDEFINED = {
        "code": "002",
        "message": "ارز مبدا مقصد یکسان نیست/کد ارز مورد نظر در سیستم تعریف نشده.",
    }
    INSUFFICIENT_DEPOSIT_BALANCE = {
        "code": "003",
        "message": "موجودی سپرده کافی نیست.",
    }
    USER_ACCOUNT_ACCESS_DENIED = {
        "code": "004",
        "message": "سپرده متعلق به کاربر نیست/عدم امکان دسترسی به سپرده/عدم وجود حق برداشت/برداشت امکان پذیر نیست.",
    }
    INVALID_INPUT_AMOUNT = {
        "code": "027",
        "message": "مبلغ ورودی نامعتبر است.",
    }
    INVALID_DEPOSIT_NUMBER = {
        "code": "032",
        "message": "شماره سپرده نامعتبر است.",
    }
    INVALID_INPUT_PARAMETERS = {
        "code": "071",
        "message": "پارامترهای ورودی به درستی وارد نشده اند.",
    }
    PAYMENT_ID_MUST_BE_EMPTY = {
        "code": "1515",
        "message": "شناسه پرداخت باید خالی باشد.",
    }
    COMMISSION_AMOUNT_MUST_BE_EMPTY = {
        "code": "1516",
        "message": "مقدار کارمزد باید خالی باشد.",
    }
    INTERNAL_PLATFORM_ERROR = {
        "code": "2000",
        "message": "خطای داخلی بوم",
    }
    INTERNAL_PAYMAN_ERROR = {
        "code": "2001",
        "message": "خطاهای داخلی پیمان",
    }
    INSTITUTION_ID_NOT_FOUND_OR_INVALID = {
        "code": "2002",
        "message": "شناسه موسسه مورد نظر یافت نشده/نامعتبر است.",
    }
    DAILY_TRANSACTION_LIMIT_EXCEEDED = {
        "code": "2003",
        "message": "محدودیت تعداد تراکنش روزانه برای این واگذاری رعایت نشده است.",
    }
    MONTHLY_TRANSACTION_LIMIT_EXCEEDED = {
        "code": "2004",
        "message": "محدودیت تعداد تراکنش ماهانه برای این واگذاری رعایت نشده است.",
    }
    CONTRACT_NOT_STARTED = {
        "code": "2005",
        "message": "زمان پیمان شروع نشده است.",
    }
    CONTRACT_EXPIRED = {
        "code": "2006",
        "message": "واگذاری منقضی شده است.",
    }
    ASSIGNOR_NOT_REGISTERED_BANK_CUSTOMER = {
        "code": "2007",
        "message": "واگذار کننده به عنوان مشتری بانک موردنظر ثبت نشده است.",
    }
    INVALID_ASSIGNMENT_STATUS = {
        "code": "2010",
        "message": "وضعیت واگذاری نامعتبر است.",
    }
    DUPLICATE_OR_INVALID_TRACE_ID = {
        "code": "2011",
        "message": "شماره پیگیری تکراری/نامعتبر است.",
    }
    INVALID_TRANSACTION_TIME = {
        "code": "2012",
        "message": "زمان انجام تراکنش برای این واگذاری نامعتبر است.",
    }
    TRANSACTION_COUNT_EXCEEDED_LIMIT = {
        "code": "2013",
        "message": "تعداد تراکنش ها بیش از حد مجاز است.",
    }
    ASSIGNMENT_NUMBER_NOT_FOUND_OR_INVALID = {
        "code": "2014",
        "message": "شماره واگذاری یافت نشد/نامعتبر است.",
    }
    INVALID_INSTITUTION_STATUS = {
        "code": "2015",
        "message": "وضعیت موسسه نامعتبر است.",
    }
    BANK_NOT_FOUND = {
        "code": "2023",
        "message": "بانک مورد نظر یافت نشد.",
    }
    TRANSACTION_AMOUNT_EXCEEDS_LIMIT = {
        "code": "2036",
        "message": "مبلغ تراکنش از مقدار مجاز تعریف شده، بیشتر است.",
    }
    DUPLICATE_TRACE_ID = {
        "code": "2049",
        "message": "شماره پیگیری تکراری است.",
    }
    TRANSACTION_TIME_BEFORE_AGREED = {
        "code": "2059",
        "message": "زمان تراکنش قبل از زمان مورد توافق در واگذاری است.",
    }
    TRANSACTION_TIME_AFTER_AGREED = {
        "code": "2060",
        "message": "زمان تراکنش بعد از زمان مورد توافق در واگذاری است.",
    }
    TRANSACTION_AMOUNT_LESS_THAN_AGREED = {
        "code": "2061",
        "message": "مقدار تراکنش از مقدار توافق شده کمتر است.",
    }
    DAILY_TRANSACTION_COUNT_EXCEEDED = {
        "code": "2063",
        "message": "تعداد تراکنش های انجام شده از تعداد مجاز روزانه بیشتر است.",
    }
    MONTHLY_TRANSACTION_COUNT_EXCEEDED = {
        "code": "2064",
        "message": "تعداد تراکنش های انجام شده از تعداد مجاز ماهانه بیشتر است.",
    }
    MISSING_REQUIRED_HEADER_INFORMATION = {
        "code": "2066",
        "message": "اطلاعات مورد نیاز در هدر ارسال نشده است.",
    }
    CARD_EXPIRED_OR_BLOCKED = {
        "code": "2135",
        "message": "کارت منقضی شده است/ کارت بسته شده است.",
    }
    INSTITUTION_HAS_NO_BANK_ACCOUNT = {
        "code": "2149",
        "message": "موسسه مورد نظر در بانک انتخابی، حساب بانکی ندارد.",
    }
    COMMISSION_IS_MANDATORY = {
        "code": "2150",
        "message": "کارمزد اجباری است.",
    }
    ASSIGNMENT_ACCESS_ERROR = {
        "code": "2052",
        "message": "خطای دسترسی واگذاری رخ داده است.",
    }
    INSTITUTION_ACCESS_ERROR = {
        "code": "2053",
        "message": "خطای دسترسی موسسه رخ داده است.",
    }
    ASSIGNMENT_DOES_NOT_BELONG_TO_CURRENT_INSTITUTION = {
        "code": "2055",
        "message": "واگذاری مورد نظر به موسسه جاری تعلق ندارد.",
    }
    SOURCE_BANK_INACTIVE = {
        "code": "2057",
        "message": "بانک مبدا فعال نیست.",
    }
    ASSIGNMENT_INACTIVE = {
        "code": "2058",
        "message": "واگذاری مورد نظر فعال نیست.",
    }
    DIRECT_WITHDRAWAL_AMOUNT_EXCEEDS_LIMIT = {
        "code": "2062",
        "message": "مبلغ برداشت مستقیم بیشتر از حداکثر مبلغ برداشت در پیمان است.",
    }
    CONTRACT_NO_REGISTERED_ACCOUNT_IN_BANK = {
        "code": "2082",
        "message": "پیمان در بانک مربوطه حساب ثبت شده‌ای ندارد.",
    }
    DAILY_TRANSACTION_AMOUNT_EXCEEDED = {
        "code": "2108",
        "message": "مبلغ تراکنش روزانه برای این کاربر از مقدار مجاز تعریف شده، بیشتر است.",
    }
    INSTANT_WITHDRAWAL_NOT_ALLOWED_FOR_INTERMEDIARY_BANKS = {
        "code": "2148",
        "message": "برداشت آنی برای بانک‌های با حساب واسط قابل انجام نیست.",
    }
    CONTRACT_CANCELLED_IN_BANK = {
        "code": "2154",
        "message": "این پیمان در بانک لغو شده است.",
    }
    INSTITUTION_INACTIVE = {
        "code": "2056",
        "message": "موسسه مورد نظر فعال نیست.",
    }
    INSTITUTION_WITHDRAWAL_LIMIT_REACHED = {
        "code": "2065",
        "message": "سقف مبلغ برداشت برای این موسسه پر شده است.",
    }
    EXECUTION_TIME_EXPIRED = {
        "code": "2121",
        "message": "زمان مجاز برای اجرا به پایان رسیده است.",
    }
    PAYMENT_ID_REQUIRED = {
        "code": "2175",
        "message": "شناسه پرداخت الزامی است.",
    }
    INVALID_BANK_TOKEN = {
        "code": "10005",
        "message": "توکن بانکی نامعتبر.",
    }
    DEPOSIT_ACCOUNT_NOT_FOUND = {
        "code": "10110",
        "message": "شماره سپرده مورد نظر وجود ندارد.",
    }
    DAILY_WITHDRAWAL_COUNT_EXCEEDS_SLA_LIMIT = {
        "code": "20950",
        "message": "حداکثر تعداد برداشت روزانه بیش از محدودیت در نظر گرفته شده در SLA است.",
    }
    SINGLE_WITHDRAWAL_AMOUNT_EXCEEDS_SLA_LIMIT = {
        "code": "20953",
        "message": "حداکثر مبلغ هر برداشت بیش از محدودیت در نظر گرفته شده در SLA است.",
    }


class PaymanCreationStatus(Enum):
    INITIALIZING = "INITIALIZING"  # در حال ایجاد
    ACTIVE = "ACTIVE"  # فعال
    DEACTIVE = "DEACTIVE"  # غیرفعال
    CONFIRM_FOR_WATING = "CONFIRM_FOR_WATING"  # در انتظار تایید
    CANCELLED = "CANCELLED"  # لغو شده
    EXPIRED = "EXPIRED"  # منقضی شده


class PaymanUpdateStatus(Enum):
    UPDATED = "Updated"  # بروزرسانی موفق پیمان
    CANCELLED = "Cancelled"  # پیمان لغو شده است
    INTERNAL_ERROR = "InternalError"  # خطای داخلی
    TIMEOUT = "Timeout"  # پاسخی دریافت نشده است


class PaymanChangeableStatus(Enum):
    ACTIVE = "ACTIVE"  # فعال
    DEACTIVE = "DEACTIVE"  # غیرفعال
    CANCELLED = "CANCELLED"  # لغو شده


class PaymanPayTransactionStatus(Enum):
    PROGRESS_IN = "PROGRESS_IN"
    FAILED = "FAILED"
    SUCCEED = "SUCCEED"
    REVERSED = "REVERSED"
    TIMEOUT = "TIMEOUT"


class PaymanBankCode(Enum):
    MELIIR = "MELIIR"  # ملی
    BKMTIR = "BKMTIR"  # ملت
    KESHIR = "KESHIR"  # کشاورزی
    DAYBIR = "DAYBIR"  # دی
    SINAIR = "SINAIR"  # سینا
    SABCIR = "SABCIR"  # سامان
    BEGNIR = "BEGNIR"  # اقتصاد نوین
    MEHRIR = "MEHRIR"  # مهر ایران
    IRZAIR = "IRZAIR"  # ایران زمین
    SRMBIR = "SRMBIR"  # سرمایه
    PBIRIR = "PBIRIR"  # پست بانک
    BLUBIR = "BLUBIR"  # بلو بانک
    BTEJIR = "BTEJIR"  # تجارت


class TransactionStatus(Enum):
    PROGRESS_IN = "PROGRESS_IN"  # در حال پردازش
    FAILED = "FAILED"  # ناموفق
    SUCCEED = "SUCCEED"  # موفق
    REVERSED = "REVERSED"  # برگشت خورده
    TIMEOUT = "TIMEOUT"  # پاسخی از بانک دریافت نشد


class TransactionType(Enum):
    NORMAL = "NORMAL"  # انتقال وجه داخلی
    ACH = "ACH"  # انتقال وجه پایا
    RTGS = "RTGS"  # انتقال وجه ساتنا
    PAYMENT_BILL = "PAYMENT_BILL"  # پرداخت قبض
    REVERSE = "REVERSE"  # تراکنش بازگشت وجه
    PAYMENT_PAYMAN = "PAYMENT_PAYMAN"  # برداشت پیمان
    SETTLEMENT_PAYMAN = "SETTLEMENT_PAYMAN"  # تراکنش تسویه
    WALLET_BY = "WALLET_BY"  # تراکنش از اعتبار هدیه
    COMISSION_WITH_WITHDRAWAL_INSTATNT = (
        "COMISSION_WITH_WITHDRAWAL_INSTATNT"  # تراکنش آنی با کارمزد
    )
    WITHDRAWAL_INSTANT = "WITHDRAWAL_INSTANT"  # تراکنش آنی


@dataclass
class PaymanReportTransactionResponse:
    commission_amount: Decimal = 0
    currency: str = "IRR"
    description: str = ""
    destination_bank: Optional["PaymanBankCode"] = None
    reference_id: str = field(default_factory=lambda: str(uuid4()))
    source_bank: Optional["PaymanBankCode"] = None
    status: Optional["TransactionStatus"] = None
    trace_id: Optional[str] = None
    transaction_amount: Optional[Decimal] = None
    payman_id: Optional[str] = None
    transaction_type: Optional["TransactionType"] = None
    date_server: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    )
    date_client: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    )


@dataclass
class PaymanPayDetail:
    pass


@dataclass
class PaymanPayResponse:
    reference_id: str = field(
        default_factory=lambda: str(uuid4())
    )  # شماره پیگیری تراکنش
    trace_id: str = "{{jsonPath request.body '$.trace_id'}}"  # شماره پیگیری موسسه
    transaction_amount: str = "{{jsonPath request.body '$.amount'}}"  # تراکنش مبلغ
    transaction_time: datetime = field(
        default_factory=lambda: datetime.now().timestamp()
    )  # تراکنش زمان (Epoch تبدیل به datetime)
    batch_id: int = field(
        default_factory=lambda: random.randint(10000000, 1000000000)
    )  # تراکنش دسته (Long -> int in Python)
    commission_amount: Decimal = 0  # تراکنش کارمزد
    status: PaymanPayTransactionStatus = PaymanPayTransactionStatus.SUCCEED.value
    # وضعیت تراکنش (Enum Status جدول)
    details: List[PaymanPayDetail] = None

    def __post_init__(self):
        if self.details is None:
            self.details = [
                PaymanPayDetail(
                    reference_id=self.reference_id,
                    transaction_time=self.transaction_time,
                    status=self.status,
                ).__dict__
            ]


@dataclass
class PaymanPayDetail:
    reference_id: str = field(
        default_factory=lambda: str(uuid4())
    )  # شماره پیگیری تراکنش
    trace_id: str = "{{jsonPath request.body '$.trace_id'}}"  # From request
    amount: Decimal = "{{jsonPath request.body '$.amount'}}"  # Total amount
    transaction_time: datetime = None  # تراکنش زمان (Epoch تبدیل به datetime)
    transaction_detail_type: TransactionType = (
        TransactionType.NORMAL.value
    )  # e.g., MAIN
    status: PaymanPayTransactionStatus = None  # Enum


@dataclass
class PaymanPayTraceResponse:
    currency: str = "IRR"  # ارز
    description: Optional[str] = None  # شرح تراکنش
    destination_bank: Optional[PaymanBankCode] = None  # مقصد بانک
    destination_deposit: str = ""  # مقصد سپرده
    source_bank: Optional[PaymanBankCode] = None  # مبدا بانک
    source_deposit: str = ""  # مبدا سپرده
    transaction_type: str = field(
        default_factory=lambda: TransactionType.NORMAL
    )  # نوع تراکنش

    reference_id: str = field(
        default_factory=lambda: str(uuid.uuid4())
    )  # شماره پیگیری تراکنش
    trace_id: str = "{{jsonPath request.body '$.trace_id'}}"  # شماره پیگیری موسسه
    transaction_amount: Union[Decimal, str] = (
        "{{jsonPath request.body '$.amount'}}"  # مبلغ تراکنش
    )
    transaction_time: float = field(
        default_factory=lambda: datetime.now().timestamp()
    )  # زمان تراکنش (Epoch)
    batch_id: int = field(
        default_factory=lambda: random.randint(10000000, 1000000000)
    )  # دسته تراکنش
    commision_amount: Decimal = field(
        default_factory=lambda: Decimal(0)
    )  # کارمزد تراکنش
    status: str = field(
        default_factory=lambda: PaymanPayTransactionStatus.SUCCEED
    )  # وضعیت تراکنش
    bill_id: str = ""  # قبض شناسه
    pay_id: str = ""  # پرداخت شناسه


# these html codes were designed for callback url page to be shown a visual data.
CreateContractHtmlPageCode = (
    "<!DOCTYPE html>\n"
    "<html>\n"
    "<head>\n"
    "  <title>Callback Options</title>\n"
    "  <style>\n"
    "    a.button {\n"
    "      display: inline-block;\n"
    "      padding: 10px 15px;\n"
    "      margin: 5px;\n"
    "      font-size: 16px;\n"
    "      color: white;\n"
    "      background-color: #007BFF;\n"
    "      text-decoration: none;\n"
    "      border-radius: 5px;\n"
    "    }\n"
    "  </style>\n"
    "</head>\n"
    "<body>\n"
    "  <h2>Callback Actions</h2>\n"
    "\n"
    "  <p><strong>contract trace_id:</strong> {{request.query.trace_id.[0]}}</p>\n"
    "  <p><strong>redirect_url:</strong> {{request.query.redirect_url.[0]}}</p>\n"
    "  <p><strong>payman_code(trace_id + 000):</strong> {{request.query.trace_id.[0]}}000</p>\n"
    "  <p><strong>instruction:</strong> To call back to your host with any of these statuses, click in the one of these statuses and proceed...</p>\n"
    "\n"
    '  <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.trace_id.[0]}}000&status=CREATED">Created</a>\n'
    '  <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.trace_id.[0]}}000&status=Cancelled">Cancelled</a>\n'
    '  <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.trace_id.[0]}}000&status=InternalError&code=2035">InternalError</a>\n'
    '  <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.trace_id.[0]}}000&status=Timeout">Timeout</a>\n'
    "\n"
    "</body>\n"
    "</html>"
)

UpdateContractHtmlPageCode = """<!DOCTYPE html>
            <html>
            <head>
            <title>Callback Options</title>
            <style>
                a.button {
                display: inline-block;
                padding: 10px 15px;
                margin: 5px;
                font-size: 16px;
                color: white;
                background-color: #007BFF;
                text-decoration: none;
                border-radius: 5px;
                }
            </style>
            </head>
            <body>
            <h2>Callback Actions</h2>

            <p><strong>contract payman_id:</strong> {{request.query.payman_id.[0]}}</p>
            <p><strong>redirect_url:</strong> {{request.query.redirect_url.[0]}}</p>
            <p><strong>payman_code(payman_id - 1):</strong> {{request.query.payman_id.[0]}}</p>
            <p><strong>instruction:</strong> To call back to your host with any of these statuses, click in the one of these statuses and proceed...</p>

            <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.payman_id.[0]}}&status=Updated">Updated</a>
            <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.payman_id.[0]}}&status=Cancelled">Cancelled</a>
            <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.payman_id.[0]}}&status=InternalError&code=2035">InternalError</a>
            <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.payman_id.[0]}}&status=Timeout">Timeout</a>

            </body>
            </html>"""
