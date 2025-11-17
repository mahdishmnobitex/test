import pytest, json
from clicker.use_cases.cobank.methods import Cobank
from clicker.use_cases.cobank.models.models import (
    CobankSettingCode,
    BankID,
)
from clicker.client.models.admin_crud_action_mode import AdminCRUDActionMode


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
        action=AdminCRUDActionMode.DELETE,
    )
    cobank.api.update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_FEE.value,
        action=AdminCRUDActionMode.DELETE,
    )
