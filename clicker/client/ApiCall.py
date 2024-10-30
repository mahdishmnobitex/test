import os
from datetime import datetime
import threading
import pyotp
from requests import request
from loguru import logger

from .var import get_config, get_base_url


class SingletonMixin(object):
    __singleton_lock = threading.Lock()
    __singleton_instance = None

    @classmethod
    def instance(cls):
        if not cls.__singleton_instance:
            with cls.__singleton_lock:
                if not cls.__singleton_instance:
                    cls.__singleton_instance = cls()
        return cls.__singleton_instance


class Response:
    def __init__(self, status_code, response_body, response_headers):

        self.status_code = status_code
        self.response_body = response_body
        self.response_headers = response_headers


class ApiCall(SingletonMixin):
    ROBOT_LIBRARY_SCOPE = "GLOBAL"
    _is_logger_configured = False

    def __init__(self):
        config = get_config()
        self.env = config.ENVIRONMENT
        self.base_url = get_base_url(self.env)
        self.email = config.EMAIL
        self.password = config.PASSWORD
        self.otp_token = config.OTP_TOKEN
        self.token = None

        if not ApiCall._is_logger_configured:
            if not os.path.exists("logs"):
                os.makedirs("logs")
            logger.add(
                "logs/logs.txt",
                format="{time:YYYY-MM-DD at HH:mm:ss} || {level} || {message}",
            )
            ApiCall._is_logger_configured = True  # Set flag to avoid re-adding handler
        self.logger = logger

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
        assertion: bool = True,
        expected_status_code: int = 200,
        assertion_field: str = None,
        expected_assertion: str = None,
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
        - proxy (Optional): A dictionary or None, specifying the proxy settings for the request.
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
        # TODO REFACTOR WITH PYDANTIC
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
            method,
            url,
            body,
            headers,
            params,
            proxy,
            basic_auth,
            assertion,
            expected_status_code,
            assertion_field,
            expected_assertion,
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
        assertion: bool = True,
        expected_status_code: int = 200,
        assertion_field: str = None,
        expected_assertion: str = None,
        login_request: bool = False,
        **kwargs,
    ) -> Response:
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
            res_body = response.content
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
        if not login_request:
            self.log("info", str(return_body))

        response_object = Response(response.status_code, res_body, res_headers)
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
        return response_object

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
        username = self.email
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
            response.status_code == 200
            and response.response_body.get("status") == "success"
        ):
            token = response.response_body["key"]
            self.token = token
            self.log(
                "info",
                f"Token retrieved for {self.email}",
            )
        else:
            self.log(
                "error",
                f"Can't retrieved token, {response.response_body}",
            )
            raise Exception("Failed to get token from API", response.response_body)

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
                url="/auth/logout/",
            )

    def log(self, level, message, **kwargs):
        """
        Log a message with a specific level.

        Parameters:
            level (str): The level of the log (e.g., 'info', 'debug', 'error').
            message (str): The message to log.
            **kwargs: Any additional data to log.
        """
        log_method = getattr(self.logger, level, self.logger.info)
        log_method(message, **kwargs)

    @staticmethod
    def _get_time() -> datetime:
        """
        Get the current time in UTC.

        datetime: The current time in UTC.
        """
        time = datetime.now()
        return time

    @staticmethod
    def _write_to_mongodb(response: dict) -> None:
        """
        (NOT IMPLEMENTED YET)
        This function writes the given API response data to a MongoDB database.

        Parameters:
        - response (dict): The response data to be written to the database.

        Return Type:
        - None

        Raises:
        - Exception: If there is an error writing the logs to the MongoDB database.
        """
        raise NotImplemented
        # client = None
        # try:
        #     db_name = "framework"
        #     collection_name = "api_calls"
        #     client = connect_to_mongodb()
        #     db = client[db_name]
        #     order_data_collection = db[collection_name]
        #     order_data_collection.insert_one(response)
        #     client.close()
        #
        # except Exception as e:
        #     print(f"Error writing logs to MongoDB: {e}")
        #
        # finally:
        #     if client is not None:
        #         client.close()

    def teardown(self) -> None:
        self._logout()
        self.log("info", f"Logged out for {self.email}")
