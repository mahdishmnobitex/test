# Clicker (Nobitex QA Framework)

***Clicker*** is written using Python **3.12** for testing all Nobitex services and web clients.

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


## Configs

To run this project, you will need to add the following data to your _config.json_ in the _root_ of the project:

`ENVIRONMENT`: can be either `testnet` or `mainnet`

`EMAIL`: your account email address

`PASSWORD`: your account password

`OTP_TOKEN`: your 2FA secret code (you can get it from the admin panel)

`REQ_ADMIN`: True if you need to run SQL Queries

### Admin Config
Add the following data to _admin_config.json_ file

`SESSIONID`: Your admin sessionID

`CSRFTOKEN`: Your admin CSFRTOKEN

`ADMIN_BASE_URL`: Admin Base url
### WireMock
To run this project, you will need to add the following wiremock data to your wiremock_config.json. 
You can find the sample of this config file in wiremock_confing.json.sample


## Few words from the authors

We trust you have received the usual onboarding from the project maintainers.

It usually boils down to these things:

1. Respect the existing test cases - they were crafted for a reason.

2. Document your test cases, for future generations shall follow thy path.

3. Seek not the easy path of manual testing when automation can light the way.

4. Always review your test plan - a buggy test is worse than no test!

5. With great testing power comes great responsibility for breaking things.

> Let the test data be your guide, for it holds the secrets of the edge cases.