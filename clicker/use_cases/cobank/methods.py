from typing import Union, List
from clicker.client.ApiCall import ApiCall
import threading
from clicker.use_cases.cobank.models import (
    CobankWithdrawRecordResponse,
    CobankWithdrawRequestBody,
    CobankWithdrawResponse,
    CobankWithdrawPaginatedError,
    UserWithdrawRequestHistory,
)


class Cobank(ApiCall):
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
            super().__init__()
            self._initialized = True

    def get_deposit_info(self):
        try:
            return self.call(
                method="get",
                url="/cobank/deposit-info",
                expected_status_code=200,
            ).response_body
        except Exception as e:
            self.log.error("Failed to get /cobank/deposit-info")
            raise

    def get_card_deposit_info(self):
        try:
            return self.call(
                method="get", url="/cobank/card-deposit-info", expected_status_code=200
            ).response_body
        except Exception as e:
            self.log.error("Failed to get /cobank/card-deposit-info")
            raise

    def _cobank_withdraw_response_parse(self, response: dict) -> CobankWithdrawResponse:
        records = []
        for record_data in response.get("records"):
            records.append(CobankWithdrawRecordResponse(**record_data))
        response.pop("records")
        return CobankWithdrawResponse(
            **response,
            records=records,
        )

    def post_cobank_withdraw(
        self, request: CobankWithdrawRequestBody, expected_status_code=200
    ) -> Union[CobankWithdrawResponse, CobankWithdrawPaginatedError]:
        try:
            payload = {
                "destinationBankAccountId": request.destinationBankAccountId,
                "amount": request.amount,
            }
            response = self.call(
                method="post",
                url="/cobank/withdraw",
                body=payload,
                expected_status_code=expected_status_code,
            ).response_body
            if expected_status_code == 200:
                return self._cobank_withdraw_response_parse(response.get("result"))
            else:
                return CobankWithdrawPaginatedError(**response)

        except Exception as e:
            self.log.error(f"Failed to withdraw from /cobank/withdraw: {e}")
            raise

    def get_cobank_withdraw__id(
        self, cobank_withdraw_id: str, expected_status_code=200
    ) -> Union[CobankWithdrawResponse, CobankWithdrawPaginatedError]:
        try:
            response = self.call(
                method="get",
                url=f"/cobank/withdraw/{cobank_withdraw_id}",
                expected_status_code=expected_status_code,
            ).response_body

            if expected_status_code == 200:
                return self._cobank_withdraw_response_parse(response.get("result"))
            else:
                return CobankWithdrawPaginatedError(**response)

        except Exception as e:
            self.log.error(
                f"Failed to get withdraw from /cobank/withdraw?id={cobank_withdraw_id} {e}"
            )
            raise

    def post_cobank_withdraw__id_cancel(
        self, cobank_withdraw_id: str, expected_status_code=200
    ) -> Union[CobankWithdrawResponse, CobankWithdrawPaginatedError]:
        try:
            response = self.call(
                method="post",
                url=f"/cobank/withdraw/{cobank_withdraw_id}/cancel",
                expected_status_code=expected_status_code,
            ).response_body

            if expected_status_code == 200:
                return self._cobank_withdraw_response_parse(response.get("result"))
            else:
                return CobankWithdrawPaginatedError(**response)

        except Exception as e:
            self.log.error(
                f"Failed to cancel withdraw from /cobank/withdraw?id={cobank_withdraw_id}/cancel {e}"
            )
            raise

    def get_cobank_withdrawInfo(self) -> List:
        try:
            return self.call(
                method="get",
                url="/cobank/withdraw-info",
                expected_status_code=200,
            ).response_body
        except Exception as e:
            self.log.error(f"Failed to get /cobank/withdraw-info: {e}")
            raise

    def get_users_wallets_withdraws_list(
        self, page=1, wallet_type="all"
    ) -> List[UserWithdrawRequestHistory]:
        withdraws = []
        try:
            response = self.call(
                method="get",
                url="/users/wallets/withdraws/list",
                expected_status_code=200,
                params={"page": page, "type": wallet_type},
            ).response_body.get("withdraws")
            for r in response:
                withdraws.append(UserWithdrawRequestHistory(**r))
            return withdraws
        except Exception as e:
            self.log.error(f"Failed to get /users/wallets/withdraws/list {e}")
            raise
