from enum import Enum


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
