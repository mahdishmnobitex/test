from clicker.client.admin.AdminHandler import AdminHandler, AdminCustomRequest


class AdminCronHandler(AdminHandler):

    def __init__(self):
        super().__init__()
        self.manual_cron_run_url_path = "/management/cronjob-logs/"

    def run_cron_manually(self, cron_code: str):
        """
        HINT: This function triggers a manual run of the cron job.
        Manual execution is allowed, but due to the one-way nature of the task queue,
        there is no guaranteed confirmation that the job actually ran.

        NOTE: If the response returns a 200 status code, it indicates that the request
        has been successfully received by the server.

        EXAMPLE USAGE:
        # Run the 'inquiry_refund_requests' cron job manually
        run_cron_manually("inquiry_refund_requests")
        """
        self.send_request(
            AdminCustomRequest(
                url_path=self.manual_cron_run_url_path,
                method="POST",
                data={
                    "cron": cron_code,
                },
            )
        )
        from time import sleep
        sleep(2)
