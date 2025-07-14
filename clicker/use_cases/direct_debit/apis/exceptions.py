class NotFoundError(Exception):
    def __init__(self, field: str, message: str = "Invalid input"):
        full_message = f"Data error on '{field}': {message}"
        super().__init__(full_message)


class NotExecuted(Exception):
    def __init__(self, field: str, message: str = "Invalid input"):
        full_message = f"Execution error on '{field}': {message}"
        super().__init__(full_message)

