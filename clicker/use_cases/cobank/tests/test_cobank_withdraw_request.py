import pytest, random, json
from dataclasses import asdict
from clicker.use_cases.cobank.methods import Cobank
from clicker.use_cases.cobank.models.models import (
    CobankWithdrawRequestBody,
    WithdrawRequestStatus,
    CobankSettingCode,
    WithdrawSettingCode,
    CobankWithdrawPaginatedError,
    BankID,
    CobankWithdrawLimitsValues,
)
from clicker.client.models.db_models.queueitem import (
    FeatureFlagsEnum,
    FeatureFlagStatusEnum,
)
from clicker.client.models.admin_crud_action_mode import AdminCRUDActionMode
from clicker.use_cases.cobank.tests.helpers import (
    create_withdraw_request,
    get_cobank_withdraw_request,
)
from clicker.use_cases.cobank.fixtures.cobank_withdraw_admin_settings import (
    setup_withdraw_admin_settings,
)  # auto-use fixture
from clicker.client.admin.AdminSettingHandler import AdminSettingHandler
from clicker.client.admin.AdminFeatureFlagHandler import AdminFeatureFlagHandler


@pytest.fixture
def cobank_user_bank_id() -> int:
    return 90


@pytest.fixture
def cobank_user_mobile() -> str:
    return "09389373005"


@pytest.mark.cobank_withdraw
def test_create_cobank_withdraw_request(cobank_user_bank_id):
    amount = random.randint(10_000_000, 1_000_000_000)
    withdraw_response = Cobank().post_cobank_withdraw(
        CobankWithdrawRequestBody(
            destinationBankAccountId=cobank_user_bank_id,
            amount=amount,
        )
    )
    assert withdraw_response.id.startswith("CW")
    assert withdraw_response.status == WithdrawRequestStatus.new.value
    assert withdraw_response.amount == str(amount)
    assert withdraw_response.fulfilledAmount == None
    assert withdraw_response.bankAccountId == cobank_user_bank_id
    assert withdraw_response.records == []


@pytest.mark.cobank_withdraw
def test_get_cobank_withdraw_request_detail(cobank_user_bank_id):
    random_withdraw_respones = create_withdraw_request(
        cobank_user_bank_id=cobank_user_bank_id
    )
    withdraw_response = get_cobank_withdraw_request(random_withdraw_respones.id)
    assert random_withdraw_respones.id == withdraw_response.id
    assert random_withdraw_respones.status == withdraw_response.status
    assert random_withdraw_respones.amount == withdraw_response.amount
    assert random_withdraw_respones.fulfilledAmount == withdraw_response.fulfilledAmount
    assert random_withdraw_respones.bankAccountId == withdraw_response.bankAccountId
    assert random_withdraw_respones.createdAt == withdraw_response.createdAt
    assert random_withdraw_respones.records == withdraw_response.records


@pytest.mark.cobank_withdraw
def test_create_cobank_withdraw_below_min(cobank_user_bank_id):
    cobank = Cobank()
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_LIMITS.value,
        value=json.dumps(
            asdict(
                CobankWithdrawLimitsValues(
                    min_amount=str(200_000),
                    max_amount=str(2_000_000),
                    should_check_max_amount=True,
                )
            )
        ),
        action=AdminCRUDActionMode.UPDATE,
    )
    response = cobank.post_cobank_withdraw(
        request=CobankWithdrawRequestBody(
            destinationBankAccountId=cobank_user_bank_id, amount=199_999
        ),
        expected_status_code=400,
    )
    assert response.status == "failed"
    assert response.code == "AmountTooLow"


@pytest.mark.cobank_withdraw
def test_create_withdraw_with_not_cobank_banks(cobank_user_bank_id):
    cobank = Cobank()
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_BANKS.value,
        value=json.dumps([]),
        action=AdminCRUDActionMode.UPDATE,
    )
    response = create_withdraw_request(cobank_user_bank_id)
    assert response.id.startswith("W")


@pytest.mark.cobank_withdraw
def test_create_withdraw_with_zero_amount(cobank_user_bank_id):
    cobank = Cobank()
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_LIMITS.value,
        action=AdminCRUDActionMode.UPDATE,
    )

    response = cobank.post_cobank_withdraw(
        request=CobankWithdrawRequestBody(
            destinationBankAccountId=cobank_user_bank_id,
            amount=0,
        ),
        expected_status_code=404,
    )

    expected = CobankWithdrawPaginatedError(
        status="failed",
        code="ParseError",
        message="Only positive values are allowed for monetary values.",
    )
    assert response.status == expected.status
    assert response.code == expected.code
    assert response.message == expected.message


@pytest.mark.cobank_withdraw
def test_create_withdraw_with_negative_amount(cobank_user_bank_id):
    cobank = Cobank()
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_LIMITS.value,
        action=AdminCRUDActionMode.UPDATE,
    )

    response = cobank.post_cobank_withdraw(
        request=CobankWithdrawRequestBody(
            destinationBankAccountId=cobank_user_bank_id,
            amount=-10000000,
        ),
        expected_status_code=404,
    )

    expected = CobankWithdrawPaginatedError(
        status="failed",
        code="ParseError",
        message="Only positive values are allowed for monetary values.",
    )

    assert response.status == expected.status
    assert response.code == expected.code
    assert response.message == expected.message


