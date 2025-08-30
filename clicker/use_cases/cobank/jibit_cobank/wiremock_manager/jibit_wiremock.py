from clicker.client.wiremock_manager import WiremockManager
from wiremock.client import (
    Mapping,
    MappingRequest,
    MappingResponse,
    HttpMethods,
)
from clicker.use_cases.cobank.jibit_cobank.wiremock_manager.models import (
    Account,
    PaginationSchema,
    AugmentedStatement,
    Card,
    TransferResponse,
    TransferRecord,
)
from typing import List, Optional
from dataclasses import asdict


class CobankJibitWiremockManager(WiremockManager):
    DEFAULT_PAGINATION = PaginationSchema()

    def __init__(self, create_general_stubs: bool = False):
        super().__init__()
        self.jibit_auth = {
            "equalTo": f"Bearer {self.config.JIBIT_COBANK_FIXED_ACCESS_TOKEN}"
        }
        self.base_url = self.config.JIBIT_COBANK_PATH
        if create_general_stubs:
            self.add_mapping(self.v1_tokens_generate())
            self.add_mapping(self.v1_tokens_refresh())
            self.add_mapping(self.v1_accounts())
            self.add_mapping(
                self.v1_orders_augStatement_IBAN_varizPid_waitingForVerify()
            )
            self.add_mapping(self.v1_accounts_IBAN_cards())
            self.add_mapping(
                self.v1_orders_augStatement_IBAN_variz_REFRENCENUMBER_fail()
            )
            self.add_mapping(
                self.v1_orders_augStatement_IBAN_variz_REFRENCENUMBER_fullrefund()
            )
            self.add_mapping(
                self.v1_orders_augStatement_IBAN_variz_REFRENCENUMBER_refund()
            )

    def v1_tokens_generate(self) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.POST,
                urlPathPattern=f"{self.base_url}/v1/tokens/generate",
                bodyPatterns=[
                    {
                        "matchesJsonPath": f"$[?(@.apiKey == '{self.config.JIBIT_COBANK_API_KEY}')]"
                    },
                    {
                        "matchesJsonPath": f"$[?(@.secretKey == '{self.config.JIBIT_COBANK_SECRET_KEY}')]"
                    },
                ],
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody={
                    "accessToken": f"{self.config.JIBIT_COBANK_FIXED_ACCESS_TOKEN}",
                    "refreshToken": f"{self.config.JIBIT_COBANK_FIXED_REFRESH_TOKEN}",
                    "scopes": [
                        "ACCOUNTS",
                        "AUG_STATEMENT",
                        "AUG_STATEMENT_VARIZ",
                        "VARIZ_PID",
                        "SETTLEMENT",
                        "BALANCE",
                    ],
                },
            ),
        )

    def v1_tokens_refresh(self):
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.POST,
                urlPathPattern=f"{self.base_url}/v1/tokens/refresh",
                bodyPatterns=[
                    {
                        "matchesJsonPath": f"$[?(@.accessToken == '{self.config.JIBIT_COBANK_FIXED_ACCESS_TOKEN}')]"
                    },
                    {
                        "matchesJsonPath": f"$[?(@.refreshToken == '{self.config.JIBIT_COBANK_FIXED_REFRESH_TOKEN}')]"
                    },
                ],
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody={
                    "accessToken": f"{self.config.JIBIT_COBANK_FIXED_ACCESS_TOKEN}",
                    "refreshToken": f"{self.config.JIBIT_COBANK_FIXED_REFRESH_TOKEN}",
                    "scopes": [
                        "ACCOUNTS",
                        "AUG_STATEMENT",
                        "AUG_STATEMENT_VARIZ",
                        "VARIZ_PID",
                        "SETTLEMENT",
                        "BALANCE",
                    ],
                },
            ),
        )

    def v1_accounts(self, accounts: Optional[List[Account]] = None):
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=f"{self.base_url}/v1/accounts/?",
                headers={"Authorization": self.jibit_auth},
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody=(
                    [account.__dict__ for account in accounts]
                    if accounts is not None
                    else []
                ),
            ),
        )

    def v1_orders_augStatement_IBAN_varizPid_waitingForVerify(
        self,
        IBAN: str = None,
        response: PaginationSchema[AugmentedStatement] = None,
    ):
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=(
                    f"{self.base_url}/v1/orders/aug-statement/{IBAN}/variz/waitingForVerify/?"
                    if IBAN
                    else f"{self.base_url}/v1/orders/aug-statement/IR\\d+/variz/waitingForVerify/?"
                ),
                headers={"Authorization": self.jibit_auth},
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody=(
                    response.to_dict()
                    if response is not None
                    else self.DEFAULT_PAGINATION.to_dict()
                ),
            ),
        )

    def v1_accounts_IBAN_cards(
        self, IBAN: str = None, cards: Optional[List[Card]] = None
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=(
                    f"{self.base_url}/v1/accounts/{IBAN}/cards/?"
                    if IBAN
                    else f"{self.base_url}/v1/accounts/IR\\d+/cards/?"
                ),
                headers={"Authorization": self.jibit_auth},
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody=(
                    [card.__dict__ for card in cards] if cards is not None else []
                ),
            ),
        )

    def v1_orders_augStatement_IBAN_variz_REFRENCENUMBER_fail(
        self,
        IBAN: str = None,
        response: AugmentedStatement = None,
        referenceNumber: str = None,
    ):
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=(
                    f"{self.base_url}/v1/orders/aug-statement/{IBAN}/variz/{referenceNumber}/fail?"
                    if IBAN and referenceNumber
                    else f"{self.base_url}/v1/orders/aug-statement/IR\\d+/variz/.*/fail?"
                ),
                headers={"Authorization": self.jibit_auth},
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody=(
                    asdict(response)
                    if response is not None
                    else asdict(
                        AugmentedStatement(
                            referenceNumber="{{request.pathSegments.[6]}}",
                        )
                    )
                ),
                transformers=["response-template"],
            ),
        )

    def v1_orders_augStatement_IBAN_variz_REFRENCENUMBER_fullrefund(
        self,
        IBAN: str = None,
        response: AugmentedStatement = None,
        referenceNumber: str = None,
    ):
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.POST,
                urlPathPattern=(
                    f"{self.base_url}/v1/orders/aug-statement/{IBAN}/variz/{referenceNumber}/full-refund?"
                    if IBAN and referenceNumber
                    else f"{self.base_url}/v1/orders/aug-statement/IR\\d+/variz/.*/full-refund?"
                ),
                headers={"Authorization": self.jibit_auth},
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody=(
                    asdict(response)
                    if response is not None
                    else asdict(
                        AugmentedStatement(
                            referenceNumber="{{request.pathSegments.[6]}}",
                        )
                    )
                ),
                transformers=["response-template"],
            ),
        )

    def v1_orders_augStatement_IBAN_variz_REFRENCENUMBER_refund(
        self,
        IBAN: str = None,
        response: TransferResponse = None,
        referenceNumber: str = None,
    ):
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=(
                    f"{self.base_url}/v1/orders/aug-statement/{IBAN}/variz/{referenceNumber}/refund?"
                    if IBAN and referenceNumber
                    else f"{self.base_url}/v1/orders/aug-statement/IR\\d+/variz/.*/refund?"
                ),
                headers={"Authorization": self.jibit_auth},
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody=(
                    asdict(response)
                    if response is not None
                    else asdict(TransferResponse())
                ),
                transformers=["response-template"],
            ),
        )
