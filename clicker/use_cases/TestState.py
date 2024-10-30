class TestState:
    def __init__(self):
        # Initialize an empty dictionary to store all state variables dynamically
        self.state = {}

    def set_state(self, key, value):
        """Set a value in the state dictionary."""
        self.state[key] = value

    def get_state(self, key, default=None):
        """Retrieve a value from the state dictionary. Return default (None) if not found."""
        return self.state.get(key, default)

    def reset(self):
        """Clear all stored state (optional)."""
        self.state.clear()


state = TestState()
