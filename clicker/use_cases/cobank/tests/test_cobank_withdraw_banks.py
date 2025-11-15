import pytest, random, json
from clicker.use_cases.cobank.methods import Cobank
from clicker.use_cases.cobank.models.models import (
    CobankSettingCode,
    BankID,
)


@pytest.fixture
def cobank_user_bank_id():
    return 90


@pytest.fixture(scope="module", autouse=True)
def setup_withdraw_admin_settings():
    cobank = Cobank()
    cobank.api.update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_BANKS.value,
        value=json.dumps([BankID.SADERAT.id]),
    )
    cobank.api.update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_CHECK_FEATURE_FLAG.value, value="no"
    )
    cobank.api.update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_ENABLED.value, value="yes"
    )


def test_get_cobank_withdraw_banks():
    cobank = Cobank()
    response = cobank.get_cobank_withdrawBanks()
    assert response.get("status") == "ok"
    assert response.get("results") == [f"0{BankID.SADERAT.id}"]


def test_get_cobank_withdraw_banks_without_cobank_setting_admin():
    cobank = Cobank()
    cobank.api.update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_BANKS.value, value=json.dumps([])
    )
    response = cobank.get_cobank_withdrawBanks()
    assert response.get("status") == "ok"
    assert response.get("results") == []
