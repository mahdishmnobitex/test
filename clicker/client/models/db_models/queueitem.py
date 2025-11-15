from dataclasses import dataclass
from typing import Optional
from enum import Enum
from clicker.client.ApiCall import ApiCall


class FeatureFlagsEnum(Enum):
    PORTFOLIO = (0, "portfolio", "Portfolio")
    PRICE_ALERT = (1, "price_alert", "PriceAlert")
    XCHANGE = (2, "xchange", "Xchange")
    STOP_LOSS = (3, "stop_loss", "StopLoss")
    NEW_COINS = (4, "new_coins", "NewCoins")
    GIFT_CARD = (5, "gift_card", "GiftCard")
    OCO = (6, "oco", "OCO")
    SHORT_SELL = (7, "short_sell", "ShortSell")
    TICKETING = (8, "ticketing", "Ticketing")
    CONVERT = (9, "convert", "Convert")
    LIQUIDITY_POOL = (10, "liquidity_pool", "LiquidityPool")
    STAKING = (11, "staking", "Staking")
    VANDAR_DEPOSIT = (12, "vandar_deposit", "VandarDeposit")
    VANDAR_WITHDRAW = (13, "vandar_withdraw", "VandarWithdraw")
    VIP_CREDIT = (14, "vip_credit", "VipCredit")
    LEVERAGE = (15, "leverage", "Leverage")
    BOT_TRANSACTIONS = (16, "bot_transactions", "BotTransactions")
    LONG_BUY = (17, "long_buy", "LongBuy")
    SOCIAL_TRADING_LEADERSHIP = (
        18,
        "social_trading_leadership",
        "SocialTradingLeadership",
    )
    SOCIAL_TRADING_SUBSCRIBER = (
        19,
        "social_trading_subscriber",
        "SocialTradingSubscriber",
    )
    JIBIT_PIP = (20, "jibit_pip", "JibitPIP")
    CONVERT2 = (21, "convert2", "Convert2")
    ASSET_BACKED_CREDIT = (22, "asset_backed_credit", "AssetBackedCredit")
    V2_CONVERT = (23, "v2_convert", "V2Convert")
    DIRECT_DEBIT = (24, "direct_debit", "DirectDebit")
    ABC_LOAN = (25, "abc_loan", "AssetBackedCreditLoan")
    NOBITEX_JIBIT_IDEPOSIT = (26, "nobitex_jibit_ideposit", "NobitexJibitIDeposit")
    MINER = (27, "miner", "Miner")
    ABC_DEBIT = (28, "abc_debit", "ABC_Debit")
    COBANK = (29, "cobank", "CorporateBanking")
    COBANK_CARDS = (30, "cobank_cards", "CobankCards")
    BANK_MANUAL_DEPOSIT = (31, "bank_manual_deposit", "BankManualDeposit")
    V2_ADD_BANK = (32, "v2_add_bank", "V2AddBank")
    V2_RIAL_WITHDRAW = (33, "v2_rial_withdraw", "V2RialWithdraw")
    V2_COIN_WITHDRAW = (34, "v2_coin_withdraw", "V2CoinWithdraw")
    V2_COIN_DEPOSIT = (35, "v2_coin_deposit", "V2CoinDeposit")
    WALLET_WITH_TX_ADJUSTED = (36, "wallet-with-tx-adjusted", "WalletWithTxAdjusted")
    DIFF_CLAIM = (37, "diff_claim", "DiffClaim")
    TX_FULL_HISTORY = (38, "tx_full_history", "TransactionFullHistory")
    LIMITED_ACCESS_DEPOSIT = (39, "limited_access_deposit", "LimitedAccessDeposit")
    LIMITED_ACCESS_WITHDRAW = (40, "limited_access_withdraw", "LimitedAccessWithdraw")
    COBANK_WITHDRAW = (41, "cobank_withdraw", "CobankWithdraw")
    NOBIFI_NAV = (42, "nobifi_nav", "NobifiNavigationMenu")
    AUTO_EARN = (43, "auto_earn", "AutoEarn")
    LEVERAGE_10X = (44, "leverage_10x", "Leverage10x")
    ABC_LENDING = (45, "abc_lending", "ABC_LENDING")
    WITHDRAW_GATEWAY = (46, "withdraw_gateway", "WithdrawGateway")

    @property
    def id(self):
        return self.value[0]

    @property
    def code(self):
        return self.value[1]

    @property
    def label(self):
        return self.value[2]


class FeatureFlagStatusEnum(Enum):
    WAITING = (0, "waiting", "Waiting")
    DONE = (1, "done", "Done")
    FAILED = (2, "failed", "Failed")

    @property
    def id(self):
        return self.value[0]

    @property
    def code(self):
        return self.value[1]

    @property
    def label(self):
        return self.value[2]


@dataclass
class QueueItem:
    id: int
    feature: int
    status: int
    user_id: int


def fetch_user_feature_queue_item_id(key: FeatureFlagsEnum, user_id: int) -> QueueItem:
    query = f"""
        SELECT id, feature, status, user_id
        FROM features_queueitem
        WHERE user_id = {user_id} AND feature = {key.id}
        LIMIT 1
    """
    record = ApiCall().execute_sql_query(query)[0]
    return QueueItem(**record)
