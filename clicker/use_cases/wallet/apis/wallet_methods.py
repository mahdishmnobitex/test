from clicker.client.base_service import BaseService
from clicker.client.service_registry import ServiceRegistry
from clicker.test_data.test_data import TestData
from decimal import Decimal
import threading
from dataclasses import dataclass


@dataclass
class WalletObject:
    """
    Attributes:
        active_balance (Decimal): Represents the available balance that can be used.
        blocked_balance (Decimal): Represents the balance that is currently blocked
        balance (Decimal): Represents the total balance of the wallet, including
            both active and blocked balances.
        currency (str): The wallet currency
    """

    active_balance: Decimal
    blocked_balance: Decimal
    balance: Decimal
    currency: str

    def __str__(self):
        return f"Wallet: Currency: {self.currency}, Balance: {self.balance}, Active Balance: {self.active_balance}, Blocked Balance: {self.blocked_balance}"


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
        method = "get"
        wallet_balance = self.call(
            method=method,
            url=url,
            assertion=True,
            expected_status_code=200,
            assertion_field="status",
            expected_assertion="ok",
            schema_validation=False,
        )
        wallet_data = wallet_balance.response_body
        self.store(f"{wallet_type}_wallets", wallet_data)
        return wallet_data

    def post_wallet_transfer(
        self, amount: Decimal, currency: str, src_wallet_type: str, dst_wallet_type: str
    ) -> dict:
        """
        This method gets user wallets
        """
        url = f"/wallets/transfer"
        method = "post"
        body = {
            "currency": currency,
            "amount": str(amount),
            "src": src_wallet_type,
            "dst": dst_wallet_type,
        }
        wallet_transfer = self.call(
            method=method,
            url=url,
            body=body,
            assertion=True,
            expected_status_code=200,
            assertion_field="status",
            expected_assertion="ok",
            schema_validation=False,
        )
        transfer_data = wallet_transfer.response_body
        src_wallet_data = transfer_data.get("srcWallet", None)
        dst_wallet_data = transfer_data.get("dstWallet", None)
        src_wallet = WalletObject(
            src_wallet_data["activeBalance"],
            src_wallet_data["blockedBalance"],
            src_wallet_data["balance"],
            src_wallet_data["currency"],
        )
        dst_wallet = WalletObject(
            dst_wallet_data["activeBalance"],
            dst_wallet_data["blockedBalance"],
            dst_wallet_data["balance"],
            dst_wallet_data["currency"],
        )
        self.store("src_transfer_wallet", src_wallet)
        self.store("dst_transfer_wallet", dst_wallet)
        return transfer_data

    @ServiceRegistry.expose()
    def get_src_dst_balance(self) -> tuple[WalletObject | None, WalletObject | None]:
        wallets = self.retrieve("spot_wallets")
        src = self.test_data.get("order_testing_src")
        dst = self.test_data.get("order_testing_dst")
        src_wallet = None
        dst_wallet = None
        for wallet in wallets["wallets"]:
            if wallet["currency"] == src:
                src_wallet = WalletObject(
                    Decimal(wallet["activeBalance"]),
                    Decimal(wallet["blockedBalance"]),
                    Decimal(wallet["balance"]),
                    src,
                )
            elif wallet["currency"] == dst:
                dst_wallet = WalletObject(
                    Decimal(wallet["activeBalance"]),
                    Decimal(wallet["blockedBalance"]),
                    Decimal(wallet["balance"]),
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
        return self.post_wallet_list("spot")

    @ServiceRegistry.expose()
    def get_margin_wallets(self):
        return self.post_wallet_list("margin")

    def get_wallet_detail(self, currency: str, wallets) -> WalletObject:
        if not wallets:
            wallets = self.retrieve("wallets")
        for wallet in wallets["wallets"]:
            if wallet["currency"] == currency:
                wallet_data = WalletObject(
                    Decimal(wallet["activeBalance"]),
                    Decimal(wallet["blockedBalance"]),
                    Decimal(wallet["balance"]),
                    currency,
                )
                self.store(f"{currency}_wallet_detail", wallet_data)
                return wallet_data
        raise ValueError(
            f"Wallet with currency '{currency}' not found in wallets, Wallet list: {wallets}"
        )

    @ServiceRegistry.expose()
    def transfer_between_wallets(self, src_wallet_type: str, dst_wallet_type: str):
        currency = self.test_data.get("transfer_currency")
        amount = self.test_data.get("transfer_amount")
        transfer_data = self.post_wallet_transfer(
            amount, currency, src_wallet_type, dst_wallet_type
        )
        return transfer_data

    @ServiceRegistry.expose()
    def get_wallet_balances_for_transfer(
        self, source_wallet_type, destination_wallet_type
    ) -> None:
        def get_wallets(name: str) -> list:
            return self.retrieve(f"{name}_wallets")

        currency = self.test_data.get("transfer_currency")
        source_baseline_exists = self.key_exists(f"source_transfer_{currency}_wallet")
        destination_baseline_exists = self.key_exists(
            f"destination_transfer_{currency}_wallet"
        )

        src_wallets = get_wallets(source_wallet_type)
        dst_wallets = get_wallets(destination_wallet_type)

        src_detail = self.get_wallet_detail(currency, src_wallets)
        dst_detail = self.get_wallet_detail(currency, dst_wallets)

        if source_baseline_exists:
            self.store(f"updated_source_transfer_{currency}_wallet", src_detail)
        else:
            self.store(f"source_transfer_{currency}_wallet", src_detail)

        if destination_baseline_exists:
            self.store(f"updated_destination_transfer_{currency}_wallet", dst_detail)
        else:
            self.store(f"destination_transfer_{currency}_wallet", dst_detail)

    @ServiceRegistry.expose()
    def verify_wallet_balances_after_transfer(self):
        currency = self.test_data.get("transfer_currency")
        amount = Decimal(str(self.test_data.get("transfer_amount")))
        before_transfer_source_wallet = self.retrieve(
            f"source_transfer_{currency}_wallet"
        )
        before_transfer_destination_wallet = self.retrieve(
            f"destination_transfer_{currency}_wallet"
        )
        after_transfer_source_wallet = self.retrieve(
            f"updated_source_transfer_{currency}_wallet"
        )
        after_transfer_destination_wallet = self.retrieve(
            f"updated_destination_transfer_{currency}_wallet"
        )
        if (
            not before_transfer_source_wallet
            or not before_transfer_destination_wallet
            or not after_transfer_source_wallet
            or not after_transfer_destination_wallet
        ):
            raise ValueError("Wallet data are not valid")
        try:
            assert (
                after_transfer_source_wallet.active_balance
                == before_transfer_source_wallet.active_balance - amount
            )
            assert (
                after_transfer_destination_wallet.active_balance
                == before_transfer_destination_wallet.active_balance + amount
            )
            self.log("info", "Balances match")
        except AssertionError as e:
            self.log(
                "error",
                f"Balances do not match, Source Wallet before transfer: {before_transfer_source_wallet.active_balance} - Destination Wallet before transfer {before_transfer_destination_wallet} - Source Wallet After Transfer {after_transfer_source_wallet} - Destination Wallet After Transfer {after_transfer_destination_wallet}",
            )
            raise e

        except Exception as e:
            self.log("error", f"Unexpected error: {e}")
            raise e
