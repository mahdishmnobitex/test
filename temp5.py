# import pytest
# from uuid import uuid4

# from clicker.client.admin.AdminCronHandler import AdminCronHandler
# from clicker.client.admin.AdminExplorerHandler import AdminExplorerHandler
# from clicker.client.admin.AdminFeatureFlagHandler import AdminFeatureFlagHandler
# from clicker.client.models.admin_crud_action_mode import AdminCRUDActionMode
# from clicker.client.models.db_models.queueitem import (
#     FeatureFlagsEnum,
#     FeatureFlagStatusEnum,
# )
# from clicker.client.models.db_models.user import User

# from clicker.use_cases.cobank.admin.statement_diff import (
#     AdminCobankStatementDiffHandler,
# )
# from clicker.use_cases.cobank.methods import Cobank
# from clicker.use_cases.cobank.models.admin.crons_code import CobankCronCodeNames
# from clicker.use_cases.cobank.models.db_models.bankaccount import BankAccount
# from clicker.use_cases.cobank.models.db_models.cobankaccount import CobankAccount
# from clicker.use_cases.cobank.models.db_models.cobankrefund import CoBankRefund
# from clicker.use_cases.cobank.models.db_models.cobanksettlement import CobankSettlement
# from clicker.use_cases.cobank.models.db_models.cobankstatement import (
#     CobankStatement,
#     StatementStatus,
# )
# from clicker.use_cases.cobank.models.db_models.cobanktransfer import (
#     CobankTransfer,
#     CobankTransferStatus,
#     CobankTransferRecordType,
# )
# from clicker.use_cases.cobank.models.db_models.cobanktransferdiff import (
#     CoBankTransferDiff,
# )
# from clicker.use_cases.cobank.models.db_models.cobankwithdrawrequest import (
#     CoBankWithdrawRequest,
# )
# from clicker.use_cases.cobank.models.models import (
#     BankID,
#     CobankCronCodeNames,
#     CobankWithdrawLimitsValues,
#     CobankWithdrawPaginatedError,
#     CobankWithdrawRequestBody,
#     WithdrawRequestStatus,
# )
# from clicker.use_cases.cobank.models.admin.crons_code import CobankCronCodeNames
# from clicker.use_cases.cobank.models.admin.settings_code import (
#     CobankSettingCode,
#     WithdrawSettingCode,
# )

# from qa_wiremock.mocks.jibit_cobank.jibit_wiremock import (
#     CobankJibitWiremockManager,
#     TransferOrderType,
#     TransferRecord,
#     TransferResponse,
# )
# from qa_wiremock.mocks.jibit_cobank.models import (
#     AugmentedStatement,
#     PaginationSchema,
#     TransferRecordRecordType,
#     TransferRecordState,
# )
# from qa_wiremock.scripts.teardown import run as teardown

# from clicker.use_cases.cobank.fixtures.cobank_withdraw_admin_settings import (
#     setup_withdraw_admin_settings,
# )  # auto-use fixture
# from clicker.use_cases.cobank.fixtures.cobank_wiremock import clean  # auto-use fixture


i = {
    "d": 3,
    "c": 54
}

for item in i.keys():
    print(item)
