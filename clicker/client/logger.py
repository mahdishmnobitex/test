import logging
import threading
from pathlib import Path
from datetime import datetime
from robot.libraries.BuiltIn import BuiltIn


class LogManager:
    """Logging manager module"""

    _instance = None
    _lock = threading.Lock()
    _initialized = False

    def __new__(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if not LogManager._initialized:
            BuiltIn().log_to_console("log manager initialized")
            self.setup_logging()
            LogManager._initialized = True

    def setup_logging(self, log_dir: str = "logs", log_level: str = "DEBUG"):
        """Setup logging configuration"""
        log_path = Path(log_dir)
        log_path.mkdir(exist_ok=True, parents=True)

        # Create log filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = log_path / f"test_run_{timestamp}.log"

        # Get root logger
        root_logger = logging.getLogger()

        for handler in root_logger.handlers[:]:
            root_logger.removeHandler(handler)

        root_logger.setLevel(getattr(logging, log_level.upper()))

        # formatter TIME | LEVEL | SERVICE NAME | MESSAGE
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)-15s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        # File handler
        file_handler = logging.FileHandler(str(self.log_file), mode="a")
        file_handler.setLevel(getattr(logging, log_level.upper()))
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)

        # Write initial message
        logger = logging.getLogger("LogManager")
        logger.info(f"Logging initialized - File: {self.log_file}")

    @staticmethod
    def get_logger(name: str) -> logging.Logger:
        """Get a logger instance for a service"""
        return logging.getLogger(name)


class LogMixin:
    """Mixin to add to services"""

    @property
    def logger_name(self) -> str:
        """Get logger name from class name"""
        return self.__class__.__name__

    def log(self, level: str, message: str):
        """
        Log a message with automatic service name detection

        Args:
            level: Log level (DEBUG, INFO, WARNING, ERROR)
            message: Message to log
        """
        if not LogManager._initialized:
            LogManager()
        logger = logging.getLogger(self.logger_name)
        level = level.upper()
        if level == "DEBUG":
            logger.debug(message)
        elif level == "INFO":
            logger.info(message)
        elif level == "WARNING":
            logger.warning(message)
        elif level == "ERROR":
            logger.error(message, exc_info=True)
        else:
            logger.info(message)
