# Nobitex QA Framework (Clicker)

***Clicker*** is written using Python 3 for testing all Nobitex services and web clients.

## Using Locally

Make a new directory

`mkdir clicker`

Go to the project directory

`cd clicker`

Clone the project

`git clone https://github.com/nobitex/QA .`

Create a python virtual environment

`python -m venv .venv`

Install dependencies

`pip install -r requirements.txt`

Happy testing!


## Environment Variables

To run this project, you will need to add the following environment variables to your .env file

`ENVIRONMENT`: can be either `testnet` or `mainnet`

`LOG_LOCATION`: can be either `db` or `file`

`LOG_LEVEL`: can be either `info` or `debug`

`USER_NAME`: your account email address

`PASSWORD`: your account password

`OTP_TOKEN`: your 2FA secret code (you can obtain it from admin panel)


## Few words from the authors

We trust you have received the usual onboarding from the project maintainers.

It usually boils down to these things:

1. Respect the existing test cases - they were crafted for a reason.

2. Document your test cases, for future generations shall follow thy path.

3. Seek not the easy path of manual testing when automation can light the way.

4. Always review your test plan - a buggy test is worse than no test!

5. With great testing power comes great responsibility for breaking things.

> Let the test data be your guide, for it holds the secrets of the edge cases.