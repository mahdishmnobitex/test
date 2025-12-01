from clicker.client.models.db_models.queueitem import (
    FeatureFlagsEnum,
    FeatureFlagStatusEnum,
)
from clicker.client.models.admin_crud_action_mode import AdminCRUDActionMode
from clicker.client.base_service import BaseService
from clicker.use_cases.cobank.models.db_models.bankaccount import BankAccount
from requests import Session, Request, Response

from clicker.client.admin.AdminHandler import AdminHandler, AdminCustomRequest
from clicker.client.admin.AdminCronHandler import AdminCronHandler
from clicker.client.models.db_models.queueitem import (
    FeatureFlagsEnum,
    FeatureFlagStatusEnum,
    QueueItem,
)
from clicker.use_cases.cobank.methods import Cobank
from datetime import datetime, timezone, timedelta
from clicker.use_cases.cobank.models.db_models.bankaccount import BankAccount
from clicker.use_cases.cobank.models.db_models.cobankaccount import CobankAccount
from clicker.use_cases.cobank.models.db_models.cobanktransfer import (
    CobankTransfer,
    CobankTransferStatus,
)
from clicker.use_cases.cobank.models.db_models.cobanksettlement import CobankSettlement
from clicker.use_cases.cobank.models.db_models.cobankrefund import CoBankRefund
from clicker.use_cases.cobank.models.db_models.cobankstatement import CobankStatement
from clicker.use_cases.cobank.models.db_models.cobanktransferdiff import (
    CoBankTransferDiff,
)

from qa_wiremock.mocks.jibit_cobank.jibit_wiremock import (
    CobankJibitWiremockManager,
    TransferResponse,
    TransferRecord,
    TransferOrderType,
    JibitErrorResponseData,
)

from qa_wiremock.mocks.jibit_cobank.models import (
    TransferRecordState,
    JibitError,
    JibitErrorCode,
)
from qa_wiremock.mocks.jibit_cobank.models import PaginationSchema, AugmentedStatement
from clicker.client.admin.AdminExplorerHandler import AdminExplorerHandler
from clicker.client.admin.AdminFeatureFlagHandler import AdminFeatureFlagHandler
from clicker.client.admin.AdminCronHandler import AdminCronHandler
from clicker.use_cases.cobank.admin.statement_diff import (
    AdminCobankStatementDiffHandler,
)
from qa_wiremock.mocks.jibit_cobank.jibit_wiremock import (
    CobankJibitWiremockManager,
    TransferResponse,
    TransferRecord,
)
from clicker.use_cases.cobank.models.admin.crons_code import CobankCronCodeNames
from dataclasses import asdict
from clicker.use_cases.cobank.methods import Cobank
from clicker.use_cases.cobank.models.models import (
    CobankWithdrawRequestBody,
    WithdrawRequestStatus,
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
from clicker.client.admin.AdminSettingHandler import AdminSettingHandler
from clicker.client.admin.AdminFeatureFlagHandler import AdminFeatureFlagHandler
from clicker.use_cases.cobank.models.db_models.cobankwithdrawrequest import (
    CoBankWithdrawRequest,
)
from clicker.use_cases.cobank.models.db_models.cobanksettlement import CobankSettlement
from clicker.use_cases.cobank.models.db_models.cobanktransfer import CobankTransfer

from time import sleep
from uuid import uuid4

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
            state=TransferRecordState.SOURCE_PROCESSING.value,
        ),
    ],
)

print(wr_db)
CobankJibitWiremockManager().add_mapping(
    CobankJibitWiremockManager().v1_orders_settelment(
        recordTrackId= wr_db.uuid,
        destinationIban=destinationIban,
        response=JibitErrorResponseData(
            fingerprint="adsdasfasd",
            errors=[
                JibitError(
                    code=JibitErrorCode.BAD_REQUEST.value,
                    message="order [{{jsonPath request.body '$.recordTrackId'}}] already exist",
                )
            ],
        ),
        status=400,
    )
)


AdminCronHandler().run_cron_manually(
    CobankCronCodeNames.SettleWithdrawRequestsCron.value
)
 