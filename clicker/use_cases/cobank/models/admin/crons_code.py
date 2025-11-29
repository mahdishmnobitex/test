from enum import Enum


class CobankCronCodeNames(Enum):
    RefreshTokenCron = "cobank.refresh_tokens"
    GetStatementsCron = "cobank.get_statements"
    GetDailyStatementsCron = "cobank.get_daily_statements"
    GetAccountsCron = "cobank.get_accounts"
    SettleDepositsCron = "cobank.settle_deposits"
    SettlePendingDepositsAutomaticallyCron = ""
    GetCardsCron = "cobank.automatic_settle_pending_deposits"
    RefundRequestsHandlerCron = "cobank.send_to_provider_refund_requests"
    RefundInquiryRequestsHandlerCron = "cobank.inquiry_from_provider_refund_requests"
    RefreshJibitTokenCron = "cobank.jibit.refresh_tokens"
    CobankTransferDiffCron = "cobank.update_cobank_transfers"
    SettleWithdrawRequestsCron = "cobank.settle_withdraw_requests"
    UpdateSettlementsCron = "cobank.update_settlements"
