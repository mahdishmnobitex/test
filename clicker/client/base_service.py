from clicker.client.ApiCall import ApiCall
from clicker.client.storage import StorageMixin
from clicker.client.logger import LogMixin


class BaseService(StorageMixin, LogMixin):
    """Base class for all services"""

    def __init__(self):
        self.api = ApiCall()
        self.log("info", f"{self.logger_name} service initializing")

    def call(self, *args, **kwargs):
        return self.api.call(*args, **kwargs)
