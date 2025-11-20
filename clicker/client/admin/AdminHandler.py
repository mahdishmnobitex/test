import threading
from requests import Session, Response
from clicker.client.config import get_admin_config
from typing import Optional, Dict, Literal, Any
from bs4 import BeautifulSoup
from clicker.client.logger import LogMixin


class AdminCustomRequest:
    """Custom request object for admin operations."""

    def __init__(
        self,
        url_path: str,
        method: Literal[
            "GET", "OPTIONS", "HEAD", "POST", "PUT", "PATCH", "DELETE"
        ] = "POST",
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.url_path = url_path
        self.method = method
        self.data = data or {}
        self.params = params or {}
        self.headers = headers or {}


class AdminHandler(LogMixin):
    """Singleton handler for admin operations with CSRF token management."""

    _instance: Optional["AdminHandler"] = None
    _lock = threading.Lock()

    def __new__(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self.log("DEBUG", "Initializing Admin Handler")
        self._config = get_admin_config()
        self._config.ADMIN_BASE_URL = f"https://{self._config.domain}"
        self._session = Session()
        self._session.cookies.set(
            "sessionid",
            self._config.SESSIONID,
            domain=self._config.domain,
        )
        self._session.cookies.set(
            "csrftoken",
            self._config.CSRFTOKEN,
            domain=self._config.domain,
        )
        self._csrfmiddlewaretoken: Optional[str] = None

        self._initialized = True

    def _get_initial_token(self) -> str:
        """Fetch initial CSRF token from the admin page."""
        resp = self._session.get(self._config.ADMIN_BASE_URL)
        resp.raise_for_status()
        token = self._parse_csrfmiddlewaretoken(resp.text)
        if token:
            self._csrfmiddlewaretoken = token
        else:
            raise ValueError("Failed to get csrfmiddlewaretoken")
        return self._csrfmiddlewaretoken

    def _update_csrf_token(self, resp: Response) -> str:
        """Update CSRF token from response."""
        new_token = self._parse_csrfmiddlewaretoken(resp.text)
        if new_token:
            self._csrfmiddlewaretoken = new_token
        else:
            raise ValueError("Failed to get csrfmiddlewaretoken from response")
        return new_token

    @staticmethod
    def _parse_csrfmiddlewaretoken(html: str) -> Optional[str]:
        """Parse CSRF token from HTML content."""
        soup = BeautifulSoup(html, "html.parser")
        tag = soup.find("input", {"name": "csrfmiddlewaretoken", "type": "hidden"})
        return tag.get("value") if tag else None

    def send_request(self, request: AdminCustomRequest , skip_csrf_update: bool = False) -> Optional[Response]:
        """Send an admin request with proper CSRF token handling."""
        if not isinstance(request, AdminCustomRequest):
            raise TypeError("Request must be an instance of AdminCustomRequest")

        if self._csrfmiddlewaretoken is None:
            self._get_initial_token()

        if not request.url_path.startswith("/") or request.url_path.startswith("//"):
            raise ValueError("Request URL Path must start with exactly one '/'")

        # Prepare request data with CSRF token
        request_data = request.data.copy()
        request_data["csrfmiddlewaretoken"] = self._csrfmiddlewaretoken

        request_header = request.headers.copy()
        request_header["Origin"] = self._config.ADMIN_BASE_URL
        request_header["Content-Type"] = "application/x-www-form-urlencoded"

        response = self._session.request(
            method=request.method,
            url=f"{self._config.ADMIN_BASE_URL + request.url_path}",
            headers=request_header,
            data=request_data,
            params=request.params,
        )

        if not skip_csrf_update:
            self._update_csrf_token(response)
        return response
