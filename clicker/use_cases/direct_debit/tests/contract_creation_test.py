import pytest
from clicker.use_cases.direct_debit.apis.direct_debit_pay_methods import DirectDebitPay
from clicker.use_cases.direct_debit.apis.direct_debit_payman_methods import (
    DirectDebitPayman,
)
from clicker.use_cases.direct_debit.apis.models import (
    DirectDebitPaymanChangeStatus,
    DirectDebitPaymanStatus,
    PaymanCreationCallbackStatus,
    Contract,
    Bank,
)

@pytest.fixture(scope="module", autouse=True)
def direct_debit_contract_creation_pre_setup():
    payman = DirectDebitPayman()
    payman._cancell_all_contracts()
    yield
    payman._cancell_all_contracts()

@pytest.fixture
def direct_debit_object():
    return DirectDebitPayman()

@pytest.mark.direct_debit
def test_create_contract_with_CANCELLED_status(direct_debit_object):
    direct_debit_object = DirectDebitPayman()
    contract = Contract(
        callback_creation_status=PaymanCreationCallbackStatus.CANCELLED.value,
        bank=Bank(id=3),
        maxTransactionAmount="1300000",
        dailyMaxTransactionCount=1,
        todayTransactionCount=0,
        todayTransactionAmount=str(0),
    )
    direct_debit_object.create_contract(contract=contract)
    Contract.assert_contract_creation(
        contract=Contract.contract_from_dict(direct_debit_object.get_contracts(id=contract.id)[0]),
        expected_contract=contract,
        fields_to_skip={"contractCode"},
    )

@pytest.mark.direct_debit
def test_create_contract_with_INTERNAL_ERROR_status(direct_debit_object):
    direct_debit_object = DirectDebitPayman()
    contract = Contract(
        callback_creation_status=PaymanCreationCallbackStatus.INTERNAL_ERROR.value,
        bank=Bank(id=3),
        maxTransactionAmount="1310000",
        dailyMaxTransactionCount=1,
        todayTransactionCount=0,
        todayTransactionAmount=str(0),
    )
    direct_debit_object.create_contract(contract=contract)

    Contract.assert_contract_creation(
        contract=Contract.contract_from_dict(direct_debit_object.get_contracts(id=contract.id)[0]),
        expected_contract=contract,
        fields_to_skip={"contractCode"},
    )

@pytest.mark.direct_debit
def test_create_contract_with_TIMEOUT_status(direct_debit_object):
    direct_debit_object = DirectDebitPayman()
    contract = Contract(
        callback_creation_status=PaymanCreationCallbackStatus.TIMEOUT.value,
        bank=Bank(id=3),
        maxTransactionAmount="1320000",
        dailyMaxTransactionCount=1,
        todayTransactionCount=0,
        todayTransactionAmount=str(0),
    )
    direct_debit_object.create_contract(contract=contract)

    Contract.assert_contract_creation(
        contract=Contract.contract_from_dict(direct_debit_object.get_contracts(id=contract.id)[0]),
        expected_contract=contract,
        fields_to_skip={"contractCode"},
    )

@pytest.mark.direct_debit
def test_create_contract_with_ACTIVE_status(direct_debit_object):
    direct_debit_object = DirectDebitPayman()
    contract = Contract(
        callback_creation_status=PaymanCreationCallbackStatus.CREATED.value,
        bank=Bank(id=3),
        maxTransactionAmount="1330000",
        dailyMaxTransactionCount=1,
        todayTransactionCount=0,
        todayTransactionAmount=str(0),
    )
    direct_debit_object.create_contract(contract=contract)

    Contract.assert_contract_creation(
        contract=Contract.contract_from_dict(direct_debit_object.get_contracts(id=contract.id)[0]),
        expected_contract=contract,
        fields_to_skip={"contractCode"},
    )

@pytest.mark.skip
def test_contract_creation_errors_in__v1_payman_create():
    # iterate over ContractCreationErrorCode
    assert False

@pytest.mark.skip
def test_contract_creation_error_in__v1_payman_getId():
    # iterate over in PaymanGetIDErrorCodes. wiremock error handling not implemented yet
    assert False

