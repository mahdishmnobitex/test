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
def diff_between_pay_and_transaction_report():
    # iterate over status
    # iterate over existence
    # in these tests transaction and trace are eq
    pass


@pytest.mark.skip(reason="Draft - not implemented")
def diff_transaction_and_trace():
    # iterate over status
    # iterate over existence (not common)
    # in these tests transaction and trace are eq
    pass
