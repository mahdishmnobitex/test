from pydantic import BaseModel, field_validator
from typing import Any


class ApiCallParams(BaseModel):
    method: str
    url: str
    body: dict[str, Any] | None = None
    headers: dict[str, str] | None = None
    params: dict[str, Any] | None = None
    authentication: bool = True
    basic_auth: tuple[str, str] | None = None

    @classmethod
    @field_validator("url")
    def validate_url(cls, v):
        if v[0] != "/":
            raise ValueError("URL must start with a '/'.")
        return v

    @classmethod
    @field_validator("basic_auth")
    def validate_basic_auth(cls, v):
        if v is not None and (
            len(v) != 2 or not all(isinstance(item, str) for item in v)
        ):
            raise ValueError("basic_auth must be a tuple of two strings.")
        return v

    @classmethod
    @field_validator("method")
    def validate_method(cls, v):
        allowed_methods = ["GET", "POST", "PUT", "DELETE", "PATCH"]
        if v.upper() not in allowed_methods:
            raise ValueError(f"Method must be one of {allowed_methods}")
        return v
