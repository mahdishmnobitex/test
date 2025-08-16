from clicker.use_cases.market.apis.market_methods import Market
from clicker.use_cases.wallet.apis.wallet_methods import Wallet
from clicker.client.service_registry import ServiceRegistry
from clicker.client.storage import SharedStorage
import logging
from clicker.client.logger import LogMixin
import threading


class InitiateClicker(LogMixin):
    """Main class that Robot Framework will use"""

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
        if not self._initialized:
            self._services = {
                "wallet": Wallet(),
                "market": Market(),
            }
            self.storage = SharedStorage()
            self._bind_exposed_methods()

            self.logger = logging.getLogger(self.__class__.__name__)
            self.logger.info(
                f"InitiateClicker ready with {len(ServiceRegistry.get_all_methods())} methods available to ROBOT"
            )
            self._initialized = True

    def _bind_exposed_methods(self):
        """Bind all methods from services that were decorated with @expose"""
        for service in self._services.values():
            for attr_name in dir(service):
                attr = getattr(service, attr_name)
                if callable(attr) and hasattr(attr, "_expose_name"):
                    # Bind the method to self
                    setattr(self, attr._expose_name, attr)

    def __getattr__(self, name):
        """Fallback for any methods not found directly"""
        # Check if it's in the registry
        methods = ServiceRegistry.get_all_methods()
        if name in methods:
            # Find which service has this method
            for service in self._services.values():
                if hasattr(service, name):
                    return getattr(service, name)

        raise AttributeError(f"'{self.__class__.__name__}' has no attribute '{name}'")

    def clear_storage(self, test_name: str):
        """Called before each test"""
        self.log("INFO", f"Starting Test: {test_name}")
        self.storage.clear()
        self.log("INFO", "Storage cleared for new test")
