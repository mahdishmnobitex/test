import pytest, json
from uuid import uuid4
from clicker.use_cases.cobank.methods import Cobank
from clicker.use_cases.cobank.models.models import (
    CobankWithdrawRequestBody,
    WithdrawRequestStatus,
    CobankSettingCode,
    WithdrawSettingCode,
    CobankWithdrawPaginatedError,
    BankID,
    CobankWithdrawLimitsValues,
    CobankCronCodeNames,
)
from clicker.client.models.db_models.queueitem import (
    FeatureFlagsEnum,
    FeatureFlagStatusEnum,
)
from clicker.client.models.admin_crud_action_mode import AdminCRUDActionMode
from clicker.client.models.db_models.user import User
from clicker.use_cases.cobank.models.db_models.bankaccount import BankAccount
from clicker.use_cases.cobank.models.db_models.cobankaccount import CobankAccount
from clicker.use_cases.cobank.models.db_models.cobanktransfer import CobankTransfer
from clicker.use_cases.cobank.models.db_models.cobanksettlement import CobankSettlement
from clicker.use_cases.cobank.models.db_models.cobankwithdrawrequest import (
    CoBankWithdrawRequest,
)
from qa_wiremock.mocks.jibit_cobank.jibit_wiremock import (
    CobankJibitWiremockManager,
    TransferResponse,
    TransferRecord,
)

from qa_wiremock.mocks.jibit_cobank.models import (
    TransferRecordRecordType,
    TransferRecordState,
)
from clicker.use_cases.cobank.fixtures.cobank_withdraw_admin_settings import (
    setup_withdraw_admin_settings,
)  # auto-use fixture
from qa_wiremock.mocks.jibit_cobank.models import PaginationSchema, AugmentedStatement


@pytest.fixture
def cobank_user_bank_account() -> BankAccount:
    return BankAccount().fetch_by_id(90)


@pytest.fixture
def cobank_user_account() -> User:
    return Cobank().api.fetch_user_account_by_number("09389373005")


@pytest.fixture
def cobank_nobitex_withdraw_account() -> CobankAccount:
    return CobankAccount().fetch_by_id("5")

@pytest.fixture
def cobank_nobitex_deposit_account() -> CobankAccount:
    return CobankAccount().fetch_by_id("3")


@pytest.mark.cobank_withdraw
def test_create_diff(
    cobank_user_account: User,
    cobank_user_bank_account: BankAccount,
    cobank_nobitex_deposit_account: CobankAccount,
):
    cobank = Cobank()
    cobank_wiremock = CobankJibitWiremockManager()
    aug_statments = []
    for _ in range(2):
        aug_statments.append(
            AugmentedStatement(
                creditAmount=100_000_000,
                bankTransactionId=68516514,
                sourceIban=cobank_user_bank_account.shaba_number,
            )
        )

    cobank_wiremock.add_mapping(
        cobank_wiremock.v1_orders_augStatement_IBAN_varizPid_waitingForVerify(
            IBAN=cobank_nobitex_deposit_account.iban,
            response=PaginationSchema(elements=aug_statments),

        )
    )
    cobank.api.run_cron_manually(CobankCronCodeNames.GetStatementsCron.value)
    cobank.api.run_cron_manually(CobankCronCodeNames.SettleDepositsCron.value)
    
    cobank.api.execute_sql_query
    # cobank_
    # withdraw_response = cobank.post_cobank_withdraw(
    #     CobankWithdrawRequestBody(
    #         destinationBankAccountId=cobank_user_bank_account.id,
    #         amount=amount,
    #     )
    # )
    # cobank_wiremock.add_mapping(
    #     cobank_wiremock.v1_orders_settelment(
    #         destinationIban=cobank_nobitex_account.id,
    #         response=mock_transfer_reponse,
    #         status=200,
    #     )
    # )
    # withdraw_request = CoBankWithdrawRequest().fetch_by_id(
    #     withdraw_response.id.removeprefix("CW")
    # )
    # withdraw_request.settlement_id = 1  # temp

    # cobank.api.run_cron_manually(cron_code=CobankCronCodeNames.UpdateSettlementsCron)

    # withdraw_settlement = CobankSettlement().fetch_by_id(withdraw_request.settlement_id)
    # CobankTransfer().fetch(settlement_id=withdraw_settlement.id)
