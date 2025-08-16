import threading
import copy
from typing import Any, Dict, Optional
import logging
from datetime import datetime


class SharedStorage:
    """
    Shared storage
    Each service's data is automatically prefixed with the service name.
    """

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
            self._storage: Dict[str, Any] = {}
            self._metadata: Dict[str, Dict] = {}
            self.logger = logging.getLogger(self.__class__.__name__)
            self._initialized = True

    def set(self, key: str, value: Any, prefix: str = None) -> None:
        """
        Store a value with automatic namespacing.

        Args:
            key: Storage key
            value: Value to store
            prefix: Optional prefix (if not provided, will try to auto-detect)
        """
        # namespaced key
        full_key = f"{prefix}:{key}" if prefix else key

        with self._lock:
            self._storage[full_key] = copy.deepcopy(value)
            # Store metadata
            self._metadata[full_key] = {
                "timestamp": datetime.now(),
                "type": type(value).__name__,
                "original_key": key,
                "prefix": prefix,
            }

            self.logger.debug(f"Stored {full_key} ({type(value).__name__})")

    def get(self, key: str, prefix: str = None) -> Optional[Any]:
        """
        Get a value from storage.

        Args:
            key: Storage key
            prefix: Optional prefix for namespacing

        Returns:
            Deep copy of stored value or None
        """
        full_key = f"{prefix}:{key}" if prefix else key

        with self._lock:
            if full_key in self._storage:
                self.logger.debug(f"Retrieved {full_key}")
                return copy.deepcopy(self._storage[full_key])

            self.logger.debug(f"Key {full_key} not found")
            return None

    def exists(self, key: str, prefix: str = None) -> bool:
        """Check if a key exists"""
        full_key = f"{prefix}:{key}" if prefix else key
        return full_key in self._storage

    def remove(self, key: str, prefix: str = None) -> bool:
        """Remove a value from storage"""
        full_key = f"{prefix}:{key}" if prefix else key

        with self._lock:
            if full_key in self._storage:
                del self._storage[full_key]
                if full_key in self._metadata:
                    del self._metadata[full_key]
                self.logger.debug(f"Removed {full_key}")
                return True
            return False

    def get_all_keys(self, prefix: str = None) -> list:
        """Get all keys, optionally filtered by prefix"""
        with self._lock:
            if prefix:
                prefix_filter = f"{prefix}:"
                return [k for k in self._storage.keys() if k.startswith(prefix_filter)]
            return list(self._storage.keys())

    def clear(self, prefix: str = None) -> None:
        """Clear storage, optionally only for a specific prefix"""
        with self._lock:
            if prefix:
                prefix_filter = f"{prefix}:"
                keys_to_remove = [
                    k for k in self._storage.keys() if k.startswith(prefix_filter)
                ]
                for key in keys_to_remove:
                    del self._storage[key]
                    if key in self._metadata:
                        del self._metadata[key]
                self.logger.info(
                    f"Cleared {len(keys_to_remove)} items with prefix '{prefix}'"
                )
            else:
                self._storage.clear()
                self._metadata.clear()
                self.logger.info("Cleared all storage")

    def get_summary(self) -> Dict[str, Any]:
        """Get storage summary"""
        with self._lock:
            summary = {
                "total_items": len(self._storage),
                "keys": list(self._storage.keys()),
                "prefixes": {},
            }

            # Group by prefix
            for key in self._storage.keys():
                if ":" in key:
                    prefix = key.split(":")[0]
                    if prefix not in summary["prefixes"]:
                        summary["prefixes"][prefix] = []
                    summary["prefixes"][prefix].append(key)

            return summary


class StorageMixin:
    """
    Mixin that provides storage methods with automatic service namespacing.
    """

    @property
    def storage(self) -> SharedStorage:
        """Get the shared storage instance"""
        if not hasattr(self, "_storage"):
            self._storage = SharedStorage()
        return self._storage

    @property
    def storage_prefix(self) -> str:
        """Get the storage prefix for this service"""
        # Use class name as prefix to avoid collisions
        return self.__class__.__name__.lower()

    def store(self, key: str, value: Any) -> None:
        """
        Store data with automatic service prefix.

        Example:
            In Wallet class: self.store('balance', 1000)
            Actually stores as: 'wallet:balance'
        """
        self.storage.set(key, value, prefix=self.storage_prefix)

    def retrieve(self, key: str, from_service: str = None) -> Optional[Any]:
        """
        Retrieve data from storage.

        Args:
            key: The key to retrieve
            from_service: Optional service name to retrieve from another service's namespace

        Example:
            self.retrieve('balance')  # Gets 'wallet:balance' if called from Wallet
            self.retrieve('last_order', from_service='market')  # Gets 'market:last_order'
        """
        prefix = from_service.lower() if from_service else self.storage_prefix
        return self.storage.get(key, prefix=prefix)

    def remove_stored(self, key: str) -> bool:
        """Remove data from this service's namespace"""
        return self.storage.remove(key, prefix=self.storage_prefix)

    def exists_stored(self, key: str, from_service: str = None) -> bool:
        """Check if a key exists"""
        prefix = from_service.lower() if from_service else self.storage_prefix
        return self.storage.exists(key, prefix=prefix)

    def clear_service_storage(self) -> None:
        """Clear all data for this service"""
        self.storage.clear(prefix=self.storage_prefix)

    def get_stored_keys(self) -> list:
        """Get all keys stored by this service"""
        keys = self.storage.get_all_keys(prefix=self.storage_prefix)
        # Remove prefix from keys
        prefix_len = len(self.storage_prefix) + 1
        return [k[prefix_len:] for k in keys]
