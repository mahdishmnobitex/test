from clicker.client.ApiCall import ApiCall


class Cobank(ApiCall):
    def __init__(self):
        super().__init__()
        return

    def get_deposit_info(self):
        try:
            return self.call(
                method="get",
                url="/cobank/deposit-info",
                expected_status_code=200,
            )
        except Exception as e:
            self.log.error("Failed to get /cobank/deposit-info")
            raise

    def get_card_deposit_info(self):
        try:
            return self.call(
                method="get", url="/cobank/card-deposit-info", expected_status_code=200
            )
        except Exception as e:
            self.log.error("Failed to get /cobank/card-deposit-info")
