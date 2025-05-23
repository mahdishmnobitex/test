from clicker.client.ApiCall import ApiCall
from clicker.test_data.test_data import TestData
from decimal import Decimal
from clicker.use_cases.TestState import state


class Orderbook:
    def __init__(
        self,
        last_update: int,
        last_trade_price: Decimal,
        bids: list,
        asks: list,
    ):
        """
        Create an Orderbook object

        :param last_update: Last update timestamp
        :param last_trade_price: Last trade price
        :param bids: List of bids
        :param asks: List of asks
        """
        self.last_update = last_update
        self.lastTradePrice = last_trade_price
        self.bids = bids
        self.asks = asks

    def __str__(self):
        return f"Orderbook: Last Update: {self.last_update}, Last Trade Price: {self.lastTradePrice}, Bids: {self.bids}, Asks: {self.asks}"


class Market(ApiCall):
    data = TestData("market")
    test_data = data.get_test_data()

    def __init__(self):
        super().__init__()
        self.test_data = Market.test_data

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
        state.set_state("orderbook", orderbook)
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
        state.set_state("order", order_data)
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
        state.set_state("order_list", order_list)
        return order_list

    def calculate_6_usdt_amount(
        self,
        last_price: Decimal | None = None,
        precision: int | None = None,
        final_price: Decimal = Decimal(6),
    ):
        self.get_v3_orderbook(self.test_data.get("symbol"))
        if last_price is None:
            last_price = state.get_state("orderbook").lastTradePrice
        if precision is None:
            precision = self.test_data.get("token_amount_precision")
        amount = round(final_price / last_price, precision)
        state.set_state("6usdt_order_amount", amount)
        return amount

    def add_6_usdt_market_order(self, order_type: str):
        last_trade_price = state.get_state("orderbook").lastTradePrice
        order_type = order_type
        order_amount = state.get_state("6usdt_order_amount")
        src = self.test_data.get("srcCurrency")
        dst = self.test_data.get("dstCurrency")
        market_order = self.post_market_orders_add(
            price=last_trade_price,
            volume=order_amount,
            src=src,
            dst=dst,
            order_type=order_type,
            execution="market",
        )
        order_id = market_order["order"]["id"]
        state.set_state("order_id", order_id)
        state.set_state("order_details", market_order)

    def get_done_orders(self):
        self.post_orders_list(status="all", page_size=1)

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

    @staticmethod
    def get_order_details():
        order_list = state.get_state("order_list")
        state.set_state("total_price", order_list["orders"][0]["totalPrice"])
        state.set_state(
            "matched_amount", Decimal(order_list["orders"][0]["matchedAmount"])
        )
        state.set_state("order_fee", Decimal(order_list["orders"][0]["fee"]))

    def assert_added_market_order(self):
        self.order_list_assertion(
            order_list=state.get_state("order_list"),
            order_id=state.get_state("order_id"),
            price=state.get_state("lastTradePrice"),
            volume=state.get_state("6usdt_order_amount"),
            order_status="Done",
            is_market=True,
        )

    def assert_balances_after_market_order(self):
        try:
            if state.get_state("order_type") == "sell":
                assert state.get_state("updated_src_wallet_balance").active_balance == (
                    state.get_state("src_wallet_balance").active_balance
                    - state.get_state("matched_amount")
                )
                assert state.get_state("updated_dst_wallet_balance").active_balance == (
                    state.get_state("dst_wallet_balance").active_balance
                    + state.get_state("total_price")
                    - state.get_state("order_fee")
                )
            elif state.get_state("order_type") == "buy":
                assert state.get_state("updated_src_wallet_balance").active_balance == (
                    state.get_state("src_wallet_balance").active_balance
                    + state.get_state("matched_amount")
                    - state.get_state("order_fee")
                )
                assert state.get_state("updated_dst_wallet_balance").active_balance == (
                    state.get_state("dst_wallet_balance").active_balance
                    - state.get_state("total_price")
                )
        except AssertionError as e:
            log_text = f"AssertionError: Balances do not match,\nBefore: src: {str(state.get_state("src_wallet_balance"))}, dst: {str(state.get_state("dst_wallet_balance"))}\nAfter:  src: {str(state.get_state("updated_src_wallet_balance"))}, dst: {str(state.get_state("updated_dst_wallet_balance"))}\nTotal Order Price: {state.get_state("total_price")}, Order Volume: {state.get_state("matched_amount")}"
            self.log("error", log_text)
            raise e
        except Exception as e:
            log_text = f"Exception: {e}"
            self.log("error", log_text)
            raise e
