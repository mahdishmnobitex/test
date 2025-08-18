from datetime import datetime, timedelta
from .exceptions import NotFoundError, NotExecuted
from clicker.use_cases.direct_debit.apis.models import (
    DirectDebitPaymanStatus,
    DirectDebitPaymanChangeStatus,
    PaymanCreationCallbackStatus,
)
from clicker.client.base_service import BaseService
from clicker.test_data.test_data import TestData
import requests
import threading

"""
Guide for Payman contract attributes:
If contract_trace_id is '1' (string), then:
- contract_payment_code is always '1000' (with three zeros)
- contract_payman_id is '10001' (with four zeros)
This config is set in the Payman Wiremock server.
"""


class DirectDebitPayman(BaseService):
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
        super().__init__()
        self._initialized = True
        self._check_and_read_test_data_fixture()
        return

    def _check_and_read_test_data_fixture(self):
        self.direct_debit_banks = TestData("direct_debit_banks").get_test_data()
        active_banks = self._get_banks()
        for bank in self.direct_debit_banks:
            if bank not in active_banks:
                raise NotFoundError(
                    field="Banks",
                    message=f"Direct-Debit Banks fixture has been changed, bank id: {bank.get("id")}",
                )

    def _get_banks(self, beActive: bool = None):
        try:
            banks = self.call(
                method="get",
                url="/direct-debit/banks",
                assertion=True,
                expected_status_code=200,
                assertion_field="status",
                expected_assertion="ok",
            ).response_body["banks"]
            return [b for b in banks if b["isActive"]] if beActive else banks
        except Exception as e:
            self.log("ERROR", f"Failed to call Get Active Banks API. {e}")

    def _get_contracts(
        self, status: DirectDebitPaymanStatus = DirectDebitPaymanStatus.ACTIVE.value
    ):
        try:
            return self.call(
                method="get",
                url="/direct-debit/contracts",
                assertion=True,
                expected_status_code=200,
                assertion_field="status",
                expected_assertion="ok",
                params={"status": status},
                authentication=True,
            ).response_body["contracts"]
        except Exception as e:
            self.log("ERROR", f"Failed to call Get Contracts API. {e}")
            raise

    def _create_contract(
        self,
        target_contract_status: PaymanCreationCallbackStatus = PaymanCreationCallbackStatus.CREATED.value,
        dailyMaxTransactionCount: int = 5,
        maxTransactionAmount: int = 100000,
    ) -> str:
        bank_ids_without_contract = self._find_banks_without_contract()
        if not bank_ids_without_contract:
            raise NotFoundError(
                field="Active Bank",
                message="No active bank without a contract was found to create a new contract.",
            )
        try:
            response = self.call(
                method="post",
                url="/direct-debit/contracts/create",
                assertion=True,
                expected_status_code=200,
                assertion_field="status",
                expected_assertion="ok",
                body={
                    "bankId": bank_ids_without_contract[0],
                    "dailyMaxTransactionCount": dailyMaxTransactionCount,
                    "maxTransactionAmount": maxTransactionAmount,
                    "toDate": f"{datetime.now().date() +timedelta(days=90)}",
                },
            )
            location = response.response_body.get("location")
            if not location:
                raise ValueError(
                    "Missing 'location' header in create contract response. WireMock may be down!"
                )
        except Exception as e:
            self.log("ERROR", f"Failed to call Create Contract API. {e}")
            raise

        try:
            callback_url = self._payman_page_parser(requests.get(location).text)
        except ValueError as e:
            self.log("WARNING", f"Wiremock create contract page may not exist: {e}")
            callback_url = {}
        except Exception as e:
            self.log("ERROR", f"Failed to parse payman page. {e}")
            raise

        try:
            callback = callback_url.get(target_contract_status)
            if not callback:
                raise ValueError(
                    f"No callback URL found for status '{target_contract_status}'"
                )
            self.call(
                method="get",
                url=callback,
                assertion=True,
                expected_status_code=200,
            )
        except Exception as e:
            self.log("ERROR", f"Contract creation callback failed. {e}")
            raise

        try:
            trace_id = callback_url.get("trace_id")
            if not trace_id:
                raise ValueError("trace_id missing in callback_url")
            return self._fetch_contract_id(trace_id, target_contract_status)
        except Exception as e:
            self.log("ERROR", f"Failed to fetch contract ID. {e}")
            raise

    def _change_contract_status(
        self, id: int, new_status: DirectDebitPaymanChangeStatus
    ) -> int:
        try:
            response = self.call(
                method="post",
                url=f"/direct-debit/contracts/{id}",
                assertion=True,
                expected_status_code=200,
                assertion_field="status",
                expected_assertion="ok",
                body={
                    "newStatus": new_status,
                },
            ).response_body
        except Exception as e:
            self.log("ERROR", f"Failed to call contract status change API. {e}")
            raise

        try:
            contract = response.get("contract")
            if (
                contract
                and contract.get("id") == id
                and contract.get("status")
                == DirectDebitPaymanChangeStatus.map_with_payman_status(
                    DirectDebitPaymanChangeStatus(new_status).value
                )
            ):
                return id
            else:
                raise NotExecuted(
                    field="contract change status",
                    message="Contract status did not update as expected.",
                )
        except Exception as e:
            raise NotExecuted(
                field="contract change status",
                message="Unexpected response structure or failure in validation.",
            )

    def _fetch_contract_id(
        self, trace_id: str, expected_status: DirectDebitPaymanStatus = None
    ) -> int:
        for attempt in range(3):
            try:

                contracts = self._get_contracts(expected_status)
                for contract in contracts:
                    if contract.get("contractCode") == f"{trace_id}000":
                        return contract["id"]
            except Exception as e:
                self.log(
                    "WARNING", f"Attempt {attempt + 1}: Failed to fetch contracts. {e}"
                )

        raise ValueError(
            f"Contract with trace ID '{trace_id}' not found or not created."
        )

    def _payman_page_parser(self, html):
        result = {}
        trace_id = ""
        parts = html.split("<a ")
        for part in parts:
            if 'class="button"' in part:
                # Extract href value
                href_start = part.find('href="') + len('href="')
                href_end = part.find('"', href_start)
                href = part[href_start:href_end]

                # Extract inner text before </a>
                text_start = part.find(">") + 1
                text_end = part.find("</a>", text_start)
                text = part[text_start:text_end].strip()

                trace_start = href.find("/contracts/") + len("/contracts/")
                trace_end = href.find("/callback", trace_start)
                trace_id = href[trace_start:trace_end]

                result[text] = href.replace(self.base_url, "")

        result["trace_id"] = trace_id
        return result

    def _find_banks_without_contract(self) -> dict:
        active_banks = self._get_banks()
        contracts = self._get_contracts(status=DirectDebitPaymanStatus.ACTIVE.value)
        contracts.extend(
            self._get_contracts(status=DirectDebitPaymanStatus.INITIALIZING.value)
        )
        contracts_bank_ids = [item["bank"]["id"] for item in contracts]
        bank_ids_without_contract = [
            bank["id"] for bank in active_banks if bank["id"] not in contracts_bank_ids
        ]
        return bank_ids_without_contract

    def _cancell_all_contracts(self):
        for payman in self._get_contracts(DirectDebitPaymanStatus.ACTIVE.value):
            self._change_contract_status(
                payman["id"], DirectDebitPaymanChangeStatus.CANCELLED.value
            )
