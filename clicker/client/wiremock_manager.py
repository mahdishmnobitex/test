import json
from wiremock.client import (
    Mappings,
    Mapping,
    MappingRequest,
    MappingResponse,
    HttpMethods,
)
from wiremock.constants import Config
import os
import base64
from pydantic import BaseModel, ValidationError


class WiremockManager(Mappings):
    def __init__(self, create_general_stubs: bool = False) -> None:
        self.config = WireMockEnv.get_wiremock_config()
        Config.base_url = f"{self.config.WIREMOCK_BASEURL}/__admin/"
        Config.headers["Authorization"] = (
            f"Basic {base64.b64encode(
            f"{self.config.WIREMOCK_ADMIN_USERNAME}:{self.config.WIREMOCK_ADMIN_PASSWORD}".encode()).decode("utf-8")}"
        )
        self.mappings = []
        if create_general_stubs:
            self.generic_permission_denied()
        return

    def add_mapping(self, mapping: Mapping) -> Mapping:
        self.mappings.append(Mappings.create_mapping(mapping).get_json_data())
        return self.mappings[-1]

    def delete_all_mappings(self):
        for m in self.mappings:
            Mappings.delete_mapping(m["id"])
        self.mappings.clear()

    def delete_mapping_by_id(self, mapping_id: str):
        Mappings.delete_mapping(mapping_id)
        self.mappings = [m for m in self.mappings if m["id"] != mapping_id]

    def find_mapping_ids_by_url_path_pattern(self, pattern: str):
        ids = []
        for m in self.mappings:
            request = m.get("request", {})
            if (
                request.get("urlPathPattern") == pattern
                or request.get("urlPattern") == pattern
            ):
                ids.append(m.get("id"))
        return ids

    def delete_all_wiremock_mappings(self):
        Mappings.reset_mappings()

    def generic_permission_denied(self) -> Mapping:
        self.add_mapping(
            Mapping(
                priority=100,
                request=MappingRequest(
                    method=HttpMethods.ANY,
                    urlPattern=".*",
                ),
                response=MappingResponse(
                    status=400,
                    headers={"Content-Type": "application/json"},
                    jsonBody={"message": "Permission denied!!"},
                ),
            )
        )


class WireMockEnv(BaseModel):
    JIBIT_COBANK_SECRET_KEY: str
    TOMAN_COBANK_FIXED_ACCESS_TOKEN: str
    TOMAN_COBANK_CLIENT_ID: str
    TOMAN_COBANK_CLIENT_SECRET: str
    TTXCONVERT_PATH: str
    JIBIT_COBANK_FIXED_ACCESS_TOKEN: str
    JIBIT_COBANK_FIXED_REFRESH_TOKEN: str
    JIBIT_COBANK_PATH: str
    WIREMOCK_BASEURL: str
    TOMAN_COBANK_PATH: str
    NOBITEX_TESTNET_BASEURL: str
    NOBITEX_TESTNET_ACCESS_TOKEN: str
    JIBIT_COBANK_API_KEY: str
    TOMAN_COBANK_USERNAME: str
    TOMAN_COBANK_PASSWORD: str
    TOMAN_COBANK_FIXED_REFRESH_TOKEN: str
    WIREMOCK_ADMIN_PASSWORD: str
    WIREMOCK_ADMIN_USERNAME: str
    PAYMAN_DIRECT_DEBIT_PATH: str
    PAYMAN_DIRECT_DEBIT_CLIENTID: str
    PAYMAN_DIRECT_DEBIT_CLIENT_SECRET: str
    PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN: str
    JIBIT_IDE_API_KEY: str
    JIBIT_IDE_SECRET_KEY: str
    JIBIT_IDE_FIXED_ACCESS_TOKEN: str
    JIBIT_IDE_FIXED_REFRESH_TOKEN: str
    JIBIT_IDE_PATH: str

    @staticmethod
    def get_wiremock_config():
        if not os.path.exists("wiremock_config.json"):
            raise FileNotFoundError(
                f"Configuration file 'wiremock_config.json' not found."
            )

        with open("wiremock_config.json", "r") as file:
            config_data = json.load(file)

        try:
            config = WireMockEnv(**config_data)
        except ValidationError as e:
            raise ValueError(f"Invalid configuration: {e}")
        return config
