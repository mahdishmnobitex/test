import os
from enum import Enum
from pydantic import BaseModel, EmailStr, ValidationError
import json


class Environment(str, Enum):
    TESTNET = "testnet"
    MAINNET = "mainnet"


class Config(BaseModel):
    ENVIRONMENT: Environment
    EMAIL: EmailStr
    PASSWORD: str
    OTP_TOKEN: str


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
        return "https://testnetapi.nobitex.ir"

    elif env == "mainnet":
        return "https://api.nobitex.ir"
    else:
        raise ValueError(
            "Invalid environment. Allowed environment are 'testnet' and 'mainnet'."
        )


def get_config() -> Config:
    """
    Retrieves config and returns them as a Config object.

    Raises:
        ValueError: If any of the required environment variables are not set.
    """
    if not os.path.exists("config.json"):
        raise FileNotFoundError(f"Configuration file 'config.json' not found.")

    with open("config.json", "r") as file:
        config_data = json.load(file)

    try:
        config = Config(**config_data)
    except ValidationError as e:
        raise ValueError(f"Invalid configuration: {e}")

    return config
