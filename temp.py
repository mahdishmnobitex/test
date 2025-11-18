from clicker.client.models.db_models.queueitem import (
    FeatureFlagsEnum,
    FeatureFlagStatusEnum,
)
from clicker.client.models.admin_crud_action_mode import AdminCRUDActionMode
from clicker.client.base_service import BaseService
from clicker.use_cases.cobank.models.db_models.bankaccount import BankAccount
from requests import Session, Request, Response

from clicker.client.AdminHandler import AdminHandler, AdminCustomRequest
from clicker.client.ExplorerHandler import ExplorerHandler

print(BankAccount().fetch_by_id(90))
print(BankAccount().fetch_by_id(91))
print(BankAccount().fetch_by_id(89))