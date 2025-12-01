from clicker.client.admin.AdminHandler import AdminHandler, AdminCustomRequest
from clicker.use_cases.cobank.models.db_models.cobankstatement import CobankStatement
from clicker.use_cases.cobank.models.db_models.cobankstatement import StatementStatus


class AdminCobankStatementDiffHandler(AdminHandler):
    """
    This class serves as the handler for the following admin page:
    AdminBaseUrl/co-bank/cobank-withdraw-diff-list/
    """

    def __init__(self):
        super().__init__()

    def cobank_settlement_resolve(
        self, statement: CobankStatement, new_status: StatementStatus
    ):
        update_statement_url_path = "/co-bank/ajax-update-statement"

        response = self.send_request(
            AdminCustomRequest(
                url_path=update_statement_url_path,
                method="GET",
                params={"id": statement.id, "status": new_status.value},
                headers={"x-requested-with": "XMLHttpRequest"},
            ),
            skip_csrf_update=True,
        )

    def cobank_settlement_revert(
        self, statement: CobankStatement, new_status: StatementStatus
    ):
        update_statement_url_path = "/co-bank/ajax-update-statement"

        response = self.send_request(
            AdminCustomRequest(
                url_path=update_statement_url_path,
                method="GET",
                params={"id": statement.id, "status": new_status.value},
                headers={"x-requested-with": "XMLHttpRequest"},
            ),
            skip_csrf_update=True,
        )


    def cobank_settlement_renew():
        pass
