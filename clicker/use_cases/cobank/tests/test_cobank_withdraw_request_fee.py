import pytest, json
from dataclasses import asdict
from decimal import Decimal
from clicker.use_cases.cobank.methods import Cobank
from clicker.use_cases.cobank.models.models import (
    CobankSettingCode,
    BankID,
    CobankWithdrawLimitsValues,
    CobankWithdrawFeeValues,
)
from clicker.use_cases.cobank.tests.helpers import create_withdraw_request
from clicker.use_cases.cobank.models.db_models.cobankwithdrawrequest import (
    CoBankWithdrawRequest,
)
from clicker.client.models.admin_crud_action_mode import AdminCRUDActionMode
from clicker.use_cases.cobank.fixtures.cobank_withdraw_admin_settings import (
    setup_withdraw_admin_settings,
) # auto-use fixture 

@pytest.fixture
def cobank_user_bank_id() -> int:
    return 90


@pytest.fixture
def cobank_user_mobile() -> str:
    return "09389373005"


@pytest.fixture(scope="module", autouse=True)
def setup_withdraw_admin_settings():
    cobank = Cobank()
    cobank.api.update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_BANKS.value,
        value=json.dumps([BankID.SADERAT.id]),
        action=AdminCRUDActionMode.UPDATE,
    )
    cobank.api.update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_CHECK_FEATURE_FLAG.value,
        value="no",
        action=AdminCRUDActionMode.UPDATE,
    )
    cobank.api.update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_ENABLED.value,
        value="yes",
        action=AdminCRUDActionMode.UPDATE,
    )
    cobank.api.update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_LIMITS.value,
        value=json.dumps(asdict(CobankWithdrawLimitsValues())),
        action=AdminCRUDActionMode.UPDATE,
    )
    cobank.api.update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_FEE.value,
        value=json.dumps(
            asdict(
                CobankWithdrawFeeValues(
                    min=str(30_000),
                    max=str(70_000),
                    rate=str(0.005),
                    chunk_size=str(100_000_000),
                )
            )
        ),
        action=AdminCRUDActionMode.UPDATE,
    )


@pytest.mark.parametrize(
    "amount,expected_fee",
    [
        (200_029_999, 140_000),
        (200_029_999 + 1, 170_000),
        (200_029_999 + 2, 170_000),
        (50_000_000, 70_000),
        (10_000_000, 50_000),
        (150_000, 30_000),
        (100_000_001, 70_000),
    ],
)
def test_cobank_withdraw_fee_calculation(cobank_user_bank_id, amount, expected_fee):
    response = create_withdraw_request(
        cobank_user_bank_id=cobank_user_bank_id, amount=amount
    )
    withdraw_id = response.id
    record = CoBankWithdrawRequest().fetch_by_id(withdraw_id.replace("CW", ""))
    assert Decimal(record.fee) == Decimal(expected_fee)
    assert Decimal(record.amount) == Decimal(amount)
