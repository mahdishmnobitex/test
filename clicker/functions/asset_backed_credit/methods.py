import re
from clicker.api.utils import ApiCall
from clicker.test_data.test_data import TestData


class ABC(ApiCall):
    data = TestData("asset_backed_credit_testdata")
    test_data = data.get_test_data()

    def __init__(self):
        super().__init__()
        self.test_data = ABC.test_data
        self.responses = {}

    def post_otp_request(self, service_id=None) -> dict:
        """
        Sends a POST request to generate an OTP (One-Time Password) for a specific service.
        Parameters:
        - `service_id` (str): The ID of the service for which the OTP is requested.

        Returns:
        - `response` (dict): The response received from the API.
        """
        method = "post"
        url = "/otp/request"
        if service_id is None:
            service_id = self.test_data["service_id"]
        body = {
            "type": "mobile",
            "usage": "grant-financial-service",
            "serviceId": service_id,
        }
        response = self.call(method=method, url=url, body=body)
        return response

    def post_get_otp(self) -> str:
        """
        This method is used to retrieve the OTP code from the "/notifications/list" endpoint.
        The OTP code is extracted from the response body and returned as a string.

        Returns:
        - str: The OTP code as a string.
        """
        method = "post"
        url = "/notifications/list"
        response = self.call(method=method, url=url)
        opt_text = response["response_body"]["notifications"][0]["message"]
        pattern = re.compile(r"کد: (\d{6})")
        match = pattern.search(opt_text)
        otp = match.group(1)
        self.responses["otp"] = otp
        return otp

    def post_services_activate(self, service_id=None, otp=None):
        """
        Activate a service by providing the service ID and OTP.

        Parameters:
        - service_id (str): The ID of the service to activate.

        - otp (str): The OTP (One-Time Password) to be used for activation.

        Returns:
        - `response` (dict): The response received from the API.
        """
        method = "post"
        if service_id is None:
            service_id = self.test_data["service_id"]
        if otp is None:
            otp = self.responses["otp"]
        url = f"/asset-backed-credit/services/{service_id}/activate"
        body = {"otp": otp}
        response = self.call(method=method, url=url, body=body)
        return response
