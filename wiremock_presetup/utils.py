import json
from wiremock.client import Mappings, Mapping
from wiremock.constants import Config
import os
import base64
from .core_product import general_core_product_mappings


class WiremockMappings:
    _instance = None
    general_mappings = []

    def __init__(self):

        return

    def add_dynamic_mapping(cls, mapping: Mapping):
        cls.dynamic_mappings.append(
            {
                "id": json.loads(Mappings.create_mapping(mapping).to_json())["id"],
                "mapping": mapping,
                "url_path_pattern": mapping.request.url_path_pattern,
            }
        )
        return

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(WiremockMappings, cls).__new__(cls)
            for mapping in general_core_product_mappings:
                cls.general_mappings.append(mapping)
            cls.wiremock_init_setup(WiremockMappings.general_mappings)
            cls.dynamic_mappings = []
        return cls._instance

    @staticmethod
    def wiremock_init_setup(mappings):
        Config.base_url = f"{os.getenv('WIREMOCK_BASEURL')}/__admin/"
        Config.headers["Authorization"] = (
            f"Basic {base64.b64encode(
            f"{os.getenv('WIREMOCK_ADMIN_USERNAME')}:{os.getenv('WIREMOCK_ADMIN_PASSWORD')}".encode()).decode("utf-8")}"
        )
        Mappings.delete_all_mappings()
        for mapping in mappings:
            mapping._id = json.loads(Mappings.create_mapping(mapping).to_json())["id"]
