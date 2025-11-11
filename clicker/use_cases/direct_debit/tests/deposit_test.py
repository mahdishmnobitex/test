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


@pytest.mark.skip(reason="Draft - not implemented")
def test_deposit_exceeds_daily_transaction_amount():
    pass


@pytest.mark.skip(reason="Draft - not implemented")
def test_deposit_exceeds_daily_transaction_count():
    pass


@pytest.mark.skip(reason="Draft - not implemented")
def test_deposit_exceeds_max_transaction_amount():
    pass


@pytest.mark.skip(reason="Draft - not implemented")
def test_deposit_third_party_error_codes():
    # iterate over PaymanPayErrorCode
    pass


@pytest.mark.skip(reason="Draft - not implemented")
def test_deposit_unexpected_transaction_status():
    # iterate over PaymanPayTransactionStatus
    pass


@pytest.mark.skip(reason="Draft - not implemented")
def test_deposit_third_party_error_causes_contract_status_change():
    # iterate over PaymanPayErrorCode
    pass


@pytest.mark.skip(reason="Draft - not implemented")
def test_deposit_third_party_timeout():
    pass
