import pytest
from clicker.use_cases.cobank.methods import Cobank
from datetime import datetime, timezone, timedelta
from clicker.use_cases.cobank.models.admin.crons_code import CobankCronCodeNames
from clicker.client.models.db_models.user import User
from clicker.use_cases.cobank.models.db_models.bankaccount import BankAccount
from clicker.use_cases.cobank.models.db_models.cobankaccount import CobankAccount
from clicker.use_cases.cobank.models.db_models.cobanktransfer import (
    CobankTransfer,
    CobankTransferStatus,
)
from clicker.use_cases.cobank.models.db_models.cobankrefund import CoBankRefund
from clicker.use_cases.cobank.models.db_models.cobankstatement import (
    CobankStatement,
    StatementStatus,
)
from clicker.use_cases.cobank.models.db_models.cobanktransferdiff import (
    CoBankTransferDiff,
)

from qa_wiremock.mocks.jibit_cobank.jibit_wiremock import (
    CobankJibitWiremockManager,
    TransferResponse,
    TransferRecord,
    TransferOrderType,
)

from qa_wiremock.mocks.jibit_cobank.models import (
    TransferRecordState,
)
from qa_wiremock.mocks.jibit_cobank.models import PaginationSchema, AugmentedStatement
from clicker.client.admin.AdminExplorerHandler import AdminExplorerHandler
from clicker.client.admin.AdminFeatureFlagHandler import AdminFeatureFlagHandler
from clicker.client.admin.AdminCronHandler import AdminCronHandler
from clicker.use_cases.cobank.admin.statement_diff import (
    AdminCobankStatementDiffHandler,
)

from clicker.use_cases.cobank.fixtures.cobank_withdraw_admin_settings import (
    setup_withdraw_admin_settings,
)  # auto-use fixture
from clicker.use_cases.cobank.fixtures.cobank_wiremock import clean  # auto-use fixture


@pytest.fixture
def cobank_user_bank_account() -> BankAccount:
    return BankAccount().fetch_by_id(90)


@pytest.fixture
def cobank_user_account() -> User:
    return AdminFeatureFlagHandler().fetch_user_account_by_number("09389373005")


@pytest.fixture
def cobank_nobitex_withdraw_account() -> CobankAccount:
    return CobankAccount().fetch_by_id("5")


@pytest.fixture
def cobank_nobitex_deposit_account() -> CobankAccount:
    return CobankAccount().fetch_by_id("3")


