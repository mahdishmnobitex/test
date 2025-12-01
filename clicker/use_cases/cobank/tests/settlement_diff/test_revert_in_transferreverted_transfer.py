import pytest
from uuid import uuid4
from clicker.use_cases.cobank.methods import Cobank
from clicker.use_cases.cobank.models.models import CobankWithdrawRequestBody
from clicker.use_cases.cobank.models.admin.crons_code import CobankCronCodeNames
from clicker.client.models.db_models.user import User
from clicker.use_cases.cobank.models.db_models.bankaccount import BankAccount
from clicker.use_cases.cobank.models.db_models.cobankaccount import CobankAccount
from clicker.use_cases.cobank.models.db_models.cobanktransfer import (
    CobankTransfer,
    CobankTransferStatus,
)
from clicker.use_cases.cobank.models.db_models.cobanksettlement import (
    CobankSettlement,
    SettlementStatus,
)
from clicker.use_cases.cobank.models.db_models.cobankwithdrawrequest import (
    CoBankWithdrawRequest,
    WithdrawStatus,
)
from qa_wiremock.mocks.jibit_cobank.jibit_wiremock import (
    CobankJibitWiremockManager,
    TransferResponse,
    TransferRecord,
    TransferOrderType,
)
from qa_wiremock.mocks.jibit_cobank.models import TransferRecordState, PaginationSchema
from clicker.client.admin.AdminFeatureFlagHandler import AdminFeatureFlagHandler
from clicker.client.admin.AdminCronHandler import AdminCronHandler
from clicker.use_cases.cobank.fixtures.cobank_base_accounts import (
    cobank_nobitex_deposit_account,
    cobank_nobitex_withdraw_account,
    cobank_user_account,
    cobank_user_bank_account,
)


@pytest.mark.cobank_withdraw
def test_revert_in_transferreverted_transfer():

    destinationIban = "IR670190000000118006670333"
    r = Cobank().post_cobank_withdraw(
        request=CobankWithdrawRequestBody(
            destinationBankAccountId="164", amount=100_000_000
        )
    )

    wr_db = CoBankWithdrawRequest().fetch_by_id(r.id.removeprefix("CW"))
    transfer = TransferResponse(
        destinationIban=destinationIban,
        referenceNumber=str(uuid4()),
        trackId=wr_db.uuid,
        type=TransferOrderType.SETTLEMENT.value,
        records=[
            TransferRecord(
                referenceNumber=str(uuid4()),
                trackId=wr_db.uuid,
                state=TransferRecordState.RECEIVED.value,
            )
        ],
    )

    CobankJibitWiremockManager().add_mapping(
        CobankJibitWiremockManager().v1_orders_settelment(
            recordTrackId=wr_db.uuid,
            destinationIban=destinationIban,
            response=transfer,
        )
    )

    AdminCronHandler().run_cron_manually(
        CobankCronCodeNames.SettleWithdrawRequestsCron.value
    )

    transfer.records[0].state = TransferRecordState.TRANSFERRED.value

    CobankJibitWiremockManager().add_mapping(
        CobankJibitWiremockManager().v1_orders_settlement_TRACKID(
            trackId=wr_db.uuid, response=transfer
        )
    )

    AdminCronHandler().run_cron_manually(
        CobankCronCodeNames.UpdateSettlementsCron.value
    )

    transfer.records[0].state = TransferRecordState.TRANSFERRED_REVERTED.value
    from time import sleep

    sleep(60)
    wr_db = CoBankWithdrawRequest().fetch_by_id(r.id.removeprefix("CW"))
    s_db = CobankSettlement().fetch(withdraw_request_id=wr_db.id)[0]
    trs_db = CobankTransfer().fetch(settlement_id=s_db.id)[0]

    CobankJibitWiremockManager().add_mapping(
        CobankJibitWiremockManager().v1_orders_augmented_transfer_list(
            state=TransferRecordState.TRANSFERRED_REVERTED,
            type=TransferOrderType.SETTLEMENT,
            response=PaginationSchema(elements=transfer.records),
        )
    )

    AdminCronHandler().run_cron_manually(
        CobankCronCodeNames.CobankTransferDiffCron.value
    )

