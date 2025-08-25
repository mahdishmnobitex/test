from functools import wraps
from typing import Dict, Callable, Any


class ServiceRegistry:
    """Registry for all test methods exposed to Robot"""

    _methods: Dict[str, Callable] = {}

    @classmethod
    def expose(cls, name: str = None):
        """
        Decorator to expose methods to Robot

        Args:
            name: Optional custom name for Robot (defaults to method name)
        """

        def decorator(func):

            @wraps(func)
            def wrapper(self, *args, **kwargs):
                return func(self, *args, **kwargs)

            # Store the method with a custom name or original name
            method_name = name or func.__name__
            cls._methods[method_name] = wrapper
            wrapper._expose_name = method_name
            wrapper._original_func = func

            return wrapper

        return decorator

    @classmethod
    def get_all_methods(cls):
        """Returns all registered methods, mostly for debugging"""
        return cls._methods

    @classmethod
    def clear(cls):
        """Clear registry"""
        cls._methods.clear()
