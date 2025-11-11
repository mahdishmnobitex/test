import os
from enum import Enum
from pydantic import BaseModel, EmailStr, ValidationError, computed_field
import json
from urllib.parse import urlparse


class Environment(str, Enum):
    TESTNET = "testnet"
    MAINNET = "mainnet"


class Config(BaseModel):
    ENVIRONMENT: Environment
    EMAIL: EmailStr
    PASSWORD: str
    OTP_TOKEN: str
    REQ_ADMIN: bool = False


class AdminConfig(BaseModel):
    SESSIONID: str
    CSRFTOKEN: str
    ADMIN_BASE_URL: str

    @computed_field
    @property
    def domain(self) -> str:
        return urlparse(self.ADMIN_BASE_URL).hostname

    @computed_field
    @property
    def rows(self) -> int:
        return 100


def get_base_url(env: str):
    """
    Get the base URL based on the environment.
    Raises:
        ValueError: If the environment is not 'testnet' or 'mainnet'.
    """
    if env not in ["testnet", "mainnet"]:
        raise ValueError(
            "Invalid environment. Allowed environment are 'testnet' and 'mainnet'."
        )

    if env == "testnet":
        return "https://testnetapiv2.nobitex.ir"

    elif env == "mainnet":
        return "https://apiv2.nobitex.ir"
    else:
        raise ValueError(
            "Invalid environment. Allowed environment are 'testnet' and 'mainnet'."
        )


def _config(config_file) -> Config | AdminConfig:
    """
    Retrieves config and returns them as a Config object.

    Raises:
        ValueError: If any of the required environment variables are not set.
    """
    valid_configs = ["config.json", "admin_config.json"]
    if config_file not in valid_configs:
        raise ValueError(
            f"Invalid config file. Allowed config files are {valid_configs}"
        )
    if not os.path.exists(config_file):
        raise FileNotFoundError(f"Configuration file {config_file} not found.")

    with open(config_file, "r") as file:
        config_data = json.load(file)

    try:
        if config_file == "config.json":
            config = Config(**config_data)
        else:
            config = AdminConfig(**config_data)
    except ValidationError as e:
        raise ValueError(f"Invalid configuration: {e}")

    return config


def get_config() -> Config:
    return _config("config.json")


def get_admin_config() -> AdminConfig:
    return _config("admin_config.json")
