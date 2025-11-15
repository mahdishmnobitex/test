from dataclasses import dataclass
from typing import Optional
from clicker.client.ApiCall import ApiCall


@dataclass
class User:
    id: int
    username: str
    email: str
    mobile: str
    national_code: str
    user_type: str
    uid: str


def fetch_user_account_by_number(self, user_mobile_number: str) -> Optional[User]:
    """
    Fetch a user record by mobile number.
    """
    query = f"""
        SELECT id, username, email, mobile, national_code, user_type, uid
        FROM accounts_user
        WHERE mobile = {user_mobile_number}
        LIMIT 1
    """
    result = ApiCall().execute_sql_query(query)[0]
    result["uid"]: = result.get("uid", "").replace("-", "")

    return User(**result)
