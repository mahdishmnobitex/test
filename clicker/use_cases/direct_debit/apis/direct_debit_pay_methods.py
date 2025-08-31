from clicker.client.ApiCall import ApiCall
from .exceptions import NotFoundError
from clicker.use_cases.direct_debit.apis.models import (
    DirectDebitPaymanStatus,
)
from clicker.use_cases.direct_debit.apis.direct_debit_payman_methods import (
    DirectDebitPayman,
)
from clicker.test_data.test_data import TestData
import threading


class DirectDebitPay(ApiCall):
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
            self._check_and_read_test_data_fixture()

    def _check_and_read_test_data_fixture(self):
        pass

    def _create_direct_deposit(self, contract_trace_id: str, amount: int) -> str:
        p = DirectDebitPayman()
        try:
            contract_id = p._fetch_contract_id(
                trace_id=contract_trace_id,
                expected_status=DirectDebitPaymanStatus.ACTIVE.value,
            )
        except Exception as e:
            self.log(
                "ERROR",
                f"Failed to fetch contract ID for trace_id '{contract_trace_id}'. {e}",
            )
            raise e

        if not contract_id:
            self.log(
                "WARNING",
                f"No active contract found for trace_id '{contract_trace_id}'. {e}",
            )
            return ""

        try:
            return self.call(
                method="post",
                body={"contract": contract_id, "amount": amount},
                url="/direct-debit/deposit",
                assertion=True,
                expected_status_code=200,
                assertion_field="status",
                expected_assertion="ok",
            ).response_body["deposit"]["traceID"]
        except Exception as e:
            self.log(
                "ERROR",
                f"Failed to fetch contract ID for trace_id '{contract_trace_id}'. {e}",
            )
            raise e
