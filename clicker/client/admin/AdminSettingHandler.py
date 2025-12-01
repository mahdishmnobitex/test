from clicker.client.admin.AdminHandler import AdminHandler, AdminCustomRequest
from clicker.client.models.admin_crud_action_mode import (
    AdminCRUDActionMode,
)
from clicker.client.admin.AdminExplorerHandler import AdminExplorerHandler
from clicker.client.models.db_models.settings import Settings


class AdminSettingHandler(AdminHandler):

    def __init__(self):
        super().__init__()
        self.admin_setting_url_path = "/v2/management/nobitex-settings"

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
        # Fetch current setting if exists
        setting_query = AdminExplorerHandler().execute_sql_query(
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
            print("edittt")
            self.send_request(
                AdminCustomRequest(
                    url_path=f"{self.admin_setting_url_path}/edit",
                    method="POST",
                    data={
                        "key": key,
                        "pk": current_setting.id,
                        "value": value,
                    },
                )
            )

        elif action == AdminCRUDActionMode.DELETE:
            if not current_setting:
                self.log(
                    "DEBUG",
                    f"The setting '{key}' has already been deleted.",
                )
                return

            self.send_request(
                AdminCustomRequest(
                    url_path=f"{self.admin_setting_url_path}/delete",
                    method="POST",
                    data={
                        "key": key,
                        "pk": current_setting.id,
                    },
                )
            )

        elif action == AdminCRUDActionMode.CREATE:
            if current_setting:
                self.log(
                    "DEBUG",
                    f"The setting with key: '{key}' has already been created. Trying to update ...",
                )
                return self.update_admin_settings(
                    key=key, action=AdminCRUDActionMode.UPDATE, value=value
                )
            self.send_request(
                AdminCustomRequest(
                    url_path=f"{self.admin_setting_url_path}/add",
                    method="POST",
                    data={
                        "key": key,
                        "value": value,
                    },
                )
            )

        # Always attempt to clear cache to reflect changes immediately
        self.send_request(
            AdminCustomRequest(
                url_path=f"/testnet/cache-delete",
                method="POST",
                data={
                    "key_pattern": f"settings_{key}",
                },
            )
        )
