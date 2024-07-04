import os
from datetime import datetime, timezone

import pyotp
from requests import request

from clicker.mongo.client import connect_to_mongodb
from .var import get_base_url, get_env_variables


class ApiCall:

    def __init__(self):
        environment = get_env_variables()
        self.env = environment.get("env")
        self.base_url = get_base_url(environment.get("env"))
        self.log_location = environment.get("log_location")
        self.log_level = environment.get("log_level")
        self.user_name = environment.get("user_name")
        self.password = environment.get("password")
        self.otp_token = environment.get("otp_token")
        self.token = None

    def call(
        self,
        method: str,
        url: str,
        body: dict | None = None,
        headers: dict | None = None,
        params: dict | None = None,
        authentication: bool = True,
        proxy: dict[str, str] | None = None,
        basic_auth: tuple[str, str] | None = None,
        **kwargs,
    ):
        """
        Make an HTTP request using the specified method, URL, body, headers, params, authentication, proxy, and basic_auth.

        Parameters:
        - method: A string specifying the HTTP method to use. Must be one of 'get', 'post', 'put', 'delete', or 'patch'.
        - url: A string specifying the URL to send the request to.
        - body: A dictionary or None, representing the request body.
        - headers: A dictionary or None, representing the headers to include in the request.
        - params: A dictionary or None, representing the query parameters to include in the request.
        - authentication: A boolean indicating whether to include authentication headers in the request. Default is True.
        - proxy: A dictionary or None, specifying the proxy settings for the request.
        - basic_auth: A tuple containing two strings representing the basic authentication username and password. Default is None.
        - **kwargs: Additional keyword arguments to pass to the method.

        Raises:
        - ValueError: If an invalid method is specified.
        - TypeError: If body, headers, params, authentication, proxy, or basic_auth has an incorrect type.
        - ValueError: If basic_auth is not a tuple of two strings.

        Returns:
            dict: A dictionary containing the response information.
                - 'status_code' (int): The HTTP status code of the response.
                - 'response_body' (dict | None): The response body as a dictionary, or None if it couldn't be parsed.
        """
        # Validate method
        if method not in ["get", "post", "put", "delete", "patch"]:
            raise ValueError(
                "Invalid method. Allowed methods are 'get', 'post', 'put', 'delete' and 'patch'"
            )
        # Validate url
        if url is None:
            raise TypeError("URL is a required parameter")
        elif url[0] != "/":
            raise ValueError("URL must start with a '/'.")

        # Validate body, headers, and params
        if body is not None and not isinstance(body, dict):
            raise TypeError("body must be a dictionary or None.")
        if headers is not None and not isinstance(headers, dict):
            raise TypeError("headers must be a dictionary or None.")
        if params is not None and not isinstance(params, dict):
            raise TypeError("params must be a dictionary or None.")

        # Validate authentication
        if not isinstance(authentication, bool):
            raise TypeError("authentication must be a boolean.")

        # Validate proxy
        if proxy is not None and not isinstance(proxy, dict):
            raise TypeError("proxy must be a dictionary or None.")

        # Validate basic_auth
        if basic_auth is not None and not isinstance(basic_auth, tuple):
            raise TypeError("basic_auth must be a tuple or None.")
        elif isinstance(basic_auth, tuple) and (
            len(basic_auth) != 2
            or not all(isinstance(item, str) for item in basic_auth)
        ):
            raise ValueError("basic_auth must be a tuple of two strings.")
        if headers is None:
            headers = {}
        if authentication:
            if self.token is not None:
                headers["Authorization"] = f"token {self.token}"
            else:
                self._get_token()
                headers["Authorization"] = f"token {self.token}"

        response = self._make_request(
            method, url, body, headers, params, proxy, basic_auth
        )
        return response

    def _make_request(
        self,
        method: str,
        url: str,
        body: dict | None = None,
        headers: dict | None = None,
        params: dict | None = None,
        proxy: dict[str, str] | None = None,
        basic_auth: tuple[str, str] | None = None,
        login_request: bool = False,
        **kwargs,
    ) -> dict:
        """
        This method make an HTTP request with the given parameters.

        Parameters:
            method (str): The HTTP request method (e.g., 'GET', 'POST', 'PUT', 'DELETE').
            url (str): The URL to which the request is to be sent.
            body (dict | None, optional): The request body as a dictionary. Defaults to None.
            headers (dict | None, optional): Additional headers to include in the request. Defaults to None.
            params (dict | None, optional): URL parameters to include in the request. Defaults to None.
            proxy (dict[str, str] | None, optional): Proxy settings to use for the request. Defaults to None.
            basic_auth (tuple[str, str] | None, optional): Basic authentication credentials as a tuple of username and password. Defaults to None.
            login_request (bool, optional): Flag indicating if this request is a login request. Defaults to False.
            **kwargs: Additional keyword arguments that can be passed to the underlying request function.

        Returns:
            dict: A dictionary containing the response information.
                - 'status_code' (int): The HTTP status code of the response.
                - 'response_body' (dict | None): The response body as a dictionary, or None if it couldn't be parsed.
                - 'response_headers' (dict): A dictionary containing the response headers.

        """
        start = self._get_time()
        url = self.base_url + url
        response = request(
            method=method,
            url=url,
            data=body,
            headers=headers,
            proxies=proxy,
            params=params,
            auth=basic_auth,
        )
        end = self._get_time()
        time = end - start
        response_time = time.total_seconds()
        try:
            res_body = response.json()
        except Exception:
            res_body = None
        res_headers = response.headers
        return_body = {
            "created_at": start,
            "url": url,
            "request_method": method,
            "request_body": body,
            "response_status_code": response.status_code,
            "response_body": res_body,
            "response_time": response_time,
        }

        try:
            if not login_request:
                self._write_log(return_body)
        except Exception:
            print("Failed to write logs, skipping.")

        return {
            "status_code": response.status_code,
            "response_body": res_body,
            "response_headers": res_headers,
        }

    def _generate_otp(self) -> str:
        """
        Generate One-Time Password (OTP)

        Returns:
            str: The generated one-time password.
        """
        secret = self.otp_token
        totp = pyotp.TOTP(secret, interval=30, digits=6)
        otp = totp.now()
        return otp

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
        username = self.user_name
        password = self.password
        otp = self._generate_otp()
        req_body = {"username": username, "password": password, "captcha": "api"}
        req_headers = {"X-TOTP": otp}
        response = self._make_request(
            method="post",
            url="/auth/login/",
            body=req_body,
            headers=req_headers,
            login_request=True,
        )
        if (
            response["status_code"] == 200
            and response["response_body"].get("status") == "success"
        ):
            token = response["response_body"]["key"]
            self.token = token
            self._write_log(f"Time: {self._get_time()} - Token retrieved for {self.user_name}\n", log_type="internal")
        else:
            self._write_log(f"Time: {self._get_time()} - Can't retrieved token, {response["response_body"]}\n", log_type="internal")
            raise Exception("Failed to get token from API", response["response_body"])

    def _write_log(self, data: dict | str, log_type: str = "api"):
        log = None
        if self.log_location == "db":
            self._write_to_mongodb(data)
        elif self.log_location == "file":
            if not os.path.exists("../../logs"):
                os.makedirs("../../logs")
            if log_type == "api":
                if self.log_level == "info":
                    log = f"[INFO] Time: {data.get('created_at')} - URLl {data.get('url')} - Status Code: {data.get('response_status_code')}\n"
                elif self.log_level == "debug":
                    log = f"[DEBUG] Time: {data.get('created_at')} - URL: {data.get('url')} - Req_Body: {data.get('request_body')} - Status Code: {data.get('response_status_code')} - Res_Body: {data.get('response_body')} - Response Time: {data.get('response_time')}\n"
            elif log_type == "internal":
                log = f"[INTERNAL] {data}"
            with open("../../logs/logs.txt", "a", encoding='utf-8') as f:
                f.write(log)

    def _logout(self):
        """
            This method is used to destroy the token from the server.

                Parameters:
                - None

                Returns:
                - dict: response data

                Raises:
                - None
                """
        if self.token:
            response = self.call(
                method="post",
                url="/auth/login/",
            )
            return response

    @staticmethod
    def _get_time() -> datetime:
        """
        Get the current time in UTC.

        datetime: The current time in UTC.
        """
        time = datetime.now(tz=timezone.utc)
        return time

    @staticmethod
    def _write_to_mongodb(response: dict) -> None:
        """
        This function writes the given API response data to a MongoDB database.

        Parameters:
        - response (dict): The response data to be written to the database.

        Return Type:
        - None

        Raises:
        - Exception: If there is an error writing the logs to the MongoDB database.
        """
        client = None
        try:
            db_name = "framework"
            collection_name = "api_calls"
            client = connect_to_mongodb()
            db = client[db_name]
            order_data_collection = db[collection_name]
            order_data_collection.insert_one(response)
            client.close()

        except Exception as e:
            print(f"Error writing logs to MongoDB: {e}")

        finally:
            if client is not None:
                client.close()