@pytest.mark.cobank_withdraw
def test_create_withdraw_with_bank_not_found(cobank_user_bank_id):
    cobank = Cobank()
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_LIMITS.value,
        action=AdminCRUDActionMode.UPDATE,
    )

    response = cobank.post_cobank_withdraw(
        request=CobankWithdrawRequestBody(
            destinationBankAccountId=10,
            amount=10000000,
        ),
        expected_status_code=404,
    )

    expected = CobankWithdrawPaginatedError(
        status="failed",
        code="BankAccountNotFound",
        message="BankAccount not found",
    )

    assert response.status == expected.status
    assert response.code == expected.code
    assert response.message == expected.message


@pytest.mark.cobank_withdraw
@pytest.mark.parametrize(
    "cobank_withdraw_check_feature_flag,cobank_withdraw_enabled,user_has_feature_flag",
    [
        ("yes", "yes", True),
        ("yes", "no", True),
        ("no", "yes", True),
        ("no", "no", True),
        ("yes", "yes", False),
        ("yes", "no", False),
        ("no", "yes", False),
        ("no", "no", False),
    ],
)
def test_withdraw_request_with_missing_flags(
    cobank_user_bank_id,
    cobank_withdraw_check_feature_flag,
    cobank_withdraw_enabled,
    user_has_feature_flag,
    cobank_user_mobile,
):
    """Verify withdraw behavior depending on admin and user feature flag combinations."""

    cobank = Cobank()

    # Configure allowed banks
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_BANKS.value,
        value=json.dumps(
            [BankID.SADERAT.id],
        ),
        action=AdminCRUDActionMode.UPDATE,
    )

    # Configure system-level settings
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_CHECK_FEATURE_FLAG.value,
        value=cobank_withdraw_check_feature_flag,
        action=AdminCRUDActionMode.UPDATE,
    )
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_ENABLED.value,
        value=cobank_withdraw_enabled,
        action=AdminCRUDActionMode.UPDATE,
    )

    # Configure user-level feature flag
    AdminFeatureFlagHandler().update_user_feature_flag(
        key=FeatureFlagsEnum.COBANK_WITHDRAW,
        user_mobile_number=cobank_user_mobile,
        status=(
            FeatureFlagStatusEnum.DONE
            if user_has_feature_flag
            else FeatureFlagStatusEnum.FAILED
        ),
        action=AdminCRUDActionMode.UPDATE,
    )

    response = create_withdraw_request(cobank_user_bank_id)
    if cobank_withdraw_enabled == "no" or (
        cobank_withdraw_check_feature_flag == "yes" and not user_has_feature_flag
    ):
        assert response.id.startswith(
            "W"
        ), f"Expected legacy withdraw ID, got {response.id}"
    else:
        # Otherwise, should process in new cobank mode
        assert response.id.startswith(
            "CW"
        ), f"Expected Cobank withdraw ID, got {response.id}"


@pytest.mark.cobank_withdraw
def test_withdraw_request_with_deleted_flag(
    cobank_user_bank_id,
    cobank_user_mobile,
):
    cobank = Cobank()
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_BANKS.value,
        value=json.dumps([BankID.SADERAT.id]),
        action=AdminCRUDActionMode.UPDATE,
    )

    # Configure system-level settings
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_CHECK_FEATURE_FLAG.value,
        value="yes",
        action=AdminCRUDActionMode.UPDATE,
    )
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_ENABLED.value,
        value="yes",
        action=AdminCRUDActionMode.UPDATE,
    )

    # Configure user-level feature flag
    AdminFeatureFlagHandler().update_user_feature_flag(
        key=FeatureFlagsEnum.COBANK_WITHDRAW,
        user_mobile_number=cobank_user_mobile,
        status=FeatureFlagStatusEnum.WAITING,
        action=AdminCRUDActionMode.DELETE,
    )

    response = create_withdraw_request(cobank_user_bank_id)
    assert response.id.startswith(
        "W"
    ), f"Expected legacy withdraw ID, got {response.id}"


@pytest.mark.cobank_withdraw
def test_withdraw_request_with_waiting_flag(
    cobank_user_bank_id,
    cobank_user_mobile,
):
    cobank = Cobank()
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_BANKS.value,
        value=json.dumps([BankID.SADERAT.id]),
        action=AdminCRUDActionMode.UPDATE,
    )

    # Configure system-level settings
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_CHECK_FEATURE_FLAG.value,
        value="yes",
        action=AdminCRUDActionMode.UPDATE,
    )
    AdminSettingHandler().update_admin_settings(
        key=CobankSettingCode.COBANK_WITHDRAW_ENABLED.value,
        value="yes",
        action=AdminCRUDActionMode.UPDATE,
    )

    # Configure user-level feature flag
    AdminFeatureFlagHandler().update_user_feature_flag(
        key=FeatureFlagsEnum.COBANK_WITHDRAW,
        user_mobile_number=cobank_user_mobile,
        status=FeatureFlagStatusEnum.WAITING,
        action=AdminCRUDActionMode.UPDATE,
    )

    response = create_withdraw_request(cobank_user_bank_id)
    assert response.id.startswith(
        "W"
    ), f"Expected legacy withdraw ID, got {response.id}"
