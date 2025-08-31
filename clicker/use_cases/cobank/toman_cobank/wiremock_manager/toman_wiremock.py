from clicker.client.wiremock_manager import WiremockManager
from wiremock.client import (
    Mapping,
    MappingRequest,
    MappingResponse,
    HttpMethods,
)
from clicker.use_cases.cobank.toman_cobank.wiremock_manager.models import (
    RevertResponse,
    PaginationSchema,
    BankAccount,
    Statement,
)
from typing import Literal
from dataclasses import asdict


class CobankTomanWiremockManager(WiremockManager):
    DEFAULT_PAGINATION = PaginationSchema()

    def __init__(self, create_general_stubs: bool = False):
        super().__init__()
        self.toman_auth = {
            "equalTo": f"Bearer {self.config.TOMAN_COBANK_FIXED_ACCESS_TOKEN}"
        }
        self.base_url = self.config.TOMAN_COBANK_PATH
        if create_general_stubs:
            self.add_mapping(self.oauth2_token("access"))
            self.add_mapping(self.oauth2_token("refresh"))
            self.add_mapping(self.account())
            self.add_mapping(self.account_accountId_statement())
            self.add_mapping(self.revert())
            self.add_mapping(self.revert_accountId_statementId())

    def oauth2_token(self, type: Literal["refresh", "access"] = "refresh") -> Mapping:
        if type == "access":
            return Mapping(
                request=MappingRequest(
                    method=HttpMethods.POST,
                    urlPathPattern=f"{self.base_url}/oauth2/token/?",
                    bodyPatterns=[
                        {
                            "matchesJsonPath": f"$[?(@.username == '{self.config.TOMAN_COBANK_USERNAME}')]"
                        },
                        {
                            "matchesJsonPath": f"$[?(@.password == '{self.config.TOMAN_COBANK_PASSWORD}')]",
                        },
                        {
                            "matchesJsonPath": f"$[?(@.client_id == '{self.config.TOMAN_COBANK_CLIENT_ID}')]",
                        },
                        {
                            "matchesJsonPath": f"$[?(@.client_secret == '{self.config.TOMAN_COBANK_CLIENT_SECRET}')]",
                        },
                    ],
                ),
                response=MappingResponse(
                    status=200,
                    headers={"Content-Type": "application/json"},
                    jsonBody={
                        "access_token": f"{self.config.TOMAN_COBANK_FIXED_ACCESS_TOKEN}",
                        "expires_in": 86400,
                        "token_type": "Bearer",
                        "scope": "settlement.single.submit settlement.single.verify",
                        "refresh_token": f"{self.config.TOMAN_COBANK_FIXED_REFRESH_TOKEN}",
                    },
                ),
            )
        elif type == "refresh":
            return Mapping(
                request=MappingRequest(
                    method=HttpMethods.POST,
                    urlPathPattern=f"{self.base_url}/oauth2/token/?",
                    bodyPatterns=[
                        {
                            "matchesJsonPath": f"$[?(@.refresh_token == '{self.config.TOMAN_COBANK_FIXED_REFRESH_TOKEN}')]"
                        }
                    ],
                ),
                response=MappingResponse(
                    status=200,
                    headers={"Content-Type": "application/json"},
                    jsonBody={
                        "access_token": f"{self.config.TOMAN_COBANK_FIXED_ACCESS_TOKEN}",
                        "expires_in": 86400,
                        "token_type": "Bearer",
                        "scope": "settlement.single.submit settlement.single.verify",
                        "refresh_token": f"{self.config.TOMAN_COBANK_FIXED_REFRESH_TOKEN}",
                    },
                ),
            )

    def account(self, response: PaginationSchema[BankAccount] = None):
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=(f"{self.base_url}/account/?"),
                headers={"Authorization": self.toman_auth},
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody=(
                    asdict(response)
                    if response is not None
                    else asdict(self.DEFAULT_PAGINATION)
                ),
            ),
        )

    def account_accountId_statement(
        self, response: PaginationSchema[Statement] = None, account_id: str = None
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=(
                    f"{self.base_url}/account/[0-9]+/statement/?"
                    if account_id is None
                    else f"{self.base_url}/account/{account_id}/statement/?"
                ),
                headers={"Authorization": self.toman_auth},
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody=(
                    asdict(response)
                    if response is not None
                    else asdict(self.DEFAULT_PAGINATION)
                ),
            ),
        )

    def revert(
        self,
        response: RevertResponse = None,
        account_id: str = None,
        statement_id: str = None,
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.POST,
                urlPathPattern=f"{self.base_url}/revert/?",
                headers={"Authorization": self.toman_auth},
                bodyPatterns=(
                    [
                        {"contains": f"account={account_id}"},
                        {"contains": f"statement_id={statement_id}"},
                    ]
                    if (statement_id and account_id)
                    else None
                ),
            ),
            response=MappingResponse(
                status=200 if response else 404,
                headers={"Content-Type": "application/json"},
                jsonBody=(
                    asdict(response)
                    if response
                    else {
                        "non_field_errors": [
                            {"code": "not_found", "description": "Not found."}
                        ]
                    }
                ),
            ),
        )

    def revert_accountId_statementId(
        self,
        response: RevertResponse = None,
        account_id: str = None,
        statement_id: str = None,
    ) -> Mapping:
        return Mapping(
            priority=7,
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=(
                    f"{self.base_url}/revert/f{account_id}/f{statement_id}"
                    if (account_id and statement_id)
                    else f"{self.base_url}/revert/[0-9]+/[0-9]+"
                ),
                headers={"Authorization": self.toman_auth},
            ),
            response=MappingResponse(
                status=200 if response else 404,
                headers={"Content-Type": "application/json"},
                jsonBody=(
                    asdict(response)
                    if response
                    else {
                        "non_field_errors": [
                            {"code": "not_found", "description": "Not found."}
                        ]
                    }
                ),
            ),
        )
