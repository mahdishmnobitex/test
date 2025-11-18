from argparse import Action
from math import log
import os
import threading
import pyotp
import time
from requests import Session
from loguru import logger
from .schema.api_client import ApiCallParams
from .config import get_config, get_base_url, get_admin_config
from json import JSONDecodeError
from typing import Any, Optional, Dict, Literal
import json
from urllib.parse import urlparse
from jsonschema import validate, ValidationError
from genson import SchemaBuilder
from bs4 import BeautifulSoup
import sqlglot
from sqlglot import exp
from clicker.client.logger import LogMixin
from clicker.client.models.db_models.queueitem import (
    FeatureFlagsEnum,
    FeatureFlagStatusEnum,
    QueueItem,
)
from clicker.client.models.db_models.user import User
from clicker.client.models.db_models.settings import Settings
from clicker.client.models.admin_crud_action_mode import (
    AdminCRUDActionMode,
)

_SQL_FORBID_NODES = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Create,
    exp.Drop,
    exp.Alter,
)
_SQL_MAX_LIMIT = 100


class Response:
    def __init__(self, status_code, response_body, response_headers, response_time):

        self.status_code = status_code
        self.response_body = response_body
        self.response_headers = response_headers
        self.response_time = response_time


class ApiCall(LogMixin):
    ROBOT_LIBRARY_SCOPE = "GLOBAL"
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self.log("DEBUG", "Initializing API handler")
            config = get_config()
            self._env = config.ENVIRONMENT
            self._base_url = get_base_url(self._env)
            self._email = config.EMAIL
            self._password = config.PASSWORD
            self._otp_token = config.OTP_TOKEN
            self._token = None
            self._session = Session()
            self.is_admin_configured = False
            current_dir = os.path.dirname(os.path.abspath(__file__))
            self._schema_dir = os.path.join(current_dir, "api_schemas")
            if not os.path.exists(self._schema_dir):
                os.makedirs(self._schema_dir)

            if config.REQ_ADMIN:
                self._admin_config = get_admin_config()
                self._admin_session = Session()
                self._admin_session.cookies.set(
                    "sessionid",
                    self._admin_config.SESSIONID,
                    domain=self._admin_config.domain,
                )
                self._admin_session.cookies.set(
                    "csrftoken",
                    self._admin_config.CSRFTOKEN,
                    domain=self._admin_config.domain,
                )
                self._admin_csrfmiddlewaretoken = None
                self._admin_origin = f"https://{self._admin_config.domain}"
                self.is_admin_configured = True

            self._initialized = True

    def _get_schema_path(self, url: str, method: str) -> str:
        """Generate a unique filename for each endpoint and method combination."""
        parsed_url = urlparse(url)
        path = parsed_url.path
        clean_url = path.split("?")[0].replace("/", "_").strip("_")
        return os.path.join(self._schema_dir, f"{method}_{clean_url}.json")

    @staticmethod
    def _generate_schema(data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a JSON schema from response data."""
        builder = SchemaBuilder()
        builder.add_object(data)
        return builder.to_schema()

    def _save_schema(self, endpoint: str, method: str, schema: Dict[str, Any]) -> None:
        """Save schema to a file."""
        schema_path = self._get_schema_path(endpoint, method)
        with open(schema_path, "w") as f:
            json.dump(schema, f, indent=2)

    def _load_schema(self, endpoint: str, method: str) -> Optional[Dict[str, Any]]:
        """Load schema from a file if it exists."""
        schema_path = self._get_schema_path(endpoint, method)
        if os.path.exists(schema_path):
            with open(schema_path, "r") as f:
                return json.load(f)
        return None

    def _validate_response(
        self, endpoint: str, method: str, response_data: Dict[str, Any]
    ) -> bool:
        """Validate response against a stored schema or generate and store a new one."""
        schema = self._load_schema(endpoint, method)

        if schema is None:
            # First time seeing this endpoint, generate and save schema
            schema = self._generate_schema(response_data)
            self._save_schema(endpoint, method, schema)
            self.log(
                "info", f"No schema found. Generated new schema for {method} {endpoint}"
            )
            return True

        try:
            validate(instance=response_data, schema=schema)
            return True
        except ValidationError as e:
            self.log("error", f"Schema validation failed for {endpoint} {e}")
            raise e

    def call(
        self,
        method: str,
        url: str,
        body: dict | None = None,
        headers: dict | None = None,
        params: dict | None = None,
        authentication: bool = True,
        basic_auth: tuple[str, str] | None = None,
        assertion: bool = True,
        expected_status_code: int = 200,
        assertion_field: str = None,
        expected_assertion: str = None,
        schema_validation: bool = False,
        **kwargs,
    ) -> Response:
        """
        Make an HTTP request using the specified method, URL, body, headers, params, authentication, proxy, and basic_auth.

        Parameters:
        - method: A string specifying the HTTP method to use. Must be one of 'get', 'post', 'put', 'delete', or 'patch'.
        - url: A string specifying the URL to send the request to.
        - body (Optional): A dictionary or None, representing the request body.
        - headers (Optional): A dictionary or None, representing the headers to include in the request.
        - params (Optional): A dictionary or None, representing the query parameters to include in the request.
        - authentication (Optional): A boolean indicating whether to include authentication headers in the request. Default is True.
        - basic_auth (Optional): A tuple containing two strings representing the basic authentication username and password. Default is None.
        - assertion: A boolean flag indicating if this request needs assertion or not. Defaults to True.
        - expected_status_code : Expected HTTP status code. Defaults to 200.
        - assertion_field (Optional): Field name to include in the assertion. Defaults to None.
        - expected_assertion (Optional): Additional assertions to include in the request. Defaults to None.
        - **kwargs: Additional keyword arguments to pass to the method.

        Raises:
        - ValueError: If an invalid method is specified.
        - TypeError: If body, headers, params, authentication, proxy, or basic_auth has an incorrect type.
        - ValueError: If basic_auth is not a tuple of two strings.

        Returns:
            Response Object: An object containing the response information.
                - 'status_code' (int): The HTTP status code of the response.
                - 'response_body' (dict | None): The response body as a dictionary, or None if it couldn't be parsed.
                - 'response_headers' (dict): A dictionary containing the response headers.
        """
        # Validate method
        api_params = ApiCallParams(
            method=method,
            url=url,
            body=body,
            headers=headers,
            params=params,
            authentication=authentication,
            basic_auth=basic_auth,
        )
        if authentication and self._token is None:
            self._get_token()

        response = self._make_request(
            api_params.method,
            api_params.url,
            api_params.body,
            api_params.headers,
            api_params.params,
            api_params.basic_auth,
            assertion,
            expected_status_code,
            assertion_field,
            expected_assertion,
            validate_schema=schema_validation,
            **kwargs,
        )
        self.log(
            "debug",
            f"API Call: {method} {url} - Response Time: {response.response_time} - {response.status_code} - {response.response_body}",
        )
        return response

    def _make_request(
        self,
        method: str,
        url: str,
        body: dict | None = None,
        headers: dict | None = None,
        params: dict | None = None,
        basic_auth: tuple[str, str] | None = None,
        assertion: bool = True,
        expected_status_code: int = 200,
        assertion_field: str = None,
        expected_assertion: str = None,
        login_request: bool = False,
        validate_schema: bool = True,
        **kwargs,
    ) -> Response:
        """
        This method makes an HTTP request with the given parameters.

        Parameters:
            method (str): The HTTP request method (e.g., 'GET', 'POST', 'PUT', 'DELETE').
            url (str): The URL to which the request is to be sent.
            body (dict | None, optional): The request body as a dictionary. Defaults to None.
            headers (dict | None, optional): Additional headers to include in the request. Defaults to None.
            params (dict | None, optional): URL parameters to include in the request. Defaults to None.
            proxy (dict[str, str] | None, optional): Proxy settings to use for the request. Defaults to None.
            basic_auth (tuple[str, str] | None, optional): Basic authentication credentials
            Defaults to None.
            login_request (bool, optional): Flag indicating if this request is a login request. Defaults to False.
            **kwargs: Additional keyword arguments that can be passed to the underlying request function.

        Returns:
            dict: A dictionary containing the response information.
                - 'status_code' (int): The HTTP status code of the response.
                - 'response_body' (dict | None): The response body as a dictionary, or None if it couldn't be parsed.
                - 'response_headers' (dict): A dictionary containing the response headers.

        """
        start = time.monotonic()
        url = self._base_url + url
        response = self._session.request(
            method=method,
            url=url,
            data=body,
            headers=headers,
            params=params,
            auth=basic_auth,
        )
        end = time.monotonic()
        response_time = end - start
        try:
            res_body = response.json()
        except JSONDecodeError:
            res_body = response.text
        res_headers = response.headers
        response_body = {
            "created_at": start,
            "url": url,
            "request_method": method,
            "request_body": body,
            "response_status_code": response.status_code,
            "response_body": res_body,
            "response_time": response_time,
        }

        response_object = Response(
            response.status_code, res_body, res_headers, response_time
        )

        if assertion:
            try:
                self._assert_api_response(
                    response_object,
                    url,
                    expected_status_code,
                    assertion_field,
                    expected_assertion,
                )
            except AssertionError as e:
                self.log("error", f"API assertion failed. {e}")
                raise e

        if validate_schema and type(res_body) is dict:
            self._validate_response(url, method, res_body)

        return response_object

    def _generate_otp(self) -> str:
        """
        Generate One-Time Password (OTP)

        Returns:
            str: The generated one-time password.
        """
        secret = self._otp_token
        totp = pyotp.TOTP(secret, interval=30, digits=6)
        otp = totp.now()
        return otp

    def _assert_api_response(
        self,
        response: Response,
        url: str,
        expected_status_code: int = 200,
        extra_assertion_field: str = None,
        expected_extra_assertion: str = None,
    ) -> None:
        try:
            assert response.status_code == expected_status_code
            if extra_assertion_field is not None:
                assert (
                    response.response_body[extra_assertion_field]
                    == expected_extra_assertion
                )
        except AssertionError:
            self.log(
                "Error",
                f"API assertion failed - URL: {url} - Expected status code: {expected_status_code} - Status Code: {response.status_code} Response body: {response.response_body} - Extra assertion field: {extra_assertion_field} - Expected extra assertion: {expected_extra_assertion}",
            )
            raise AssertionError

    def _get_token(self) -> None:
        """
        This method is used to get an authentication token from the API.

        Parameters:
        - None

        Returns:
        - None

        Raises:
        - Exception: If failed to get token from the API.
        """
        username = self._email
        password = self._password
        otp = self._generate_otp()
        req_body = {"username": username, "password": password, "captcha": "api"}
        req_headers = {"X-TOTP": otp, "User-Agent": "TraderBot/Clicker"}
        response = self._make_request(
            method="post",
            url="/auth/login/",
            body=req_body,
            headers=req_headers,
            login_request=True,
        )
        if (
            response.status_code == 200
            and response.response_body.get("status") == "success"
        ):
            token = response.response_body["key"]
            self._token = token
            self._session.headers.update({"Authorization": f"Token {token}"})
            self.log(
                "info",
                f"Token retrieved for {self._email}",
            )
        else:
            self.log(
                "error",
                f"Can't retrieved token, {response.response_body}",
            )
            raise Exception("Failed to get token from API", response.response_body)

    def _logout(self):
        """
        This method is used to destroy the token.
        """
        if self._token:
            self.call(
                method="post",
                url="/auth/logout/",
            )

    def teardown(self) -> None:
        self._logout()
        self.log("info", f"Logged out for {self._email}")

    def _get_initial_token(self) -> str:
        self.check_admin_config()
        url = self._admin_config.ADMIN_BASE_URL
        resp = self._admin_session.get(url)
        resp.raise_for_status()
        token = self._parse_csrf(resp.text)
        if token:
            self._admin_csrfmiddlewaretoken = token
        else:
            raise ValueError("Failed to get csrfmiddlewaretoken token")
        return self._admin_csrfmiddlewaretoken

    @staticmethod
    def _parse_csrf(html: str) -> str | None:
        soup = BeautifulSoup(html, "html.parser")
        tag = soup.find("input", {"name": "csrfmiddlewaretoken", "type": "hidden"})
        return tag["value"] if tag else None

    @staticmethod
    def _parse_table(html: str) -> list[dict]:
        soup = BeautifulSoup(html, "html.parser")
        headers = []
        thead = soup.find("thead", class_="data-headers")
        if thead:
            for tr in thead.find_all("tr"):
                if not tr.get("class"):
                    for th in tr.find_all("th", class_="preview-header"):
                        if "counter" in (th.get("class") or []):
                            continue
                        span = th.find("span")
                        if span:
                            headers.append(span.get_text(strip=True))
                    break
        if not headers:
            return []

        rows = []
        for tr in soup.select("tbody > tr.data-row"):
            tds = tr.find_all("td")[1:]
            values = [td.get_text(strip=True) for td in tds[: len(headers)]]
            rows.append(dict(zip(headers, values)))
        return rows

    def execute_sql_query(
        self,
        sql: str,
    ) -> list[dict]:
        """
        Submit a SQL query, update CSRF token, and return parsed table data.

        Returns:
            A list of dictionaries mapping column names to cell values.

        Raises:
            ValueError: If the CSRF token cannot be retrieved.
            ValueError: If SQL query is not valid.
        """
        self.check_admin_config()
        _validate_sql_query(sql)
        if self._admin_csrfmiddlewaretoken is None:
            self._get_initial_token()

        playground_query_url = f"{self._admin_config.ADMIN_BASE_URL}/explorer/play/"
        data = {
            "csrfmiddlewaretoken": self._admin_csrfmiddlewaretoken,
            "database_connection": 1,
            "sql": sql,
            "title": "Playground Query",
        }
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Origin": self._admin_origin,
        }
        params = {"rows": self._admin_config.rows}
        resp = self._admin_session.request(
            url=playground_query_url,
            method="POST",
            data=data,
            params=params,
            headers=headers,
        )
        resp.raise_for_status()

        # Update the csrfmiddlewaretoken for the next request
        self.update_csrf_token(resp)
        res_text = resp.text
        return self._parse_table(res_text)

    def run_cron_manually(self, cron_code: str):
        """
        HINT: This function triggers a manual run of the cron job.
        Manual execution is allowed, but due to the one-way nature of the task queue,
        there is no guaranteed confirmation that the job actually ran.

        NOTE: If the response returns a 200 status code, it indicates that the request
        has been successfully received by the server.

        EXAMPLE USAGE:
        # Run the 'inquiry_refund_requests' cron job manually
        run_cron_manually("inquiry_refund_requests")
        """
        self.check_admin_config()
        if self._admin_csrfmiddlewaretoken is None:
            self._get_initial_token()

        manual_cron_run_url = (
            f"{self._admin_config.ADMIN_BASE_URL}/management/cronjob-logs/"
        )
        data = {
            "csrfmiddlewaretoken": self._admin_csrfmiddlewaretoken,
            "cron": cron_code,
        }
        headers = {
            "Origin": self._admin_origin,
        }

        resp = self._admin_session.request(
            url=manual_cron_run_url, method="POST", data=data, headers=headers
        )
        resp.raise_for_status()

        # Update the csrfmiddlewaretoken for the next request
        self.update_csrf_token(resp)

    def update_admin_settings(
        self,
        key: str,
        action: AdminCRUDActionMode,
        value: str = "",
    ):
        """
        Create, update, or delete an admin setting based on the provided action.

        Args:
            key (str): The name of the setting to modify.
            action (AdminCRUDActionMode): One of CREATE, UPDATE, or DELETE.
            value (str, optional): The value for creation or update actions.

        Notes:
            - If the given `key` exists and `action` is UPDATE, the setting will be updated with `value`.
            - If the given `key` exists and `action` is DELETE, the setting will be removed.
            - If the given `key` does not exist and `action` is CREATE, the setting will be created with the supplied `value`.
            - Some changes may require application cache refresh for immediate effect.

        Examples:
            # Update a setting:
            update_admin_settings("cobank_withdraw_banks", AdminCRUDActionMode.UPDATE, "[19,12]")

            # Delete a setting:
            update_admin_settings("cobank_withdraw_banks", AdminCRUDActionMode.DELETE)
        """
        self.check_admin_config()

        admin_setting_url = (
            f"{self._admin_config.ADMIN_BASE_URL}/management/nobitex-settings"
        )

        if self._admin_csrfmiddlewaretoken is None:
            self._get_initial_token()

        # Fetch current setting if exists
        setting_query = self.execute_sql_query(
            f"SELECT id, key, value FROM base_settings WHERE key = '{key}' LIMIT 1"
        )
        current_setting = Settings(**setting_query[0]) if setting_query else None

        if action == AdminCRUDActionMode.UPDATE:
            if not current_setting:
                self.log(
                    "DEBUG",
                    "Setting not found in DB for update. Trying to create...",
                )
                return self.update_admin_settings(
                    key=key, action=AdminCRUDActionMode.CREATE, value=value
                )

            if current_setting.key == str(key) and current_setting.value == str(value):
                self.log(
                    "DEBUG",
                    "Setting value matches the requested value; no update needed.",
                )
                return

            resp = self._admin_session.request(
                method="POST",
                url=f"{admin_setting_url}/edit",
                headers={"Origin": self._admin_origin},
                data={
                    "csrfmiddlewaretoken": self._admin_csrfmiddlewaretoken,
                    "key": key,
                    "pk": current_setting.id,
                    "value": value,
                },
            )
            resp.raise_for_status()

        elif action == AdminCRUDActionMode.DELETE:
            if not current_setting:
                self.log(
                    "DEBUG",
                    f"The setting '{key}' has already been deleted.",
                )
                return

            resp = self._admin_session.request(
                method="POST",
                url=f"{admin_setting_url}/delete",
                headers={"Origin": self._admin_origin},
                data={
                    "csrfmiddlewaretoken": self._admin_csrfmiddlewaretoken,
                    "key": key,
                    "pk": current_setting.id,
                },
            )
            resp.raise_for_status()

        elif action == AdminCRUDActionMode.CREATE:
            if current_setting:
                self.log(
                    "DEBUG",
                    f"The setting with key: '{key}' has already been created. Trying to update ...",
                )
                return self.update_admin_settings(
                    key=key, action=AdminCRUDActionMode.UPDATE, value=value
                )
            resp = self._admin_session.request(
                method="POST",
                url=f"{admin_setting_url}/add",
                headers={"Origin": self._admin_origin},
                data={
                    "csrfmiddlewaretoken": self._admin_csrfmiddlewaretoken,
                    "key": key,
                    "value": value,
                },
            )
            resp.raise_for_status()

        # Always attempt to clear cache to reflect changes immediately
        update_cache_response = self._admin_session.request(
            method="POST",
            url=f"{self._admin_config.ADMIN_BASE_URL}/testnet/cache-delete/",
            headers={"Origin": self._admin_origin},
            data={
                "csrfmiddlewaretoken": self._admin_csrfmiddlewaretoken,
                "key_pattern": f"settings_{key}",
            },
        )
        # Don't call raise_for_status() because the cache might already be empty and return 403
        self.update_csrf_token(update_cache_response)

    def update_csrf_token(self, resp) -> str:
        self.check_admin_config()
        new_token = self._parse_csrf(resp.text)
        if new_token:
            self._admin_csrfmiddlewaretoken = new_token
        else:
            raise ValueError("Failed to get csrfmiddlewaretoken token")

    def fetch_user_account_by_number(self, user_mobile_number: str) -> User:
        self.check_admin_config()
        users = self.execute_sql_query(
            f"SELECT id,username,email,mobile,national_code,user_type,uid from accounts_user WHERE mobile = '{user_mobile_number}' LIMIT 1"
        )
        if not users:
            raise ValueError(f"No user found with mobile number: {user_mobile_number}")
        user = users[0]

        user["uid"] = user.get("uid", "").replace("-", "")
        return User(**user)

    def fetch_user_feature_queue_item_id(
        self, key: FeatureFlagsEnum, user: User
    ) -> QueueItem:
        self.check_admin_config()
        record = self.execute_sql_query(
            f"SELECT id,feature,status,user_id from features_queueitem where user_id = '{user.id}' and feature = {key.id} limit 1 "
        )
        if record:
            return QueueItem(**record[0])
        else:
            return None

    def check_admin_config(self) -> None:
        if not self.is_admin_configured:
            raise RuntimeError("Admin is not configured")

    def update_user_feature_flag(
        self,
        key: FeatureFlagsEnum,
        user_mobile_number: str,
        action: AdminCRUDActionMode,
        status: FeatureFlagStatusEnum = None,
    ):
        """
        Updates, creates, or deletes a user feature flag.
        HINT:
            - If action = AdminCRUDActionMode.CREATE:
                Updates the existing feature flag with the provided `status`.
                Raises an error if the flag does not exist.

            - If action = AdminCRUDActionMode.DELETE:
                Deletes the existing feature flag if it exists.
                If it does not exist, no action is taken.

            - If action = AdminCRUDActionMode.UPDATE:
                Creates a new feature flag with the provided `status`.
                If the flag already exists, no new one is created.

        """
        self.check_admin_config()
        if not isinstance(key, FeatureFlagsEnum):
            raise ValueError("key must be a FeatureFlagsEnum")
        if not isinstance(status, FeatureFlagStatusEnum) and status:
            raise ValueError("status must be a FeatureFlagStatusEnum")

        user = self.fetch_user_account_by_number(user_mobile_number)

        if not user:
            raise RuntimeError(f"User with mobile= {user_mobile_number}not found.")

        feature_flag_object = self.fetch_user_feature_queue_item_id(key, user)
        user_feature_flag_url = (
            f"{self._admin_config.ADMIN_BASE_URL}/accounts/{user.uid}/features"
        )
        if self._admin_csrfmiddlewaretoken is None:
            self._get_initial_token()

        if action == AdminCRUDActionMode.UPDATE:
            if not feature_flag_object:
                self.log(
                    "DEBUG",
                    f"Feature flag queue item not found in DB for update. Trying to create...",
                )
                return self.update_user_feature_flag(
                    key=key,
                    user_mobile_number=user_mobile_number,
                    status=status,
                    action=AdminCRUDActionMode.CREATE,
                )
            if (
                feature_flag_object.feature == str(key.id)
                and feature_flag_object.status == str(status.id)
                and feature_flag_object.user_id == str(user.id)
            ):
                self.log(
                    "DEBUG",
                    "Feature flag queue item value matches the requested value; no update needed.",
                )
                return

            resp = self._admin_session.request(
                method="POST",
                url=f"{user_feature_flag_url}/{feature_flag_object.id}/update",
                headers={
                    "Origin": self._admin_origin,
                },
                data={
                    "csrfmiddlewaretoken": self._admin_csrfmiddlewaretoken,
                    "key": key,
                    "user_mobile_number": user_mobile_number,
                    "status": status.id,
                },
            )
            resp.raise_for_status()
            self.update_csrf_token(resp)

        elif action == AdminCRUDActionMode.DELETE:
            if not feature_flag_object:
                self.log(
                    "DEBUG",
                    f"The feature flag {key.value} for user {user_mobile_number} has already been deleted.",
                )
                return
            resp = self._admin_session.request(
                method="POST",
                url=f"{user_feature_flag_url}/{feature_flag_object.id}/delete",
                headers={
                    "Origin": self._admin_origin,
                },
                data={
                    "csrfmiddlewaretoken": self._admin_csrfmiddlewaretoken,
                    "key": key,
                    "user_mobile_number": user_mobile_number,
                },
            )
            resp.raise_for_status()
            self.update_csrf_token(resp)
        elif action == AdminCRUDActionMode.CREATE:
            if feature_flag_object:
                self.log(
                    "DEBUG",
                    f"The feature flag {key.value} for user {user_mobile_number} has already been created. Trying to update ...",
                )
                return self.update_user_feature_flag(
                    key=key,
                    user_mobile_number=user_mobile_number,
                    status=status,
                    action=AdminCRUDActionMode.UPDATE,
                )

            resp = self._admin_session.request(
                method="POST",
                url=f"{user_feature_flag_url}/create",
                headers={
                    "Origin": self._admin_origin,
                },
                data={
                    "csrfmiddlewaretoken": self._admin_csrfmiddlewaretoken,
                    "feature": key.id,
                    "status": status.id,
                    "description": "test",
                },
            )
            resp.raise_for_status()
            self.update_csrf_token(resp)


def _validate_sql_query(query: str, *, dialect: str = "postgres") -> None:
    """
    Validates an SQL query against specific rules and constraints, ensuring it adheres
    to requirements such as statement type, table usage, column usage, and presence of
    a numeric LIMIT clause. The function is designed to enforce these restrictions,
    particularly within the context of SELECT queries.

    Args:
        query (str): The SQL query string to be validated.
        dialect (str, optional): The SQL dialect used for query parsing. Defaults to "postgres".

    Raises:
        ValueError: Raised if the query contains multiple statements.
        ValueError: Raised if the query is not a SELECT statement or SELECT nested within CTEs.
        ValueError: Raised if the query contains disallowed SQL nodes (e.g., DML/DDL).
        ValueError: Raised if the query includes wildcard column selection (`SELECT *`).
        ValueError: Raised if the query does not include a LIMIT clause or if the LIMIT clause
                    exceeds the specified maximum limit.
        ValueError: Raised if the LIMIT clause contains a non-numeric literal.
    """
    # Parse (and ensure the query is a single statement)
    statements = sqlglot.parse(query, read=dialect)
    if len(statements) != 1:
        raise ValueError("Only a single SQL statement is allowed.")

    tree = statements[0]
    # Statement kind checks
    if not isinstance(tree, exp.Select):
        if not (isinstance(tree, exp.With) and isinstance(tree.this, exp.Select)):
            raise ValueError("Only SELECT queries are allowed.")
    if any(tree.find(node) for node in _SQL_FORBID_NODES):
        raise ValueError("DML/DDL statements are forbidden.")

    # Disallow wildcard
    if tree.find(exp.Star):
        raise ValueError("SELECT * is not allowed. List columns explicitly.")

    # Enforce a LIMIT
    limit = tree.args.get("limit")
    if limit is None:
        raise ValueError(f"LIMIT is required and must be <= {_SQL_MAX_LIMIT}.")
    try:
        n = int(limit.expression.this)
    except Exception:
        raise ValueError("LIMIT must be a numeric literal.")
    if n > _SQL_MAX_LIMIT:
        raise ValueError(f"LIMIT too large: {n} > {_SQL_MAX_LIMIT}.")
