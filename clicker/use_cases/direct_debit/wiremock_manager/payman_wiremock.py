from clicker.client.wiremock_manager import WiremockManager, WireMockEnv
from typing import Tuple
from wiremock.client import (
    Mapping,
    MappingRequest,
    MappingResponse,
    HttpMethods,
)
from clicker.use_cases.direct_debit.wiremock_manager.models import (
    PaymanBankCode,
    PaymanChangeableStatus,
    PaymanChangeStatusErrorCodes,
    PaymanCreationStatus,
    PaymanGetIDErrorCodes,
    PaymanPayErrorCode,
    PaymanPayResponse,
    PaymanPayTraceResponse,
    PaymanReportTransactionResponse,
    ContractCreationErrorCode,
    ContractCreationRedirectErrorCodes,
    PaymanUpdateErrorCode,
    CreateContractHtmlPageCode,
    UpdateContractHtmlPageCode,
)
import json
from datetime import datetime

"""
Each URL path of payman defined as a function, the coressponding map is like below:
/v1/payman/pay -> def v1_payman_pay(...)

Payman Docs:
https://drive.google.com/file/d/1bCC99lU_0mwZ8sB7xWMEt1xpB98G7P_w/view
"""


class wiremock_manager(WiremockManager):
    def __init__(self, create_general_stubs: bool = False):
        super().__init__()
        self.payman_auth = {
            "equalTo": f"Bearer {self.config.PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN}"
        }
        self.base_url = self.config.PAYMAN_DIRECT_DEBIT_PATH
        if create_general_stubs:
            self.add_mapping(self.outh_token())
            self.add_mapping(self.v1_payman_create())
            self.add_mapping(self.create_contract_outh())
            self.add_mapping(self.v1_payman_getId())
            self.add_mapping(self.v1_payman_update())
            self.add_mapping(self.update_contract_outh())
            self.add_mapping(self.v1_payman_status_change())
            self.add_mapping(self.v1_payman_pay())
            self.add_mapping(self.v1_reports_transactions())
            self.add_mapping(self.v1_payman_pay_trace())

    def outh_token(self) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.POST,
                urlPathPattern=f"{self.base_url}/oauth/token",
                bodyPatterns=[
                    {
                        "contains": f"client_id={self.config.PAYMAN_DIRECT_DEBIT_CLIENTID}"
                    },
                    {
                        "contains": f"client_secret={self.config.PAYMAN_DIRECT_DEBIT_CLIENT_SECRET}"
                    },
                ],
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                jsonBody={
                    "access_token": f"{self.config.PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN}",
                    "token_type": "bearer",
                    "scope": ["all"],
                    "expires_in": 100000000,
                },
            ),
        )

    def v1_payman_create(self, error_enum: ContractCreationErrorCode = None) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.POST,
                urlPathPattern=f"{self.base_url}/v1/payman/create",
                headers={"Authorization": self.payman_auth},
                bodyPatterns=[
                    {"matchesJsonPath": "$.redirect_url"},
                    {"matchesJsonPath": "$.trace_id"},
                ],
            ),
            response=(
                MappingResponse(
                    status=302,
                    headers={
                        "Content-Type": "application/json",
                        "Location": f"{self.config.WIREMOCK_BASEURL}{self.base_url}/contract-oauth?trace_id={{{{jsonPath request.body '$.trace_id'}}}}&redirect_url={{{{jsonPath request.body '$.redirect_url'}}}}",
                    },
                    transformers=["response-template"],
                )
                if error_enum is None
                else self.payman_error_response(error_enum)
            ),
        )

    # create json body for payman error messages
    def get_error_response(
        self,
        error_enum: (
            ContractCreationErrorCode
            | ContractCreationRedirectErrorCodes
            | PaymanGetIDErrorCodes
            | PaymanChangeStatusErrorCodes
            | PaymanUpdateErrorCode
        ),
    ):
        return {
            "code": str(error_enum.code),
            "error": error_enum.message,
            "errors": [{"code": str(error_enum.code), "error": error_enum.message}],
        }

    def payman_error_response(self, error_enum: ContractCreationErrorCode):
        return MappingResponse(
            status=400,
            headers={
                "Content-Type": "application/json",
            },
            jsonBody=self.get_error_response(error_enum),
        )

    def create_contract_outh(self) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=f"{self.base_url}/contract-oauth",
                queryParameters={
                    "trace_id": {"matches": ".*"},
                    "redirect_url": {"matches": ".*"},
                },
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "text/html"},
                body=CreateContractHtmlPageCode,
                transformers=["response-template"],
            ),
        )

    def v1_payman_getId(
        self, expected_payman_code: str = None, response_deposit_number: int = None
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=f"{self.base_url}/v1/payman/getId",
                headers={"Authorization": self.payman_auth},
                queryParameters={
                    "payman_code": {
                        "matches": (
                            ".*"
                            if expected_payman_code is None
                            else f"{expected_payman_code}"
                        )
                    }
                },
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody={
                    "payman_id": "{{request.query.payman_code}}1",
                    "status": PaymanCreationStatus.ACTIVE.value,
                    "deposit_number": (
                        "{{randomInt 10000000 100000}}"
                        if response_deposit_number is None
                        else "{response_deposit_number}"
                    ),
                },
                transformers=["response-template"],
            ),
        )

    def v1_payman_update(
        self,
        expected_payman_id: str = None,
        error_enum: PaymanUpdateErrorCode = None,
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.POST,
                urlPathPattern=f"{self.base_url}/v1/payman/update",
                headers={"Authorization": self.payman_auth},
                bodyPatterns=[
                    {"matchesJsonPath": "$.redirect_url"},
                    {
                        "matchesJsonPath": (
                            "$.payman_id"
                            if expected_payman_id is None
                            else f"$[?(@.payman_id == '{expected_payman_id}')]"
                        )
                    },
                ],
            ),
            response=(
                MappingResponse(
                    status=302,
                    headers={
                        "Content-Type": "application/json",
                        "Location": f"{self.config.WIREMOCK_BASEURL}{self.base_url}/contract-oauth?payman_id={{{{jsonPath request.body '$.payman_id'}}}}&redirect_url={{{{jsonPath request.body '$.redirect_url'}}}}",
                    },
                    transformers=["response-template"],
                )
                if error_enum is None
                else self.payman_error_response(error_enum)
            ),
        )

    def update_contract_outh(self) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=f"{self.base_url}/contract-oauth",
                queryParameters={
                    "payman_id": {"matches": ".*"},
                    "redirect_url": {"matches": ".*"},
                },
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "text/html"},
                body=UpdateContractHtmlPageCode,
                transformers=["response-template"],
            ),
        )

    def v1_payman_status_change(
        self,
        expected_new_status: PaymanChangeableStatus = None,
        expected_payman_id: str = None,
        error_enum: PaymanChangeStatusErrorCodes = None,
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.POST,
                urlPathPattern=f"{self.base_url}/v1/payman/status/change",
                headers={"Authorization": self.payman_auth},
                bodyPatterns=[
                    {
                        "matchesJsonPath": (
                            "$.new_status"
                            if expected_new_status is None
                            else f"$[?(@.new_status == '{expected_new_status}')]"
                        )
                    },
                    {
                        "matchesJsonPath": (
                            "$.payman_id"
                            if expected_payman_id is None
                            else f"$[?(@.payman_id == '{expected_payman_id}')]"
                        )
                    },
                ],
            ),
            response=(
                MappingResponse(
                    status=200,
                    headers={"Content-Type": "application/json"},
                    jsonBody={
                        "payman_id": "{{jsonPath request.body '$.payman_id'}}",
                        "status": "{{jsonPath request.body '$.new_status'}}",
                    },
                    transformers=["response-template"],
                )
                if error_enum is None
                else self.payman_error_response(error_enum)
            ),
        )

    def v1_payman_pay(
        self,
        expected_payman_id: str = None,
        error_enum: PaymanPayErrorCode = None,
        pay_response: PaymanPayResponse = None,
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.POST,
                urlPathPattern=f"{self.base_url}/v1/payman/pay",
                headers={"Authorization": self.payman_auth},
                bodyPatterns=[
                    {"matchesJsonPath": "$.trace_id"},
                    {
                        "matchesJsonPath": (
                            "$.payman_id"
                            if expected_payman_id is None
                            else f"$[?(@.payman_id == '{expected_payman_id}')]"
                        )
                    },
                    {"matchesJsonPath": "$.amount"},
                ],
            ),
            response=(
                MappingResponse(
                    status=200,
                    headers={"Content-Type": "application/json"},
                    jsonBody=(
                        (PaymanPayResponse().__dict__)
                        if pay_response is None
                        else json.dumps(pay_response.__dict__)
                    ),
                    transformers=["response-template"],
                )
                if error_enum is None
                else self.payman_error_response(error_enum)
            ),
        )

    def v1_reports_transactions(
        self,
        bank_code: PaymanBankCode = None,
        *transaction_info: PaymanReportTransactionResponse,
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.POST,
                urlPathPattern=f"{self.base_url}/v1/reports/transactions",
                headers={"Authorization": self.payman_auth},
                bodyPatterns=[
                    {"matchesJsonPath": "$.start_date"},
                    {"matchesJsonPath": "$.end_date"},
                    {
                        "matchesJsonPath": (
                            ("$.bank_code")
                            if bank_code is None
                            else f"$[?(@.bank_code == '{bank_code}')]"
                        )
                    },
                ],
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody=(
                    ([])
                    if (bank_code is None or transaction_info is None)
                    else json.dumps(transaction_info.__dict__)
                ),
                transformers=["response-template"],
            ),
        )

    def v1_payman_pay_trace(
        self,
        trace_response: PaymanPayTraceResponse = None,
        expected_trace_id: str = None,
    ) -> Mapping:

        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=f"{self.base_url}/v1/payman/pay/trace",
                headers={"Authorization": self.payman_auth},
                queryParameters={
                    "trace-id": {
                        "matches": (
                            (".*")
                            if expected_trace_id is None
                            else f"{expected_trace_id}"
                        )
                    }
                },
            ),
            response=MappingResponse(
                status=(404) if trace_response is None else 200,
                headers={"Content-Type": "application/json"},
                jsonBody=(
                    ([])
                    if trace_response is None
                    else json.dumps(trace_response.__dict__)
                ),
                transformers=["response-template"],
            ),
        )
