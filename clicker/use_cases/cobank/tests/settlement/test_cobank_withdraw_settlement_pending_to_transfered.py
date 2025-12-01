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
from qa_wiremock.mocks.jibit_cobank.models import TransferRecordState
from clicker.client.admin.AdminFeatureFlagHandler import AdminFeatureFlagHandler
from clicker.client.admin.AdminCronHandler import AdminCronHandler
from clicker.use_cases.cobank.fixtures.cobank_base_accounts import (
    cobank_nobitex_deposit_account,
    cobank_nobitex_withdraw_account,
    cobank_user_account,
    cobank_user_bank_account,
)

@pytest.mark.cobank_withdraw
def test_cobank_withdraw_settlement_transfer_in_first_create():

    destinationIban = "IR670190000000118006670333"
    r = Cobank().post_cobank_withdraw(
        request=CobankWithdrawRequestBody(
            destinationBankAccountId="164", amount=100_000_000
        )
    )

    wr_db = CoBankWithdrawRequest().fetch_by_id(r.id.removeprefix("CW"))
    assert wr_db.status == WithdrawStatus.NEW.value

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
    wr_db = CoBankWithdrawRequest().fetch_by_id(r.id.removeprefix("CW"))
    s_db = CobankSettlement().fetch(withdraw_request_id=wr_db.id)[0]
    trs_db = CobankTransfer().fetch(settlement_id=s_db.id)[0]

    assert wr_db.status == WithdrawStatus.SENT_TO_PROVIDER.value
    assert s_db.status == SettlementStatus.BANK_PROCESSING.value
    assert s_db.withdraw_request_id == wr_db.id
    assert trs_db.settlement_id == s_db.id
    assert trs_db.status == CobankTransferStatus.NEW.value

    print(transfer, "\n")
    print(wr_db, "\n")
    print(s_db, "\n")
    print(trs_db, "\n")

    transfer.records[0].state = TransferRecordState.TRANSFERRED.value

    CobankJibitWiremockManager().add_mapping(
        CobankJibitWiremockManager().v1_orders_settlement_TRACKID(
            trackId=wr_db.uuid, response=transfer
        )
    )

    AdminCronHandler().run_cron_manually(
        CobankCronCodeNames.UpdateSettlementsCron.value
    )

    wr_db = CoBankWithdrawRequest().fetch_by_id(r.id.removeprefix("CW"))
    s_db = CobankSettlement().fetch(withdraw_request_id=wr_db.id)[0]
    trs_db = CobankTransfer().fetch(settlement_id=s_db.id)[0]

    assert wr_db.status == WithdrawStatus.DONE.value
    assert s_db.status == SettlementStatus.DONE.value
    assert s_db.withdraw_request_id == wr_db.id
    assert trs_db.settlement_id == s_db.id
    assert trs_db.status == CobankTransferStatus.TRANSFERRED.value
