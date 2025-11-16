import pytest, random, json
from dataclasses import asdict
from decimal import Decimal
from clicker.use_cases.cobank.methods import Cobank
from clicker.use_cases.cobank.models.models import (
    CobankWithdrawRequestBody,
    WithdrawRequestStatus,
    CobankSettingCode,
    WithdrawSettingCode,
    BankID,
)
from clicker.use_cases.cobank.models.db_models.cobankwithdrawrequest import (
    CoBankWithdrawRequest,
)
from clicker.use_cases.wallet.models.db_models.transaction import Transaction


@pytest.fixture
def cobank_user_bank_id() -> int:
    return 90


@pytest.fixture
def cobank_user_mobile() -> str:
    return "09389373005"


@pytest.fixture(scope="module", autouse=True)
def setup_withdraw_admin_settings():
    cobank = Cobank()
    cobank.api.update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_BANKS.value,
        value=json.dumps([BankID.SADERAT.id]),
    )
    cobank.api.update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_CHECK_FEATURE_FLAG.value, value="no"
    )
    cobank.api.update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_ENABLED.value, value="yes"
    )
    cobank.api.update_admin_settings(key=CobankSettingCode.COBANK_WITHDRAW_LIMITS.value)
    cobank.api.update_admin_settings(key=CobankSettingCode.COBANK_WITHDRAW_FEE.value)
    cobank.api.update_admin_settings(
        key=WithdrawSettingCode.MAX_NEW_WITHDRAWAL_REQUEST.value, value="1000"
    )
    cobank.api.update_admin_settings(
        key=WithdrawSettingCode.MAX_VERIFIED_WITHDRAWAL_REQUEST.value, value="1000"
    )


@pytest.mark.cobank_withdraw
def test_cancel_withdraw_request_in_new_status(cobank_user_bank_id):
    amount = random.randint(10_000_000, 1_000_000_000)
    withdraw_response = Cobank().post_cobank_withdraw(
        CobankWithdrawRequestBody(
            destinationBankAccountId=cobank_user_bank_id,
            amount=amount,
        )
    )
    withdraw_record = CoBankWithdrawRequest().fetch_by_id(
        withdraw_response.id.removeprefix("CW")
    )
    wallet_transaction_record = Transaction().fetch_by_id(
        withdraw_record.transaction_id
    )

    assert Decimal(wallet_transaction_record.amount).normalize() == -1 * Decimal(
        withdraw_response.amount
    )

    cancel_response = Cobank().post_cobank_withdraw__id_cancel(
        cobank_withdraw_id=withdraw_response.id
    )
    assert cancel_response.id == withdraw_response.id
    assert cancel_response.status == WithdrawRequestStatus.canceled.value
    assert cancel_response.amount == str(amount)
    assert cancel_response.fulfilledAmount == None
    assert cancel_response.bankAccountId == cobank_user_bank_id
    assert cancel_response.records == []

    withdraw_response = Cobank().get_cobank_withdraw__id(cancel_response.id)

    assert withdraw_response.id == cancel_response.id
    assert withdraw_response.status == WithdrawRequestStatus.canceled.value
    assert withdraw_response.amount == str(amount)
    assert withdraw_response.fulfilledAmount == None
    assert withdraw_response.bankAccountId == cobank_user_bank_id
    assert withdraw_response.records == []

    corrective_wallet_transaction_record: Transaction = Transaction().fetch(
        ref_id=wallet_transaction_record.id
    )[0]

    assert Decimal(corrective_wallet_transaction_record.amount).normalize() == Decimal(
        withdraw_response.amount
    )

    assert corrective_wallet_transaction_record.ref_id == wallet_transaction_record.id
    assert (
        corrective_wallet_transaction_record.wallet_id
        == wallet_transaction_record.wallet_id
    )


@pytest.mark.cobank_withdraw
@pytest.mark.skip
def test_cancel_withdraw_request_with_emergency_cancel(cobank_user_bank_id):
    pass


@pytest.mark.cobank_withdraw
@pytest.mark.skip
def test_cancel_withdraw_request_in_sent_to_provider_status(cobank_user_bank_id):
    pass


@pytest.mark.cobank_withdraw
@pytest.mark.skip
def test_cancel_withdraw_request_in_pending_status(cobank_user_bank_id):
    pass


@pytest.mark.cobank_withdraw
@pytest.mark.skip
def test_cancel_withdraw_request_in_transferred_status(cobank_user_bank_id):
    pass


@pytest.mark.cobank_withdraw
@pytest.mark.skip
def test_cancel_withdraw_request_in_failed_status(cobank_user_bank_id):
    pass


@pytest.mark.cobank_withdraw
@pytest.mark.skip
def test_cancel_withdraw_request_in_canceled_status(cobank_user_bank_id):
    pass


@pytest.mark.cobank_withdraw
@pytest.mark.skip
def test_cancel_withdraw_request_in_unknown_status(cobank_user_bank_id):
    pass


@pytest.mark.cobank_withdraw
@pytest.mark.skip
def test_cancel_withdraw_request_in_transfer_reverted_status(cobank_user_bank_id):
    pass


@pytest.mark.cobank_withdraw
@pytest.mark.skip
def test_cancel_withdraw_request_in_failed_wrong_status(cobank_user_bank_id):
    pass


@pytest.mark.cobank_withdraw
@pytest.mark.skip
def test_cancel_withdraw_request_in_reverted_status(cobank_user_bank_id):
    pass


@pytest.mark.cobank_withdraw
@pytest.mark.skip
def test_cancel_withdraw_request_in_failed_wrong_resolved_status(cobank_user_bank_id):
    pass
