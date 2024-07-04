import os

from dotenv import load_dotenv


def get_base_url(env: str):
    """
    Get the base URL based on the environment.

    Parameters:
        env (Literal["testnet", "mainnet"]): The environment to get the base URL for.

    Returns:
        str: The base URL corresponding to the provided environment.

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


def get_env_variables() -> dict:
    """
    Retrieves environment variables and returns them as a dictionary.

    Returns:
        A dictionary containing the retrieved environment variables

    Raises:
        ValueError: If any of the required environment variables are not set.
    """
    load_dotenv()
    keys = [
        ["ENVIRONMENT", True, ["testnet", "mainnet"]],
        ["LOG_LOCATION", True, ["db", "file"]],
        ["LOG_LEVEL", True, ["debug", "info"]],
        ["USER_NAME", False],
        ["PASSWORD", False],
        ["OTP_TOKEN", False],
    ]
    for key in keys:
        if os.environ.get(key[0]) is None:
            raise ValueError(
                f"{key[0]} is not set. Refer to repo README for more details about environment variables."
            )
        elif key[1] and os.environ.get(key[0]) not in key[2]:
            raise ValueError(
                f"{key[0]} has invalid value. Refer to repo README for more details about environment variables."
            )

    config = {
        "env": os.getenv("ENVIRONMENT"),
        "log_location": os.getenv("LOG_LOCATION"),
        "log_level": os.getenv("LOG_LEVEL"),
        "user_name": os.getenv("USER_NAME"),
        "password": os.getenv("PASSWORD"),
        "otp_token": os.getenv("OTP_TOKEN"),
    }

    return config
