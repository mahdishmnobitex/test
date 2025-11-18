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


@pytest.mark.skip(reason="Not implemented yet")
def change_contract_status_to_DEACTIVE_and_ACTIVE():
    # what to check? not be able to deposit
    pass


@pytest.mark.skip(reason="Not implemented yet")
def change_contract_status_to_CANCELLED():
    pass


############### update is not implemented in payman methods
@pytest.mark.skip(reason="Not implemented yet")
def update_contract_with_ACTIVE_status():
    pass


@pytest.mark.skip(reason="Not implemented yet")
def update_contract_with_CANCELLED_status():
    pass


@pytest.mark.skip(reason="Not implemented yet")
def update_contract_with_INTERNAL_ERROR_status():
    # iterate over updateContractHtmlPageCode in internal error with Contract update ?RedirectErrorCodes
    pass


@pytest.mark.skip(reason="Not implemented yet")
def update_contract_with_TIMEOUT_status():
    pass


@pytest.mark.skip(reason="Not implemented yet")
def contract_update_errors_in__v1_payman_update():
    # iterate over Contract update ErrorCode
    pass


@pytest.mark.skip(reason="Not implemented yet")
def contract_update_error_in__v1_payman_getId():
    # iterate over in PaymanGetIDErrorCodes. wiremock error handling not implemented yet
    pass
