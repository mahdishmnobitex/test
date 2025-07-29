from clicker.client.ApiCall import ApiCall
from datetime import datetime, timedelta
import requests, logging
from enum import Enum
from .exceptions import NotFoundError, NotExecuted

"""
Guide for Payman contract attributes:
If contract_trace_id is '1' (string), then:
- contract_payment_code is always '1000' (with three zeros)
- contract_payman_id is '10001' (with four zeros)
This config is set in the Payman Wiremock server.
"""
# todo: add beetter error  handling


class DirectDebitPaymanStatus(Enum):
    CREATED = "Created"
    INITIALIZING = "Initializing"
    ACTIVE = "Active"
    WAITING_FOR_CONFIRM = "Waiting_for_confirm"
    CANCELLED = "Cancelled"
    EXPIRED = "Expired"
    FAILED = "Failed"
    DEACTIVE = "Deactive"
    WAITING_FOR_UPDATE = "Waiting_for_update"
    REPLACED = "Replaced"


class DirectDebitPaymanChangeStatus(Enum):
    ACTIVE = "active"
    DEACTIVE = "deactive"
    CANCELLED = "cancelled"

    @staticmethod
    def map_with_payman_status(status) -> DirectDebitPaymanStatus:
        if status == DirectDebitPaymanChangeStatus.ACTIVE.value:
            return DirectDebitPaymanStatus.ACTIVE.value
        elif status == DirectDebitPaymanChangeStatus.DEACTIVE.value:
            return DirectDebitPaymanStatus.DEACTIVE.value
        elif status == DirectDebitPaymanChangeStatus.CANCELLED.value:
            return DirectDebitPaymanStatus.CANCELLED.value
        pass


class PaymanCreationCallbackStatus(Enum):
    CREATED = "Created"
    CANCELLED = "Cancelled"
    INTERNAL_ERROR = "InternalError"
    TIMEOUT = "Timeout"


class DirectDebitPayman(ApiCall):
    def __init__(self):
        super().__init__()
        return

    def get_active_banks(self):
        try:
            banks = self.call(
                method="get",
                url="/direct-debit/banks",
                assertion=True,
                expected_status_code=200,
                assertion_field="status",
                expected_assertion="ok",
            ).response_body["banks"]
            return [b for b in banks if b["isActive"]]
        except Exception as e:
            self.log.error("Failed to call Get Active Banks API", exc_info=True)
            raise

    def get_contracts(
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
            self.log.error("Failed to call Get Contracts API", exc_info=True)
            raise

    def create_contract(
        self,
        target_contract_status: PaymanCreationCallbackStatus = PaymanCreationCallbackStatus.CREATED.value,
    ) -> str:
        bank_ids_without_contract = self.find_banks_without_contract()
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
                    "dailyMaxTransactionCount": 5,
                    "maxTransactionAmount": 100000,
                    "toDate": f"{datetime.now().date() +timedelta(days=90)}",
                },
            )
            location = response.response_body.get("location")
            print(location)
            if not location:
                raise ValueError(
                    "Missing 'location' header in create contract response. WireMock may be down!"
                )
        except Exception as e:
            self.log.error("Failed to call Create Contract API", exc_info=True)
            raise

        try:
            callback_url = self.payman_page_parser(requests.get(location).text)
        except ValueError as e:
            self.log.warning(f"Wiremock create contract page may not exist: {e}")
            callback_url = {}
        except Exception as e:
            self.log.error("Failed to parse payman page", exc_info=True)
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
            self.log.error("Contract creation callback failed", exc_info=True)
            raise

        try:
            trace_id = callback_url.get("trace_id")
            if not trace_id:
                raise ValueError("trace_id missing in callback_url")
            return self.fetch_contract_id(trace_id, target_contract_status)
        except Exception as e:
            self.log.error("Failed to fetch contract ID", exc_info=True)
            raise

    def change_contract_status(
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
            self.log.error("Failed to call contract status change API", exc_info=True)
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

    def fetch_contract_id(
        self, trace_id: str, expected_status: DirectDebitPaymanStatus = None
    ) -> int:
        for attempt in range(3):
            try:

                contracts = self.get_contracts(expected_status)
                for contract in contracts:
                    if contract.get("contractCode") == f"{trace_id}000":
                        return contract["id"]
            except Exception as e:
                self.log.warning(
                    f"Attempt {attempt + 1}: Failed to fetch contracts", exc_info=True
                )

        raise ValueError(
            f"Contract with trace ID '{trace_id}' not found or not created."
        )

    def payman_page_parser(self, html):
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

    def find_banks_without_contract(self) -> dict:
        active_banks = self.get_active_banks()
        contracts = self.get_contracts(status=DirectDebitPaymanStatus.ACTIVE.value)
        contracts.extend(
            self.get_contracts(status=DirectDebitPaymanStatus.INITIALIZING.value)
        )
        contracts_bank_ids = [item["bank"]["id"] for item in contracts]
        bank_ids_without_contract = [
            bank["id"] for bank in active_banks if bank["id"] not in contracts_bank_ids
        ]
        return bank_ids_without_contract


class DirectDebitPay(ApiCall):
    def __init__(self):
        super().__init__()
        return

    def create_direct_deposit(self, contract_trace_id: str, amount: int) -> str:
        p = DirectDebitPayman()
        try:
            contract_id = p.fetch_contract_id(
                trace_id=contract_trace_id,
                expected_status=DirectDebitPaymanStatus.ACTIVE.value,
            )
        except Exception as e:
            self.log.error(
                f"Failed to fetch contract ID for trace_id '{contract_trace_id}'",
                exc_info=True,
            )
            raise e

        if not contract_id:
            self.log.warning(
                f"No active contract found for trace_id '{contract_trace_id}'"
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
            self.log.error(
                f"Failed to fetch contract ID for trace_id '{contract_trace_id}'",
                exc_info=True,
            )
            raise e
