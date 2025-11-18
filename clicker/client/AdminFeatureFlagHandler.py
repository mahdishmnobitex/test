from argparse import Action
from math import log
import os
import threading
import pyotp
import time
from requests import Session, Request
from loguru import logger
from .schema.api_client import ApiCallParams
from .config import get_config, get_base_url, get_admin_config
from json import JSONDecodeError
from typing import Any, Optional, Dict, Literal
import json
from urllib.parse import urlparse
from jsonschema import validate, ValidationError
from genson import SchemaBuilder
from bs4 import BeautifulSoup
import sqlglot
from sqlglot import exp
from clicker.client.logger import LogMixin
from clicker.client.models.db_models.queueitem import (
    FeatureFlagsEnum,
    FeatureFlagStatusEnum,
    QueueItem,
)
from clicker.client.models.db_models.user import User
from clicker.client.models.db_models.settings import Settings
from clicker.client.models.admin_crud_action_mode import (
    AdminCRUDActionMode,
)
from requests import Session, Request, Response

_SQL_FORBID_NODES = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Create,
    exp.Drop,
    exp.Alter,
)
_SQL_MAX_LIMIT = 100


class AdminHandler(LogMixin):
    ROBOT_LIBRARY_SCOPE = "GLOBAL"
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        self.log("DEBUG", "Initializing Admin Handler")
        self._config = get_admin_config()
        self._session = Session()
        self._session.cookies.set(
            "sessionid",
            self._config.SESSIONID,
            domain=self._config.domain,
        )
        self._session.cookies.set(
            "csrftoken",
            self._config.CSRFTOKEN,
            domain=self._config.domain,
        )

        self._csrfmiddlewaretoken = None
        self._admin_origin = f"https://{self._config.domain}"

    def _get_initial_token(self) -> str:
        url = self._config.ADMIN_BASE_URL
        resp = self._session.get(url)
        resp.raise_for_status()
        token = self._parse_csrf(resp.text)

        if token:
            self._csrfmiddlewaretoken = token
        else:
            raise ValueError("Failed to get csrfmiddlewaretoken token")
        return self._csrfmiddlewaretoken

    def _update_csrfmiddlewaretoken(self, resp: Response) -> None:
        self.check_admin_config()
        url = self._config.ADMIN_BASE_URL

        if self._csrfmiddlewaretoken:
            pass

        self.check_admin_config()
        new_token = self._parse_csrf(resp.text)
        if new_token:
            self._csrfmiddlewaretoken = new_token
        else:
            raise ValueError("Failed to get csrfmiddlewaretoken token")

    @classmethod
    def _request_maker(self):
        return

    @staticmethod
    def _parse_csrf(html: str) -> str | None:
        soup = BeautifulSoup(html, "html.parser")
        tag = soup.find("input", {"name": "csrfmiddlewaretoken", "type": "hidden"})
        return tag["value"] if tag else None

    
    def update_admin_settings(
        self,
        key: str,
        action: AdminCRUDActionMode,
        value: str = "",
    ):
        """
        Create, update, or delete an admin setting based on the provided action.

        Args:
            key (str): The name of the setting to modify.
            action (AdminCRUDActionMode): One of CREATE, UPDATE, or DELETE.
            value (str, optional): The value for creation or update actions.

        Notes:
            - If the given `key` exists and `action` is UPDATE, the setting will be updated with `value`.
            - If the given `key` exists and `action` is DELETE, the setting will be removed.
            - If the given `key` does not exist and `action` is CREATE, the setting will be created with the supplied `value`.
            - Some changes may require application cache refresh for immediate effect.

        Examples:
            # Update a setting:
            update_admin_settings("cobank_withdraw_banks", AdminCRUDActionMode.UPDATE, "[19,12]")

            # Delete a setting:
            update_admin_settings("cobank_withdraw_banks", AdminCRUDActionMode.DELETE)
        """
        self.check_admin_config()

        admin_setting_url = f"{self._config.ADMIN_BASE_URL}/management/nobitex-settings"

        if self._csrfmiddlewaretoken is None:
            self._get_initial_token()

        # Fetch current setting if exists
        setting_query = self.execute_sql_query(
            f"SELECT id, key, value FROM base_settings WHERE key = '{key}' LIMIT 1"
        )
        current_setting = Settings(**setting_query[0]) if setting_query else None

        if action == AdminCRUDActionMode.UPDATE:
            if not current_setting:
                self.log(
                    "DEBUG",
                    "Setting not found in DB for update. Trying to create...",
                )
                return self.update_admin_settings(
                    key=key, action=AdminCRUDActionMode.CREATE, value=value
                )

            if current_setting.key == str(key) and current_setting.value == str(value):
                self.log(
                    "DEBUG",
                    "Setting value matches the requested value; no update needed.",
                )
                return

            resp = self._session.request(
                method="POST",
                url=f"{admin_setting_url}/edit",
                headers={"Origin": self._admin_origin},
                data={
                    "csrfmiddlewaretoken": self._csrfmiddlewaretoken,
                    "key": key,
                    "pk": current_setting.id,
                    "value": value,
                },
            )
            resp.raise_for_status()

        elif action == AdminCRUDActionMode.DELETE:
            if not current_setting:
                self.log(
                    "DEBUG",
                    f"The setting '{key}' has already been deleted.",
                )
                return

            resp = self._session.request(
                method="POST",
                url=f"{admin_setting_url}/delete",
                headers={"Origin": self._admin_origin},
                data={
                    "csrfmiddlewaretoken": self._csrfmiddlewaretoken,
                    "key": key,
                    "pk": current_setting.id,
                },
            )
            resp.raise_for_status()

        elif action == AdminCRUDActionMode.CREATE:
            if current_setting:
                self.log(
                    "DEBUG",
                    f"The setting with key: '{key}' has already been created. Trying to update ...",
                )
                return self.update_admin_settings(
                    key=key, action=AdminCRUDActionMode.UPDATE, value=value
                )
            resp = self._session.request(
                method="POST",
                url=f"{admin_setting_url}/add",
                headers={"Origin": self._admin_origin},
                data={
                    "csrfmiddlewaretoken": self._csrfmiddlewaretoken,
                    "key": key,
                    "value": value,
                },
            )
            resp.raise_for_status()

        # Always attempt to clear cache to reflect changes immediately
        update_cache_response = self._session.request(
            method="POST",
            url=f"{self._config.ADMIN_BASE_URL}/testnet/cache-delete/",
            headers={"Origin": self._admin_origin},
            data={
                "csrfmiddlewaretoken": self._csrfmiddlewaretoken,
                "key_pattern": f"settings_{key}",
            },
        )
        # Don't call raise_for_status() because the cache might already be empty and return 403
        self._update_csrfmiddlewaretoken(update_cache_response)

    def fetch_user_account_by_number(self, user_mobile_number: str) -> User:
        self.check_admin_config()
        users = self.execute_sql_query(
            f"SELECT id,username,email,mobile,national_code,user_type,uid from accounts_user WHERE mobile = '{user_mobile_number}' LIMIT 1"
        )
        if not users:
            raise ValueError(f"No user found with mobile number: {user_mobile_number}")
        user = users[0]

        user["uid"] = user.get("uid", "").replace("-", "")
        return User(**user)

    def fetch_user_feature_queue_item_id(
        self, key: FeatureFlagsEnum, user: User
    ) -> QueueItem:
        self.check_admin_config()
        record = self.execute_sql_query(
            f"SELECT id,feature,status,user_id from features_queueitem where user_id = '{user.id}' and feature = {key.id} limit 1 "
        )
        if record:
            return QueueItem(**record[0])
        else:
            return None

    def check_admin_config(self) -> None:
        if not self.is_admin_configured:
            raise RuntimeError("Admin is not configured")

    def update_user_feature_flag(
        self,
        key: FeatureFlagsEnum,
        user_mobile_number: str,
        action: AdminCRUDActionMode,
        status: FeatureFlagStatusEnum = None,
    ):
        """
        Updates, creates, or deletes a user feature flag.
        HINT:
            - If action = AdminCRUDActionMode.CREATE:
                Updates the existing feature flag with the provided `status`.
                Raises an error if the flag does not exist.

            - If action = AdminCRUDActionMode.DELETE:
                Deletes the existing feature flag if it exists.
                If it does not exist, no action is taken.

            - If action = AdminCRUDActionMode.UPDATE:
                Creates a new feature flag with the provided `status`.
                If the flag already exists, no new one is created.

        """
        self.check_admin_config()
        if not isinstance(key, FeatureFlagsEnum):
            raise ValueError("key must be a FeatureFlagsEnum")
        if not isinstance(status, FeatureFlagStatusEnum) and status:
            raise ValueError("status must be a FeatureFlagStatusEnum")

        user = self.fetch_user_account_by_number(user_mobile_number)

        if not user:
            raise RuntimeError(f"User with mobile= {user_mobile_number}not found.")

        feature_flag_object = self.fetch_user_feature_queue_item_id(key, user)
        user_feature_flag_url = (
            f"{self._config.ADMIN_BASE_URL}/accounts/{user.uid}/features"
        )
        if self._csrfmiddlewaretoken is None:
            self._get_initial_token()

        if action == AdminCRUDActionMode.UPDATE:
            if not feature_flag_object:
                self.log(
                    "DEBUG",
                    f"Feature flag queue item not found in DB for update. Trying to create...",
                )
                return self.update_user_feature_flag(
                    key=key,
                    user_mobile_number=user_mobile_number,
                    status=status,
                    action=AdminCRUDActionMode.CREATE,
                )
            if (
                feature_flag_object.feature == str(key.id)
                and feature_flag_object.status == str(status.id)
                and feature_flag_object.user_id == str(user.id)
            ):
                self.log(
                    "DEBUG",
                    "Feature flag queue item value matches the requested value; no update needed.",
                )
                return

            resp = self._session.request(
                method="POST",
                url=f"{user_feature_flag_url}/{feature_flag_object.id}/update",
                headers={
                    "Origin": self._admin_origin,
                },
                data={
                    "csrfmiddlewaretoken": self._csrfmiddlewaretoken,
                    "key": key,
                    "user_mobile_number": user_mobile_number,
                    "status": status.id,
                },
            )
            resp.raise_for_status()
            self._update_csrfmiddlewaretoken(resp)

        elif action == AdminCRUDActionMode.DELETE:
            if not feature_flag_object:
                self.log(
                    "DEBUG",
                    f"The feature flag {key.value} for user {user_mobile_number} has already been deleted.",
                )
                return
            resp = self._session.request(
                method="POST",
                url=f"{user_feature_flag_url}/{feature_flag_object.id}/delete",
                headers={
                    "Origin": self._admin_origin,
                },
                data={
                    "csrfmiddlewaretoken": self._csrfmiddlewaretoken,
                    "key": key,
                    "user_mobile_number": user_mobile_number,
                },
            )
            resp.raise_for_status()
            self._update_csrfmiddlewaretoken(resp)
        elif action == AdminCRUDActionMode.CREATE:
            if feature_flag_object:
                self.log(
                    "DEBUG",
                    f"The feature flag {key.value} for user {user_mobile_number} has already been created. Trying to update ...",
                )
                return self.update_user_feature_flag(
                    key=key,
                    user_mobile_number=user_mobile_number,
                    status=status,
                    action=AdminCRUDActionMode.UPDATE,
                )

            resp = self._session.request(
                method="POST",
                url=f"{user_feature_flag_url}/create",
                headers={
                    "Origin": self._admin_origin,
                },
                data={
                    "csrfmiddlewaretoken": self._csrfmiddlewaretoken,
                    "feature": key.id,
                    "status": status.id,
                    "description": "test",
                },
            )
            resp.raise_for_status()
            self._update_csrfmiddlewaretoken(resp)


