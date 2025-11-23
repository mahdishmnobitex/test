import pytest, json
from clicker.use_cases.cobank.models.models import (
    BankID,
)
from clicker.use_cases.cobank.models.admin.settings_code import CobankSettingCode
from clicker.client.admin.AdminSettingHandler import AdminSettingHandler
from clicker.client.models.admin_crud_action_mode import AdminCRUDActionMode


@pytest.fixture(scope="module", autouse=True)
def setup_withdraw_admin_settings():
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_BANKS.value,
        value=json.dumps([BankID.SADERAT.id]),
        action=AdminCRUDActionMode.UPDATE,
    )
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_CHECK_FEATURE_FLAG.value,
        value="no",
        action=AdminCRUDActionMode.UPDATE,
    )
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_ENABLED.value,
        value="yes",
        action=AdminCRUDActionMode.UPDATE,
    )
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_LIMITS.value,
        action=AdminCRUDActionMode.DELETE,
    )
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_FEE.value,
        action=AdminCRUDActionMode.DELETE,
    )
