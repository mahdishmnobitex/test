from clicker.client.ApiCall import ApiCall
from datetime import datetime, timedelta
import requests
from enum import Enum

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
        banks = self.call(
            method="get",
            url="/direct-debit/banks",
            assertion=True,
            expected_status_code=200,
            assertion_field="status",
            expected_assertion="ok",
        ).response_body["banks"]
        return [b for b in banks if b["isActive"]]

    def get_contracts(
        self, status: DirectDebitPaymanStatus = DirectDebitPaymanStatus.ACTIVE.value
    ):
        return self.call(
            method="get",
            url="/direct-debit/contracts",
            assertion=True,
            expected_status_code=200,
            assertion_field="status",
            expected_assertion="ok",
            params={"status": status},
        ).response_body["contracts"]

    def create_contract(
        self,
        target_contract_status: PaymanCreationCallbackStatus = PaymanCreationCallbackStatus.CREATED.value,
    ):
        bank_ids_without_contract = self.find_banks_without_contract()
        if bank_ids_without_contract.__len__() == 0:
            return False

        location = self.call(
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
        ).response_body["location"]
        callback_url = self.payman_page_parser(requests.get(location).text)

        self.call(
            method="get",
            url=callback_url[target_contract_status],
            assertion=True,
            expected_status_code=200,
        )

        if not self.fetch_contract_id(callback_url["trace_id"], target_contract_status):
            return callback_url["trace_id"]
        return False

    def change_contract_status(
        self, trace_id: str, new_status: DirectDebitPaymanChangeStatus
    ) -> bool:

        id = self.fetch_contract_id(trace_id)
        if not id:
            return False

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

        if response["contract"]["id"] == id and response["contract"][
            "status"
        ] == DirectDebitPaymanChangeStatus.map_with_payman_status(
            DirectDebitPaymanChangeStatus(new_status).value
        ):
            return True
        return False

    def fetch_contract_id(
        self, trace_id: str, expected_status: DirectDebitPaymanStatus = None
    ) -> bool:
        contracts = self.get_contracts(expected_status)
        for i in range(3):
            for c in contracts:
                if f"{trace_id}000" == c["contractCode"]:
                    return c["id"]
        return 0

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

                result[text] = href.replace("https://testnetapi.nobitex.ir", "")

        result["trace_id"] = trace_id
        return result

    def find_banks_without_contract(self) -> dict:
        active_bank = self.get_active_banks()
        contracts = self.get_contracts(status=DirectDebitPaymanStatus.ACTIVE.value)
        contracts.extend(self.get_contracts(status="Initializing"))
        contracts_bank_ids = [item["bank"]["id"] for item in contracts]
        bank_ids_without_contract = []
        for c in active_bank:
            if c["id"] not in contracts_bank_ids:
                bank_ids_without_contract.append(c["id"])
        return bank_ids_without_contract


class DirectDebitPay(ApiCall):
    def __init__(self):
        super().__init__()
        return

    def create_direct_deposit(self, contract_trace_id: str, amount: int):
        p = DirectDebitPayman()
        contract_id = p.fetch_contract_id(
            trace_id=contract_trace_id,
            expected_status=DirectDebitPaymanStatus.ACTIVE.value,
        )
        if contract_trace_id:
            return self.call(
                method="post",
                body={"contract": contract_id, "amount": amount},
                url="/direct-debit/deposit",
                assertion=True,
                expected_status_code=200,
                assertion_field="status",
                expected_assertion="ok",
            ).response_body["deposit"]["traceID"]

        return "deposit failed"
