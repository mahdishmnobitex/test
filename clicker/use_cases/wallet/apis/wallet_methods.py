from clicker.client.base_service import BaseService
from clicker.client.service_registry import ServiceRegistry
from clicker.test_data.test_data import TestData
from decimal import Decimal
import threading
from dataclasses import dataclass


@dataclass
class WalletObject:
    active_balance: Decimal
    blocked_balance: Decimal
    currency: str

    def __str__(self):
        return f"Wallet: Currency: {self.currency}, Active Balance: {self.active_balance}, Blocked Balance: {self.blocked_balance}"


class Wallet(BaseService):
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    data = TestData("wallet")
    test_data = data.get_test_data()

    def __init__(self):
        if not self._initialized:
            super().__init__()
            self.test_data = Wallet.test_data
            self._initialized = True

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
        self.store("wallets", wallet_data)
        return wallet_data

    @ServiceRegistry.expose()
    def get_src_dst_balance(self) -> tuple[WalletObject | None, WalletObject | None]:
        wallets = self.retrieve("wallets")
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
        if not self.retrieve("src_wallet_balance") and not self.retrieve(
            "dst_wallet_balance"
        ):
            self.store("src_wallet_balance", src_wallet)
            self.store("dst_wallet_balance", dst_wallet)
            return src_wallet, dst_wallet
        self.store("updated_src_wallet_balance", src_wallet)
        self.store("updated_dst_wallet_balance", dst_wallet)
        return src_wallet, dst_wallet

    @ServiceRegistry.expose()
    def get_spot_wallets(self):
        self.post_wallet_list("spot")
