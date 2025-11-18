from bs4 import BeautifulSoup
import sqlglot
from sqlglot import exp
from clicker.client.AdminHandler import AdminHandler, AdminCustomRequest

_SQL_FORBID_NODES = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Create,
    exp.Drop,
    exp.Alter,
)
_SQL_MAX_LIMIT = 100


class ExplorerHandler(AdminHandler):
    def __init__(self) -> None:
        super().__init__()
        self.playground_query_path = "/explorer/play/"

    def execute_sql_query(self, sql: str) -> list[dict]:
        """
        Submit a SQL query to the playground, update CSRF token, and return parsed table data.

        Args:
            sql (str): The SQL query string to execute.

        Returns:
            list[dict]: List of dictionaries mapping column names to cell values.

        Raises:
            ValueError: If the CSRF token cannot be retrieved.
            ValueError: If SQL query is not valid.
        """
        self._validate_sql_query(sql)

        resp = self.send_request(
            AdminCustomRequest(
                url_path=self.playground_query_path,
                method="POST",
                data={
                    "database_connection": 1,
                    "sql": sql,
                    "title": "Playground Query",
                },
                params={"rows": self._config.rows},
            )
        )
        return self._parse_table(resp.text)

    @staticmethod
    def _validate_sql_query(query: str, *, dialect: str = "postgres") -> None:
        """
        Validate SQL query for security and compliance with playground constraints.

        Args:
            query (str): The SQL query string to be validated.
            dialect (str, optional): The SQL dialect used for query parsing. Defaults to "postgres".

        Raises:
            ValueError: Raised if the query contains multiple statements.
            ValueError: Raised if the query is not a SELECT statement or SELECT nested within CTEs.
            ValueError: Raised if the query contains disallowed SQL nodes (e.g., DML/DDL).
            ValueError: Raised if the query includes wildcard column selection (`SELECT *`).
            ValueError: Raised if the query does not include a LIMIT clause or if the LIMIT clause
                        exceeds the specified maximum limit.
            ValueError: Raised if the LIMIT clause contains a non-numeric literal.
        """
        statements = sqlglot.parse(query, read=dialect)
        if len(statements) != 1:
            raise ValueError("Only a single SQL statement is allowed.")

        tree = statements[0]
        # Only allow SELECT or WITH ... SELECT statements
        if not isinstance(tree, exp.Select):
            if not (isinstance(tree, exp.With) and isinstance(tree.this, exp.Select)):
                raise ValueError("Only SELECT queries are allowed.")
        # Disallow modification or DDL nodes
        if any(tree.find(node) for node in _SQL_FORBID_NODES):
            raise ValueError("DML/DDL statements are forbidden.")
        # Disallow wildcards
        if tree.find(exp.Star):
            raise ValueError("SELECT * is not allowed. Please list columns explicitly.")

        # Require and enforce LIMIT restriction
        limit = tree.args.get("limit")
        if limit is None:
            raise ValueError(f"LIMIT is required and must be <= {_SQL_MAX_LIMIT}.")
        try:
            n = int(limit.expression.this)
        except Exception:
            raise ValueError("LIMIT must be a numeric literal.")
        if n > _SQL_MAX_LIMIT:
            raise ValueError(f"LIMIT too large: {n} > {_SQL_MAX_LIMIT}.")

    @staticmethod
    def _parse_table(html: str) -> list[dict]:
        """
        Parse HTML table content into a list of dictionaries.

        Args:
            html (str): HTML content containing table.

        Returns:
            list[dict]: List of rows represented as dictionaries. Column header -> value.
        """
        soup = BeautifulSoup(html, "html.parser")
        headers = []
        thead = soup.find("thead", class_="data-headers")
        if thead:
            tr = next((tr for tr in thead.find_all("tr") if not tr.get("class")), None)
            if tr:
                for th in tr.find_all("th", class_="preview-header"):
                    th_classes = th.get("class") or []
                    if "counter" in th_classes:
                        continue
                    span = th.find("span")
                    if span:
                        headers.append(span.get_text(strip=True))
        if not headers:
            return []

        rows = []
        for tr in soup.select("tbody > tr.data-row"):
            # First <td> is generally a counter/row number, so skip
            tds = tr.find_all("td")[1:]
            values = [td.get_text(strip=True) for td in tds[: len(headers)]]
            row = dict(zip(headers, values))
            rows.append(row)
        return rows
