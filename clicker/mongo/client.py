import time

from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

MONGO_URL = None
# mongodb://user:password@url:port


def connect_to_mongodb(max_retries: int = 5, initial_delay: int = 1) -> MongoClient:
    """

    Connects to a MongoDB server using the given URI and returns a MongoClient object.

    Parameters:
    - url (str): The MongoDB URI to connect to.
    - max_retries (int, optional): The maximum number of connection retries. Defaults to 5.
    - initial_delay (int, optional): The initial delay in seconds before each retry. Defaults to 1.

    Returns:
    - client (MongoClient): A MongoClient object representing the connection to the MongoDB server.

    Raises:
    - Exception: If the connection to the MongoDB server fails after the maximum number of retries.

    """
    retries = 0
    delay = initial_delay
    while retries < max_retries:
        try:
            client = MongoClient(MONGO_URL)
            client.server_info()
            return client
        except ServerSelectionTimeoutError as e:
            retries += 1
            print(
                f"Failed to connect to MongoDB, retrying in {delay} seconds... (attempt {retries}/{max_retries})"
            )
            time.sleep(delay)
            delay *= 2  # Exponential backoff
        except Exception as e:
            print(f"Error connecting to MongoDB: {e}")
            break
    raise Exception(f"Failed to connect to MongoDB after {max_retries} retries")
