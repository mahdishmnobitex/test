import pytest, json
from clicker.use_cases.cobank.methods import Cobank
from clicker.use_cases.cobank.models.models import (
    CobankSettingCode,
    BankID,
)
from clicker.use_cases.cobank.fixtures.cobank_withdraw_admin_settings import (
    setup_withdraw_admin_settings,
)  # auto-use fixture
from clicker.client.models.admin_crud_action_mode import AdminCRUDActionMode


@pytest.fixture
def cobank_user_bank_id():
    return 90


def test_get_cobank_withdraw_banks():
    cobank = Cobank()
    response = cobank.get_cobank_withdrawBanks()
    assert response.get("status") == "ok"
    assert response.get("results") == [f"0{BankID.SADERAT.id}"]


def test_get_cobank_withdraw_banks_without_cobank_setting_admin():
    cobank = Cobank()
    cobank.api.update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_BANKS.value,
        value=json.dumps([]),
        action=AdminCRUDActionMode.UPDATE,
    )
    response = cobank.get_cobank_withdrawBanks()
    assert response.get("status") == "ok"
    assert response.get("results") == []
