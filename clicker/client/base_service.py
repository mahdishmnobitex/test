from clicker.client.ApiCall import ApiCall
from clicker.client.storage import StorageMixin
from clicker.client.logger import LogMixin


class BaseService(StorageMixin, LogMixin):
    """Base class for all services"""

    def __init__(self):
        self.api = ApiCall()
        self.log("info", f"{self.logger_name} service initializing")

    def call(
        self,
        method: str,
        url: str,
        body: dict | None = None,
        headers: dict | None = None,
        params: dict | None = None,
        authentication: bool = True,
        basic_auth: tuple[str, str] | None = None,
        assertion: bool = True,
        expected_status_code: int = 200,
        assertion_field: str = None,
        expected_assertion: str = None,
        schema_validation: bool = False,
        **kwargs,
    ):
        return self.api.call(
            method=method,
            url=url,
            body=body,
            headers=headers,
            params=params,
            authentication=authentication,
            basic_auth=basic_auth,
            assertion=assertion,
            expected_status_code=expected_status_code,
            assertion_field=assertion_field,
            expected_assertion=expected_assertion,
            schema_validation=schema_validation,
            **kwargs,
        )

    def execute_sql_query(self, sql: str) -> list[dict]:
        """
        Submit a SQL query, update CSRF token, and return parsed table data.

        Returns:
            A list of dictionaries mapping column names to cell values.

        Raises:
            ValueError: If the CSRF token cannot be retrieved.
            ValueError: If SQL query is not valid.
        """
        return self.api.execute_sql_query(sql=sql)
