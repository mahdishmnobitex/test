import pytest, random, json
from typing import Union
from dataclasses import asdict
from clicker.use_cases.cobank.methods import Cobank
from clicker.use_cases.cobank.models import (
    CobankWithdrawRequestBody,
    CobankWithdrawResponse,
    WithdrawRequestStatus,
    CobankSettingCode,
    WithdrawSettingCode,
    CobankWithdrawPaginatedError,
    BankID,
    CobankWithdrawLimitsValues,
    CoBankWithdrawRequestModel,
)
from clicker.client.models import (
    FeatureFlagsEnum,
    FeatureFlagStatusEnum,
    AdminCRUDActionMode,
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


def fetch_cobank_withraw_fee(CoBankWithdrawRequestId) -> CoBankWithdrawRequestModel:
    cobank = Cobank()
    result = cobank.api.execute_sql_query(
        f"""SELECT id, amount, status, created_at, fee, updated_at, settlement_id, target_account_id, transaction_id, wallet_id 
    FROM corporate_banking_CoBankWithdrawRequest where id = {CoBankWithdrawRequestId} limit 1"""
    )[0]
    return CoBankWithdrawRequestModel(**result)
