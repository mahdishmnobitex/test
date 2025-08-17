from clicker.client.wiremock_manager import WiremockManager
from wiremock.client import (
    Mapping,
    MappingRequest,
    MappingResponse,
    HttpMethods,
)
from clicker.use_cases.identity.wiremock_manager.models import (
    IbanInfo,
    WireMockDynamicIBANMapping,
    CardToIbanResponse,
)

"""
Each URL path of payman defined as a function, the coressponding map is like below:
/v1/payman/pay -> def v1_payman_pay(...)
"""


class JibitIDEWiremockManager(WiremockManager):
    def __init__(self):
        super().__init__()
        self.jibit_auth = {
            "equalTo": f"Bearer {self.config.JIBIT_IDE_FIXED_ACCESS_TOKEN}"
        }
        self.base_url = self.config.JIBIT_IDE_PATH

    def v1_tokens_generate(self) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.POST,
                urlPathPattern=f"{self.base_url}/v1/tokens/generate",
                bodyPatterns=[
                    {
                        "matchesJsonPath": f"$[?(@.apiKey == '{self.config.JIBIT_IDE_API_KEY}')]"
                    },
                    {
                        "matchesJsonPath": f"$[?(@.secretKey == '{self.config.JIBIT_IDE_SECRET_KEY}')]"
                    },
                ],
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody={
                    "accessToken": f"{self.config.JIBIT_IDE_FIXED_ACCESS_TOKEN}",
                    "refreshToken": f"{self.config.JIBIT_IDE_FIXED_REFRESH_TOKEN}",
                },
            ),
        )

    def v1_tokens_refresh(self) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.POST,
                urlPathPattern=f"{self.base_url}/v1/tokens/refresh",
                bodyPatterns=[
                    {
                        "matchesJsonPath": f"$[?(@.accessToken == '{self.config.JIBIT_IDE_FIXED_ACCESS_TOKEN}')]"
                    },
                    {
                        "matchesJsonPath": f"$[?(@.refreshToken == '{self.config.JIBIT_IDE_FIXED_REFRESH_TOKEN}')]"
                    },
                ],
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody={
                    "accessToken": f"{self.config.JIBIT_IDE_FIXED_ACCESS_TOKEN}",
                    "refreshToken": f"{self.config.JIBIT_IDE_FIXED_REFRESH_TOKEN}",
                },
            ),
        )

    def v1_ibans(self, iban: str = None, iban_info: IbanInfo = None) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=f"{self.base_url}/v1/ibans?",
                headers={"Authorization": self.jibit_auth},
                queryParameters={
                    "value": {"matches": iban if iban is not None else "^IR\\d{24}$"},
                },
            ),
            response=(
                MappingResponse(
                    status=200,
                    transformers=["response-template"],
                    headers={
                        "Content-Type": "application/json",
                    },
                    jsonBody={
                        "value": "{{request.query.value}}",
                        "ibanInfo": (
                            IbanInfo(
                                bank=WireMockDynamicIBANMapping.JIBIT_IDE_IBAN_TO_BANK_ID_CODE.value
                            ).__dict__
                            if iban_info is None
                            else iban_info.__dict__
                        ),
                    },
                )
            ),
        )

    def v1_cards(
        self,
        number: str = None,
        response: CardToIbanResponse = None,
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=f"{self.base_url}/v1/cards",
                headers={"Authorization": self.jibit_auth},
                queryParameters={
                    "number": {
                        "matches": (number if number is not None else "^(IR)?\\d{16}$"),
                    },
                },
            ),
            response=(
                MappingResponse(
                    status=200,
                    transformers=["response-template"],
                    headers={
                        "Content-Type": "application/json",
                    },
                    jsonBody=(
                        response
                        if response is not None
                        else CardToIbanResponse(
                            ibanInfo=IbanInfo(
                                value="{{request.query.number}}",
                                bank=WireMockDynamicIBANMapping.JIBIT_IDE_CARD_TO_BANK_ID_CODE.value,
                            ).__dict__
                        ).__dict__
                    ),
                )
            ),
        )

    def v1_services_matching__cardNumber__name(
        self,
        cardNumber: str = None,
        name: str = None,
        response: bool = True,
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=f"{self.base_url}/v1/services/matching",
                headers={"Authorization": self.jibit_auth},
                queryParameters={
                    "cardNumber": {
                        "matches": (
                            cardNumber if cardNumber is not None else "^\\d{16}$"
                        ),
                    },
                    "name": {
                        "matches": (name if name is not None else ".*"),
                    },
                },
            ),
            response=(
                MappingResponse(
                    status=200,
                    transformers=["response-template"],
                    headers={
                        "Content-Type": "application/json",
                    },
                    jsonBody={"matched": response},
                )
            ),
        )

    def v1_services_matching__iban__name(
        self,
        iban: str = None,
        name: str = None,
        response: bool = True,
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=f"{self.base_url}/v1/services/matching",
                headers={"Authorization": self.jibit_auth},
                queryParameters={
                    "iban": {
                        "matches": (iban if iban is not None else "^(IR)?\\d{24}$"),
                    },
                    "name": {
                        "matches": (name if name is not None else ".*"),
                    },
                },
            ),
            response=(
                MappingResponse(
                    status=200,
                    transformers=["response-template"],
                    headers={
                        "Content-Type": "application/json",
                    },
                    jsonBody={"matched": response},
                )
            ),
        )

    def v1_services_matching__nationalCode__mobileNumber(
        self,
        nationalCode: str = None,
        mobileNumber: str = None,
        response: bool = True,
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=f"{self.base_url}/v1/services/matching",
                headers={"Authorization": self.jibit_auth},
                queryParameters={
                    "nationalCode": {
                        "matches": (
                            nationalCode if nationalCode is not None else "^\\d{10}$"
                        ),
                    },
                    "mobileNumber": {
                        "matches": (
                            mobileNumber if mobileNumber is not None else "^\\d{11}$"
                        ),
                    },
                },
            ),
            response=(
                MappingResponse(
                    status=200,
                    transformers=["response-template"],
                    headers={
                        "Content-Type": "application/json",
                    },
                    jsonBody={"matched": response},
                )
            ),
        )

    def v1_services_matching__nationalCode__cardNumber(
        self,
        nationalCode: str = None,
        cardNumber: str = None,
        response: bool = True,
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=f"{self.base_url}/v1/services/matching",
                headers={"Authorization": self.jibit_auth},
                queryParameters={
                    "nationalCode": {
                        "matches": (
                            nationalCode if nationalCode is not None else "^\\d{10}$"
                        ),
                    },
                    "cardNumber": {
                        "matches": (
                            cardNumber if cardNumber is not None else "^\\d{16}$"
                        ),
                    },
                },
            ),
            response=(
                MappingResponse(
                    status=200,
                    transformers=["response-template"],
                    headers={
                        "Content-Type": "application/json",
                    },
                    jsonBody={"matched": response},
                )
            ),
        )

    def v1_services_matching__nationalCode__iban(
        self,
        nationalCode: str = None,
        iban: str = None,
        response: bool = True,
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=f"{self.base_url}/v1/services/matching",
                headers={"Authorization": self.jibit_auth},
                queryParameters={
                    "nationalCode": {
                        "matches": (
                            nationalCode if nationalCode is not None else "^\\d{10}$"
                        ),
                    },
                    "iban": {
                        "matches": (iban if iban is not None else "^(IR)?\\d{24}$"),
                    },
                },
            ),
            response=(
                MappingResponse(
                    status=200,
                    transformers=["response-template"],
                    headers={
                        "Content-Type": "application/json",
                    },
                    jsonBody={"matched": response},
                )
            ),
        )

    def v1_services_identity_similarity(
        self,
        nationalCode: str = None,
        firstNameSimilarityPercentage: str = 100,
        lastNameSimilarityPercentage: str = 100,
        fullNameSimilarityPercentage: str = 100,
        fatherNameSimilarityPercentage: str = 100,
    ) -> Mapping:
        return Mapping(
            request=MappingRequest(
                method=HttpMethods.GET,
                urlPathPattern=f"{self.base_url}/v1/services/identity/similarity",
                queryParameters={
                    "nationalCode": {
                        "matches": (
                            nationalCode if nationalCode is not None else "^\\d{10}$"
                        ),
                    },
                },
            ),
            response=MappingResponse(
                status=200,
                headers={"Content-Type": "application/json"},
                jsonBody={
                    "firstNameSimilarityPercentage": firstNameSimilarityPercentage,
                    "lastNameSimilarityPercentage": lastNameSimilarityPercentage,
                    "fullNameSimilarityPercentage": fullNameSimilarityPercentage,
                    "fatherNameSimilarityPercentage": fatherNameSimilarityPercentage,
                },
            ),
        )
