import random
from typing import Union
from clicker.use_cases.cobank.methods import Cobank
from clicker.use_cases.cobank.models.models import (
    CobankWithdrawRequestBody,
    CobankWithdrawResponse,
    CobankWithdrawPaginatedError,
)


def create_withdraw_request(
    cobank_user_bank_id: int, amount: int = None
) -> Union[CobankWithdrawResponse, CobankWithdrawPaginatedError]:
    if amount is None:
        amount = random.randint(10_000_000, 1_000_000_000)

    cobank = Cobank()
    return cobank.post_cobank_withdraw(
        CobankWithdrawRequestBody(
            destinationBankAccountId=cobank_user_bank_id,
            amount=amount,
        ),
        expected_status_code=200,
    )


def get_cobank_withdraw_request(id: str) -> CobankWithdrawResponse:
    cobank = Cobank()
    return cobank.get_cobank_withdraw__id(cobank_withdraw_id=id)
