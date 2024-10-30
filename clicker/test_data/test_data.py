import ujson
import os


class TestData:

    def __init__(self, test_data_location):
        self.test_data_location = f"{test_data_location}.json"

    def get_test_data(self):
        filename = self.test_data_location
        try:

            with open(
                f"clicker/test_data/test_data_jsons/{filename}", "r", encoding="utf-8"
            ) as f:
                content = ujson.load(f)
                return content
        except FileNotFoundError:
            raise FileNotFoundError(f"File {os.getcwd()} not found.")
        except Exception as e:
            raise Exception("Something went wrong while trying to load test data")
