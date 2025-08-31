from clicker.client.ApiCall import ApiCall
import threading


class Cobank(ApiCall):
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if not self._initialized:
            super().__init__()
            self._initialized = True

    def get_deposit_info(self):
        try:
            return self.call(
                method="get",
                url="/cobank/deposit-info",
                expected_status_code=200,
            )
        except Exception as e:
            self.log.error("Failed to get /cobank/deposit-info")
            raise

    def get_card_deposit_info(self):
        try:
            return self.call(
                method="get", url="/cobank/card-deposit-info", expected_status_code=200
            )
        except Exception as e:
            self.log.error("Failed to get /cobank/card-deposit-info")
