from clicker.client.ApiCall import ApiCall
from clicker.test_data.test_data import TestData
from decimal import Decimal
from clicker.use_cases.TestState import state


class WalletObject:
    def __init__(
        self, active_balance: Decimal, blocked_balance: Decimal, currency: str
    ):
        self.currency = currency
        self.active_balance = active_balance
        self.blocked_balance = blocked_balance

    def __str__(self):
        return f"Wallet: Currency: {self.currency}, Active Balance: {self.active_balance}, Blocked Balance: {self.blocked_balance}"


class Wallet(ApiCall):
    data = TestData("wallet")
    test_data = data.get_test_data()

    def __init__(self):
        super().__init__()
        self.test_data = Wallet.test_data

    def post_wallet_list(self, wallet_type: str) -> dict:
        """
        This method gets user wallets
        """
        url = f"/users/wallets/list?type={wallet_type}"
        method = "post"
        wallet_balance = self.call(
            method=method,
            url=url,
            assertion=True,
            expected_status_code=200,
            assertion_field="status",
            expected_assertion="ok",
            schema_validation=True,
        )
        wallet_data = wallet_balance.response_body
        state.set_state("wallets", wallet_data)
        return wallet_data

    def get_src_dst_balance(self) -> tuple[WalletObject | None, WalletObject | None]:
        wallets = state.get_state("wallets")
        src = self.test_data.get("order_testing_src")
        dst = self.test_data.get("order_testing_dst")
        src_wallet = None
        dst_wallet = None
        for wallet in wallets["wallets"]:
            if wallet["currency"] == src:
                src_wallet = WalletObject(
                    Decimal(wallet["activeBalance"]),
                    Decimal(wallet["blockedBalance"]),
                    src,
                )
            elif wallet["currency"] == dst:
                dst_wallet = WalletObject(
                    Decimal(wallet["activeBalance"]),
                    Decimal(wallet["blockedBalance"]),
                    dst,
                )
        if state.get_state("src_wallet_balance") and state.get_state(
            "dst_wallet_balance"
        ):
            state.set_state("updated_src_wallet_balance", src_wallet)
            state.set_state("updated_dst_wallet_balance", dst_wallet)
            return src_wallet, dst_wallet
        state.set_state("src_wallet_balance", src_wallet)
        state.set_state("dst_wallet_balance", dst_wallet)
        return src_wallet, dst_wallet

    def get_spot_wallets(self):
        self.post_wallet_list("spot")
