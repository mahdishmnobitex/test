import pytest, json
from clicker.use_cases.cobank.models.models import (
    BankID,
)
from clicker.use_cases.cobank.models.admin.settings_code import CobankSettingCode
from clicker.client.admin.AdminSettingHandler import AdminSettingHandler
from clicker.client.models.admin_crud_action_mode import AdminCRUDActionMode

AdminSettingHandler().update_admin_settings(
    key=CobankSettingCode.COBANK_WITHDRAW_CHECK_FEATURE_FLAG.value,
    value="no",
    action=AdminCRUDActionMode.UPDATE,
)