@pytest.mark.cobank_withdraw
def test_create_diff(
    clean,
    cobank_user_account: User,
    cobank_user_bank_account: BankAccount,
    cobank_nobitex_deposit_account: CobankAccount,
):
    cobank_jibit_wiremock_handler = CobankJibitWiremockManager()
    cron_handler = AdminCronHandler()

    # create and setup mock response for aug-statements
    jibit_mock_aug_statments = [
        AugmentedStatement(
            creditAmount=100_000_000,
            sourceIban=cobank_user_bank_account.shaba_number,
            createdAt=(datetime.now(timezone.utc) - timedelta(hours=72))
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z"),
            timestamp=(datetime.now(timezone.utc) - timedelta(hours=72))
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z"),
        )
    ]
    cobank_jibit_wiremock_handler.add_mapping(
        cobank_jibit_wiremock_handler.v1_orders_augStatement_IBAN_varizPid_waitingForVerify(
            IBAN=cobank_nobitex_deposit_account.iban,
            response=PaginationSchema(
                elements=jibit_mock_aug_statments,
            ),
        )
    )

    # Run crons and fetch corresponding statements from DB, then change their status to refund
    cron_handler.run_cron_manually(CobankCronCodeNames.GetStatementsCron.value)
    cron_handler.run_cron_manually(CobankCronCodeNames.SettleDepositsCron.value)
    from time import sleep

    sleep(3)
    print(jibit_mock_aug_statments[0].referenceNumber)
    statement_record = CobankStatement().fetch(
        provider_statement_id=jibit_mock_aug_statments[0].referenceNumber
    )[0]

    AdminCobankStatementDiffHandler().cobank_statement_change_status(
        statement=statement_record, new_status=StatementStatus.REJECTED
    )
    AdminCobankStatementDiffHandler().cobank_statement_change_status(
        statement=statement_record, new_status=StatementStatus.REFUNDED
    )

    # setup mock response for refund

    jibit_mock_aug_transfer_response = TransferResponse(
        records=[
            TransferRecord(
                state=TransferRecordState.SOURCE_PROCESSING.value
            ),  # to become FAILED 0
            TransferRecord(
                state=TransferRecordState.SOURCE_PROCESSING.value
            ),  # to become TRANSFERRED 1
            TransferRecord(
                state=TransferRecordState.SOURCE_PROCESSING.value
            ),  # to become TRANSFERRED_REVERTED 2
            TransferRecord(
                state=TransferRecordState.FAILED.value
            ),  # to become FAILED_WRONG 3
            TransferRecord(
                state=TransferRecordState.TRANSFERRED.value
            ),  # to become TRANSFERRED_REVERTED 4
            TransferRecord(
                state=TransferRecordState.TRANSFERRED_REVERTED.value
            ),  # to check in first retrive 5
            TransferRecord(
                state=TransferRecordState.FAILED_WRONG.value
            ),  # to check in first retrive 6
            TransferRecord(
                state=TransferRecordState.FAILED.value
            ),  # to check in first retrive 7
            TransferRecord(
                state=TransferRecordState.FAILED.value
            ),  # to check in first retrive 7
        ]
    )
    cobank_jibit_wiremock_handler.add_mapping(
        cobank_jibit_wiremock_handler.v1_orders_augStatement_IBAN_variz_REFRENCENUMBER_fail(
            IBAN=cobank_nobitex_deposit_account.iban,
            response=jibit_mock_aug_statments[0],
            referenceNumber=jibit_mock_aug_statments[0].referenceNumber,
            status=200,
        )
    )
    cobank_jibit_wiremock_handler.v1_orders_augStatement_IBAN_variz_REFRENCENUMBER_fullrefund(
        IBAN=cobank_nobitex_deposit_account.iban,
        response=jibit_mock_aug_statments[0],
        referenceNumber=jibit_mock_aug_statments[0].referenceNumber,
        status=200,
    )

    cobank_jibit_wiremock_handler.add_mapping(
        cobank_jibit_wiremock_handler.v1_orders_augStatement_IBAN_variz_REFRENCENUMBER_refund(
            IBAN=cobank_nobitex_deposit_account.iban,
            referenceNumber=jibit_mock_aug_statments[0].referenceNumber,
            response=jibit_mock_aug_transfer_response,
            status=200,
        )
    )

    # run refund cron and check diff
    AdminCronHandler().run_cron_manually(
        CobankCronCodeNames.RefundRequestsHandlerCron.value
    )
    AdminCronHandler().run_cron_manually(
        CobankCronCodeNames.RefundInquiryRequestsHandlerCron.value
    )
    AdminCronHandler().run_cron_manually(
        CobankCronCodeNames.CobankTransferDiffCron.value
    )

    refund_record = CoBankRefund().fetch(statement_id=statement_record.id)[0]
    transfer_records = CobankTransfer().fetch(refund_request_id=refund_record.id)

    # update transfers and check diff
    jibit_mock_aug_transfer_response.records[0].state = TransferRecordState.FAILED.value
    jibit_mock_aug_transfer_response.records[1].state = (
        TransferRecordState.TRANSFERRED.value
    )
    jibit_mock_aug_transfer_response.records[2].state = (
        TransferRecordState.TRANSFERRED_REVERTED.value
    )
    jibit_mock_aug_transfer_response.records[3].state = (
        TransferRecordState.FAILED_WRONG.value
    )
    jibit_mock_aug_transfer_response.records[4].state = (
        TransferRecordState.TRANSFERRED_REVERTED.value
    )

    # update refund mock response as well
    cobank_jibit_wiremock_handler.add_mapping(
        cobank_jibit_wiremock_handler.v1_orders_augStatement_IBAN_variz_REFRENCENUMBER_refund(
            IBAN=cobank_nobitex_deposit_account.iban,
            referenceNumber=jibit_mock_aug_statments[0].referenceNumber,
            response=jibit_mock_aug_transfer_response,
            status=200,
        )
    )

    cobank_jibit_wiremock_handler.add_mapping(
        cobank_jibit_wiremock_handler.v1_orders_augmented_transfer_list(
            type=TransferOrderType.REFUND,
            state=TransferRecordState.FAILED,
            response=PaginationSchema(
                elements=[jibit_mock_aug_transfer_response.records[0]]
            ),
        )
    )

    cobank_jibit_wiremock_handler.add_mapping(
        cobank_jibit_wiremock_handler.v1_orders_augmented_transfer_list(
            type=TransferOrderType.REFUND,
            state=TransferRecordState.TRANSFERRED_REVERTED,
            response=PaginationSchema(
                elements=[
                    jibit_mock_aug_transfer_response.records[2],
                    jibit_mock_aug_transfer_response.records[4],
                ]
            ),
        )
    )

    cobank_jibit_wiremock_handler.add_mapping(
        cobank_jibit_wiremock_handler.v1_orders_augmented_transfer_list(
            type=TransferOrderType.REFUND,
            state=TransferRecordState.FAILED_WRONG,
            response=PaginationSchema(
                elements=[jibit_mock_aug_transfer_response.records[3]]
            ),
        )
    )

    AdminCronHandler().run_cron_manually(
        CobankCronCodeNames.CobankTransferDiffCron.value
    )

    # fetch transfers and assert
    transfer_records = CobankTransfer().fetch(refund_request_id=refund_record.id)

    for i in transfer_records:
        diff_record = CoBankTransferDiff().fetch(transfer_id=i.id)
        print(diff_record)
        if i.reference_number in (
            jibit_mock_aug_transfer_response.records[0].referenceNumber,
            jibit_mock_aug_transfer_response.records[2].referenceNumber,
            jibit_mock_aug_transfer_response.records[3].referenceNumber,
            jibit_mock_aug_transfer_response.records[4].referenceNumber,
        ):
            assert diff_record[0].transfer_id == i.id
            assert diff_record[0].is_resolved == False
        else:
            assert diff_record == []
