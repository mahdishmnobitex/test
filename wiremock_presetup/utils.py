import json
from wiremock.client import (
    Mappings,
)
from wiremock.constants import Config
import os
import base64


def wiremock_init_setup(mappings):
    Config.base_url = f"{os.getenv("WIREMOCK_BASEURL")}/__admin/"
    Config.headers["Authorization"] = (
        f"Basic {base64.b64encode(
        f"{os.getenv("WIREMOCK_ADMIN_USERNAME")}:{os.getenv("WIREMOCK_ADMIN_PASSWORD")}".encode()).decode("utf-8")}"
    )
    Mappings.delete_all_mappings()
    for mapping in mappings:
        mapping._id = json.loads(Mappings.create_mapping(mapping).to_json())["id"]