def _validate_sql_query(query: str, *, dialect: str = "postgres") -> None:
    """
    Validates an SQL query against specific rules and constraints, ensuring it adheres
    to requirements such as statement type, table usage, column usage, and presence of
    a numeric LIMIT clause. The function is designed to enforce these restrictions,
    particularly within the context of SELECT queries.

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
    # Parse (and ensure the query is a single statement)
    statements = sqlglot.parse(query, read=dialect)
    if len(statements) != 1:
        raise ValueError("Only a single SQL statement is allowed.")

    tree = statements[0]
    # Statement kind checks
    if not isinstance(tree, exp.Select):
        if not (isinstance(tree, exp.With) and isinstance(tree.this, exp.Select)):
            raise ValueError("Only SELECT queries are allowed.")
    if any(tree.find(node) for node in _SQL_FORBID_NODES):
        raise ValueError("DML/DDL statements are forbidden.")

    # Disallow wildcard
    if tree.find(exp.Star):
        raise ValueError("SELECT * is not allowed. List columns explicitly.")

    # Enforce a LIMIT
    limit = tree.args.get("limit")
    if limit is None:
        raise ValueError(f"LIMIT is required and must be <= {_SQL_MAX_LIMIT}.")
    try:
        n = int(limit.expression.this)
    except Exception:
        raise ValueError("LIMIT must be a numeric literal.")
    if n > _SQL_MAX_LIMIT:
        raise ValueError(f"LIMIT too large: {n} > {_SQL_MAX_LIMIT}.")
