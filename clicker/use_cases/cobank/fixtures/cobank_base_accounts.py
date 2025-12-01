import pytest
from clicker.client.admin.AdminFeatureFlagHandler import AdminFeatureFlagHandler
from clicker.use_cases.cobank.models.db_models.cobankaccount import CobankAccount
from clicker.use_cases.cobank.models.db_models.bankaccount import BankAccount
from clicker.client.models.db_models.user import User


@pytest.fixture
def cobank_user_account() -> User:
    return AdminFeatureFlagHandler().fetch_user_account_by_number("09389373005")


@pytest.fixture
def cobank_nobitex_withdraw_account() -> CobankAccount:
    return CobankAccount().fetch_by_id("5")


@pytest.fixture
def cobank_nobitex_deposit_account() -> CobankAccount:
    return CobankAccount().fetch_by_id("3")


@pytest.fixture
def cobank_user_bank_account() -> BankAccount:
    return BankAccount().fetch_by_id(90)
