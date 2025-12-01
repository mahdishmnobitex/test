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
)

from qa_wiremock.mocks.jibit_cobank.models import (
    TransferRecordState,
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

destinationIban = "IR670190000000118006670009"


CobankJibitWiremockManager().add_mapping(
    CobankJibitWiremockManager().v1_orders_settlement_TRACKID(
        trackId="67d945f4-37c1-4193-b9bb-114ce548dc6f",
        response=TransferResponse(
            **{
                "type": "SETTLEMENT",
                "records": [
                    {
                        "payId": "8fc9e19a-d6ce-4a9d-a807-46df45c7f656",
                        "state": "TRANSFERRED",
                        "amount": 7569334462,
                        "trackId": "67d945f4-37c1-4193-b9bb-114ce548dc6f",
                        "createdAt": "2025-11-23T18:09:35.869Z",
                        "feeAmount": 273935008,
                        "feeStatus": "PAID",
                        "updatedAt": "2025-11-23T18:09:35.869Z",
                        "failReason": "UNKNOWN",
                        "recordType": "PRIME",
                        "transferType": "NORMAL",
                        "destinationIban": "4d1a5b183777d878553e06db6f",
                        "referenceNumber": "29235d71-6108-4a12-9484-beb6996bb323",
                        "sourceAccountIban": "74f5a7e17536a81c7b847650ac",
                        "bankReferenceNumber": "3122bdea-8533-4913-a341-1a1289e56370",
                        "destinationLastName": "4bcc0b09-46f9-4076-9602-f4a650699fa4",
                        "lastSubmitSuccessAt": "2025-11-23T18:09:35.869Z",
                        "destinationFirstName": "0d65c80b-d62b-4ab6-8cdd-72ce6988ecf0",
                        "destinationAccountNumber": "d0c11e95a3e1abb18e1d7510",
                        "archivedRecordReferenceNumber": "",
                    }
                ],
                "trackId": "67d945f4-37c1-4193-b9bb-114ce548dc6f",
                "createdAt": "2025-11-23T18:09:35.869Z",
                "ownerCode": "88fc0033-9e43-4197-b331-a23fab0092bc",
                "updatedAt": "2025-11-23T18:09:35.869Z",
                "primeCount": 5,
                "sourceIban": "36ce555d5ee56da0eb6f52d340",
                "totalAmount": 1401904385,
                "requestChannel": "API",
                "destinationIban": "IR670190000000118006670009",
                "referenceNumber": "3f2403c7-d887-4269-b510-83f51d6ac51a",
            }
        ),
    )
)


AdminCronHandler().run_cron_manually(CobankCronCodeNames.UpdateSettlementsCron.value)
