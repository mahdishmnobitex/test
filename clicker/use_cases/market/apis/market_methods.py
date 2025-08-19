from clicker.client.base_service import BaseService
from clicker.client.service_registry import ServiceRegistry
from clicker.test_data.test_data import TestData
from decimal import Decimal
import threading
from dataclasses import dataclass


@dataclass
class Orderbook:
    """
    Create an Orderbook object

    :param last_update: Last update timestamp
    :param last_trade_price: Last trade price
    :param bids: List of bids
    :param asks: List of asks
    """

    last_update: int
    last_trade_price: Decimal
    bids: list
    asks: list

    def __post_init__(self):
        self.bids = [[Decimal(price), Decimal(amount)] for price, amount in self.bids]
        self.asks = [[Decimal(price), Decimal(amount)] for price, amount in self.asks]

    def __str__(self):
        return f"Orderbook: Last Update: {self.last_update}, Last Trade Price: {self.last_trade_price}, Bids: {self.bids}, Asks: {self.asks}"


class Market(BaseService):
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    data = TestData("market")
    test_data = data.get_test_data()

    def __init__(self):
        if not self._initialized:
            super().__init__()
            self.test_data = Market.test_data
            self._initialized = True

    def get_v3_orderbook(self, symbol) -> Orderbook:
        """
        This method gets orderbook
        """

        url = f"/v3/orderbook/{symbol}"
        method = "get"
        orderbook_data = self.call(
            method=method,
            url=url,
            assertion=True,
            expected_status_code=200,
            assertion_field="status",
            expected_assertion="ok",
            schema_validation=True,
        )
        response = orderbook_data.response_body
        orderbook = Orderbook(
            response["lastUpdate"],
            Decimal(response["lastTradePrice"]),
            response["bids"],
            response["asks"],
        )
        self.store("orderbook", orderbook)
        return orderbook

    def post_market_orders_add(
        self,
        price: Decimal,
        volume: Decimal,
        src: str,
        dst: str,
        order_type: str,
        execution: str,
    ) -> dict:
        """
        This method adds an order
        """
        url = "/market/orders/add"
        method = "post"
        body = {
            "type": order_type,
            "execution": execution,
            "srcCurrency": src,
            "dstCurrency": dst,
            "amount": str(volume),
            "price": str(price),
        }
        add_order_response = self.call(
            method=method,
            url=url,
            body=body,
            assertion=True,
            expected_status_code=200,
            assertion_field="status",
            expected_assertion="ok",
            schema_validation=True,
        )

        order_data = add_order_response.response_body
        self.store("order", order_data)
        return order_data

    def post_orders_list(self, status, page_size) -> dict:
        """
        This method gets all orders
        """
        url = f"/market/orders/list"
        method = "post"
        body = {"status": {status}, "details": 2, "pageSize": {page_size}}
        orders = self.call(
            method=method,
            url=url,
            body=body,
            assertion=True,
            expected_status_code=200,
            assertion_field="status",
            expected_assertion="ok",
            schema_validation=True,
        )
        order_list = orders.response_body
        self.store("order_list", order_list)
        return order_list

    def post_orders_status(self, order_id: int):
        url = "/market/orders/status"
        method = "post"
        body = {"id": order_id}
        order_status = self.call(
            method=method,
            url=url,
            body=body,
            assertion=True,
            expected_status_code=200,
            assertion_field="status",
            expected_assertion="ok",
        )
        return order_status.response_body

    @ServiceRegistry.expose()
    def calculate_n_usdt_amount(
        self,
        final_price: Decimal = Decimal(6),
    ):
        self.get_v3_orderbook(self.test_data.get("symbol"))
        last_price = self.retrieve("orderbook").last_trade_price
        precision = self.test_data.get("token_amount_precision")
        amount = round(final_price / last_price, precision)
        self.store("usdt_order_amount", amount)
        return amount

    @ServiceRegistry.expose()
    def add_n_usdt_market_order(self, order_type: str):

        last_trade_price = self.retrieve("orderbook").last_trade_price
        order_type = order_type
        order_amount = self.retrieve("usdt_order_amount")
        src = self.test_data.get("srcCurrency")
        dst = self.test_data.get("dstCurrency")
        self.log(
            "info",
            f"Adding {order_type} market order in {src}-{dst} V: {order_amount} P: {last_trade_price}",
        )
        market_order = self.post_market_orders_add(
            price=last_trade_price,
            volume=order_amount,
            src=src,
            dst=dst,
            order_type=order_type,
            execution="market",
        )
        order_id = market_order["order"]["id"]
        self.store("order_id", order_id)
        self.store("order_details", market_order)
        self.store("order_type", order_type)

    @ServiceRegistry.expose()
    def get_done_orders(self):
        self.post_orders_list(status="all", page_size=1)

    @ServiceRegistry.expose()
    def order_list_assertion(
        self,
        order_list: dict,
        order_id: int,
        price: Decimal,
        volume: Decimal,
        order_status: str,
        is_market: bool = False,
    ):
        try:
            orders = order_list["orders"]
            for order in orders:
                if order["id"] == order_id:
                    assert order["status"] == order_status
                    if not is_market:
                        assert Decimal(order["price"]) == price
                    assert Decimal(order["amount"]) == volume
                    return
                raise AssertionError
        except AssertionError as e:
            log_text = f"AssertionError: Order list assertion failed, OrderId: {order_id}, Expected status: {order_status}\nOrder list: {str(order_list)}"
            self.log("error", log_text)
            raise e
        except Exception as e:
            log_text = f"Exception: {e}"
            self.log("error", log_text)
            raise e

    @ServiceRegistry.expose()
    def get_order_details(self):
        self.log("info", "Retrieving order details")
        order_list = self.retrieve("order_list")
        self.store("total_price", Decimal(order_list["orders"][0]["totalPrice"]))
        self.store("matched_amount", Decimal(order_list["orders"][0]["matchedAmount"]))
        self.store("order_fee", Decimal(order_list["orders"][0]["fee"]))

    @ServiceRegistry.expose()
    def assert_added_market_order(self):
        self.order_list_assertion(
            order_list=self.retrieve("order_list"),
            order_id=self.retrieve("order_id"),
            price=self.retrieve("orderbook").last_trade_price,
            volume=self.retrieve("usdt_order_amount"),
            order_status="Done",
            is_market=True,
        )

    @ServiceRegistry.expose()
    def assert_balances_after_market_order(self):
        try:
            if self.retrieve("order_type") == "sell":
                assert self.retrieve(
                    "updated_src_wallet_balance", from_service="wallet"
                ).active_balance == (
                    self.retrieve(
                        "src_wallet_balance", from_service="wallet"
                    ).active_balance
                    - self.retrieve("matched_amount")
                )
                assert self.retrieve(
                    "updated_dst_wallet_balance", from_service="wallet"
                ).active_balance == (
                    self.retrieve(
                        "dst_wallet_balance", from_service="wallet"
                    ).active_balance
                    + self.retrieve("total_price")
                    - self.retrieve("order_fee")
                )
            elif self.retrieve("order_type") == "buy":
                assert self.retrieve(
                    "updated_src_wallet_balance", from_service="wallet"
                ).active_balance == (
                    self.retrieve(
                        "src_wallet_balance", from_service="wallet"
                    ).active_balance
                    + self.retrieve("matched_amount")
                    - self.retrieve("order_fee")
                )
                assert self.retrieve(
                    "updated_dst_wallet_balance", from_service="wallet"
                ).active_balance == (
                    self.retrieve(
                        "dst_wallet_balance", from_service="wallet"
                    ).active_balance
                    - self.retrieve("total_price")
                )
            else:
                raise ValueError("Can't get order_type")
        except AssertionError as e:
            log_text = f"AssertionError: Balances do not match,\nBefore: src: {str(self.retrieve("src_wallet_balance", from_service="Wallet"))}, dst: {str(self.retrieve("dst_wallet_balance", from_service="Wallet"))}\nAfter:  src: {str(self.retrieve("updated_src_wallet_balance", from_service="Wallet"))}, dst: {str(self.retrieve("updated_dst_wallet_balance", from_service="Wallet"))}\nTotal Order Price: {self.retrieve("total_price")}, Order Volume: {self.retrieve("matched_amount")}"
            self.log("error", log_text)
            raise e
        except Exception as e:
            log_text = f"Exception: {e}"
            self.log("error", log_text)
            raise e

    @ServiceRegistry.expose()
    def check_if_order_is_matched(self, order_id: int = None):
        self.log("debug", "Checking if order is matched")
        if not order_id:
            order_id = self.retrieve("order_id")
        order_details = self.post_orders_status(order_id)
        self.log("debug", f"Order details: {order_details}")
        if order_details["order"]["status"] == "Done":
            self.log("info", f"Order {order_id} is matched")
            return True
        self.log("info", f"Order {order_id} is not matched")
        return False
