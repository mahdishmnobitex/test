from clicker.client.admin.AdminHandler import AdminHandler, AdminCustomRequest
from clicker.client.models.admin_crud_action_mode import (
    AdminCRUDActionMode,
)
from clicker.client.admin.AdminExplorerHandler import AdminExplorerHandler
from clicker.client.models.db_models.user import User
from clicker.client.models.db_models.queueitem import (
    FeatureFlagsEnum,
    FeatureFlagStatusEnum,
    QueueItem,
)


class AdminFeatureFlagHandler(AdminHandler):

    def __init__(self):
        super().__init__()
        self.admin_feature_flage_url_path = "/management/nobitex-settings"

    def fetch_user_account_by_number(self, user_mobile_number: str) -> User:
        users = AdminExplorerHandler().execute_sql_query(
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
        record = AdminExplorerHandler().execute_sql_query(
            f"SELECT id,feature,status,user_id from features_queueitem where user_id = '{user.id}' and feature = {key.id} limit 1 "
        )
        if record:
            return QueueItem(**record[0])
        else:
            return None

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
        if not isinstance(key, FeatureFlagsEnum):
            raise ValueError("key must be a FeatureFlagsEnum")
        if not isinstance(status, FeatureFlagStatusEnum) and status:
            raise ValueError("status must be a FeatureFlagStatusEnum")

        user = self.fetch_user_account_by_number(user_mobile_number)

        if not user:
            raise RuntimeError(f"User with mobile= {user_mobile_number}not found.")

        feature_flag_object = self.fetch_user_feature_queue_item_id(key, user)
        self.user_feature_flag_url_path = f"/accounts/{user.uid}/features"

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

            self.send_request(
                AdminCustomRequest(
                    url_path=f"{self.user_feature_flag_url_path}/{feature_flag_object.id}/update",
                    method="POST",
                    data={
                        "key": key,
                        "user_mobile_number": user_mobile_number,
                        "status": status.id,
                    },
                )
            )

        elif action == AdminCRUDActionMode.DELETE:
            if not feature_flag_object:
                self.log(
                    "DEBUG",
                    f"The feature flag {key.value} for user {user_mobile_number} has already been deleted.",
                )
                return

            self.send_request(
                AdminCustomRequest(
                    url_path=f"{self.user_feature_flag_url_path}/{feature_flag_object.id}/delete",
                    method="POST",
                    data={
                        "key": key,
                        "user_mobile_number": user_mobile_number,
                    },
                )
            )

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

            self.send_request(
                AdminCustomRequest(
                    url_path=f"{self.user_feature_flag_url_path}/create",
                    method="POST",
                    data={
                        "feature": key.id,
                        "status": status.id,
                        "description": "test",
                    },
                )
            )
