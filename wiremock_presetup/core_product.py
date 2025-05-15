from dotenv import load_dotenv
import os
from wiremock.client import (
    Mapping,
    MappingRequest,
    MappingResponse,
    HttpMethods,
)
from utils import wiremock_init_setup

load_dotenv()
mappings = []
mappings.append(
    Mapping(
        priority=4,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{os.getenv('JIBIT_COBANK_PATH')}/v1/tokens/generate",
            bodyPatterns=[
                {
                    "matchesJsonPath": f"$[?(@.apiKey == '{os.getenv('JIBIT_COBANK_API_KEY')}')]"
                },
                {
                    "matchesJsonPath": f"$[?(@.secretKey == '{os.getenv('JIBIT_COBANK_SECRET_KEY')}')]"
                },
            ],
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/json"},
            jsonBody={
                "accessToken": f"{os.getenv('JIBIT_COBANK_FIXED_ACCESS_TOKEN')}",
                "refreshToken": f"{os.getenv('JIBIT_COBANK_FIXED_REFRESH_TOKEN')}",
                "scopes": [
                    "ACCOUNTS",
                    "AUG_STATEMENT",
                    "AUG_STATEMENT_VARIZ",
                    "VARIZ_PID",
                    "SETTLEMENT",
                    "BALANCE",
                ],
            },
        ),
    )
)

mappings.append(
    Mapping(
        priority=4,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{os.getenv('JIBIT_COBANK_PATH')}/v1/tokens/refresh",
            bodyPatterns=[
                {
                    "matchesJsonPath": f"$[?(@.accessToken == '{os.getenv('JIBIT_COBANK_FIXED_ACCESS_TOKEN')}')]"
                },
                {
                    "matchesJsonPath": f"$[?(@.refreshToken == '{os.getenv('JIBIT_COBANK_FIXED_REFRESH_TOKEN')}')]"
                },
            ],
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/json"},
            jsonBody={
                "accessToken": f"{os.getenv('JIBIT_COBANK_FIXED_ACCESS_TOKEN')}",
                "refreshToken": f"{os.getenv('JIBIT_COBANK_FIXED_REFRESH_TOKEN')}",
                "scopes": [
                    "ACCOUNTS",
                    "AUG_STATEMENT",
                    "AUG_STATEMENT_VARIZ",
                    "VARIZ_PID",
                    "SETTLEMENT",
                    "BALANCE",
                ],
            },
        ),
    )
)

mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.GET,
            urlPathPattern=f"{os.getenv('JIBIT_COBANK_PATH')}/v1/accounts/?",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {os.getenv('JIBIT_COBANK_FIXED_ACCESS_TOKEN')}"
                }
            },
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/json"},
            jsonBody={
                "pageNumber": 0,
                "size": 0,
                "numberOfElements": 0,
                "hasNext": False,
                "hasPrevious": False,
                "elements": [],
                "metadata": {},
            },
        ),
    )
)

mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.GET,
            urlPathPattern=f"{os.getenv('JIBIT_COBANK_PATH')}/v1/orders/aug-statement/IR\\d+/variz/waitingForVerify/?",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {os.getenv('JIBIT_COBANK_FIXED_ACCESS_TOKEN')}"
                }
            },
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/json"},
            jsonBody={
                "pageNumber": 0,
                "size": 0,
                "numberOfElements": 0,
                "hasNext": False,
                "hasPrevious": False,
                "elements": [],
            },
        ),
    )
)

mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.GET,
            urlPathPattern=f"{os.getenv('JIBIT_COBANK_PATH')}/v1/accounts/IR\\d+/cards/?",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {os.getenv('JIBIT_COBANK_FIXED_ACCESS_TOKEN')}"
                }
            },
        ),
        response=MappingResponse(
            status=200, headers={"Content-Type": "application/json"}, jsonBody=[]
        ),
    )
)

mappings.append(
    Mapping(
        priority=4,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{os.getenv('PAYMAN_DIRECT_DEBIT_PATH')}/oauth/token",
            bodyPatterns=[
                {"contains": f"client_id={os.getenv('PAYMAN_DIRECT_DEBIT_CLIENTID')}"},
                {
                    "contains": f"client_secret={os.getenv('PAYMAN_DIRECT_DEBIT_CLIENT_SECRET')}"
                },
            ],
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            jsonBody={
                "access_token": f"{os.getenv('PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN')}",
                "token_type": "bearer",
                "scope": ["all"],
                "expires_in": 100000000,
            },
        ),
    )
)

mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{os.getenv('PAYMAN_DIRECT_DEBIT_PATH')}/v1/payman/create",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {os.getenv('PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN')}"
                }
            },
            bodyPatterns=[
                {"matchesJsonPath": "$.redirect_url"},
                {"matchesJsonPath": "$.trace_id"},
            ],
        ),
        response=MappingResponse(
            status=302,
            headers={
                "Content-Type": "application/json",
                "Location": f"{os.getenv('WIREMOCK_BASEURL')}{os.getenv('PAYMAN_DIRECT_DEBIT_PATH')}/contract-oauth?trace_id={{{{jsonPath request.body '$.trace_id'}}}}&redirect_url={{{{jsonPath request.body '$.redirect_url'}}}}",
            },
            transformers=["response-template"],
        ),
    )
)

mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.GET,
            urlPathPattern=f"{os.getenv('PAYMAN_DIRECT_DEBIT_PATH')}/contract-oauth",
            queryParameters={
                "trace_id": {"matches": ".*"},
                "redirect_url": {"matches": ".*"},
            },
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "text/html"},
            body=(
                "<!DOCTYPE html>\n"
                "<html>\n"
                "<head>\n"
                "  <title>Callback Options</title>\n"
                "  <style>\n"
                "    a.button {\n"
                "      display: inline-block;\n"
                "      padding: 10px 15px;\n"
                "      margin: 5px;\n"
                "      font-size: 16px;\n"
                "      color: white;\n"
                "      background-color: #007BFF;\n"
                "      text-decoration: none;\n"
                "      border-radius: 5px;\n"
                "    }\n"
                "  </style>\n"
                "</head>\n"
                "<body>\n"
                "  <h2>Callback Actions</h2>\n"
                "\n"
                "  <p><strong>contract trace_id:</strong> {{request.query.trace_id.[0]}}</p>\n"
                "  <p><strong>redirect_url:</strong> {{request.query.redirect_url.[0]}}</p>\n"
                "  <p><strong>payman_code(trace_id + 000):</strong> {{request.query.trace_id.[0]}}000</p>\n"
                "  <p><strong>instruction:</strong> To call back to your host with any of these statuses, click in the one of these statuses and proceed...</p>\n"
                "\n"
                '  <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.trace_id.[0]}}000&status=CREATED">Created</a>\n'
                '  <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.trace_id.[0]}}000&status=Canceled">Canceled</a>\n'
                '  <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.trace_id.[0]}}000&status=InternalError&code=2035">InternalError</a>\n'
                '  <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.trace_id.[0]}}000&status=Timeout">Timeout</a>\n'
                "\n"
                "</body>\n"
                "</html>"
            ),
            transformers=["response-template"],
        ),
    )
)

mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.GET,
            urlPathPattern=f"{os.getenv('PAYMAN_DIRECT_DEBIT_PATH')}/v1/payman/getId",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {os.getenv('PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN')}"
                }
            },
            queryParameters={"payman_code": {"matches": ".*"}},
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/json"},
            jsonBody={
                "payman_id": "{{request.query.payman_code}}1",
                "status": "ACTIVE",
                "deposit_number": "{{randomInt 10000000 100000}}",
            },
            transformers=["response-template"],
        ),
    )
)

mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{os.getenv('PAYMAN_DIRECT_DEBIT_PATH')}/v1/payman/update",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {os.getenv('PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN')}"
                }
            },
            bodyPatterns=[
                {"matchesJsonPath": "$.redirect_url"},
                {"matchesJsonPath": "$.payman_id"},
            ],
        ),
        response=MappingResponse(
            status=302,
            headers={
                "Content-Type": "application/json",
                "Location": f"{os.getenv('WIREMOCK_BASEURL')}{os.getenv('PAYMAN_DIRECT_DEBIT_PATH')}/contract-oauth?payman_id={{{{jsonPath request.body '$.payman_id'}}}}&redirect_url={{{{jsonPath request.body '$.redirect_url'}}}}",
            },
            transformers=["response-template"],
        ),
    )
)

mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.GET,
            urlPathPattern=f"{os.getenv('PAYMAN_DIRECT_DEBIT_PATH')}/contract-oauth",
            queryParameters={
                "payman_id": {"matches": ".*"},
                "redirect_url": {"matches": ".*"},
            },
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "text/html"},
            body="""<!DOCTYPE html>
            <html>
            <head>
            <title>Callback Options</title>
            <style>
                a.button {
                display: inline-block;
                padding: 10px 15px;
                margin: 5px;
                font-size: 16px;
                color: white;
                background-color: #007BFF;
                text-decoration: none;
                border-radius: 5px;
                }
            </style>
            </head>
            <body>
            <h2>Callback Actions</h2>

            <p><strong>contract payman_id:</strong> {{request.query.payman_id.[0]}}</p>
            <p><strong>redirect_url:</strong> {{request.query.redirect_url.[0]}}</p>
            <p><strong>payman_code(payman_id - 1):</strong> {{request.query.payman_id.[0]}}</p>
            <p><strong>instruction:</strong> To call back to your host with any of these statuses, click in the one of these statuses and proceed...</p>

            <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.payman_id.[0]}}&status=Updated">Updated</a>
            <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.payman_id.[0]}}&status=Canceled">Canceled</a>
            <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.payman_id.[0]}}&status=InternalError&code=2035">InternalError</a>
            <a class="button" href="{{request.query.redirect_url.[0]}}?payman_code={{request.query.payman_id.[0]}}&status=Timeout">Timeout</a>

            </body>
            </html>""",
            transformers=["response-template"],
        ),
    )
)


mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{os.getenv('PAYMAN_DIRECT_DEBIT_PATH')}/v1/payman/status/change",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {os.getenv('PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN')}"
                }
            },
            bodyPatterns=[
                {"matchesJsonPath": "$.new_status"},
                {"matchesJsonPath": "$.payman_id"},
            ],
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/json"},
            jsonBody={
                "payman_id": "{{jsonPath request.body '$.payman_id'}}",
                "status": "{{jsonPath request.body '$.new_status'}}",
            },
            transformers=["response-template"],
        ),
    )
)

mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{os.getenv('PAYMAN_DIRECT_DEBIT_PATH')}/v1/payman/pay",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {os.getenv('PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN')}"
                }
            },
            bodyPatterns=[
                {"matchesJsonPath": "$.trace_id"},
                {"matchesJsonPath": "$.payman_id"},
                {"matchesJsonPath": "$.amount"},
            ],
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/json"},
            jsonBody={
                "reference_id": "{{randomValue type='UUID'}}",
                "trace_id": "{{jsonPath request.body '$.trace_id'}}",
                "transaction_amount": "{{jsonPath request.body '$.amount'}}",
                "transaction_time": "{{now format='epoch'}}",
                "batch_id": "{{randomInt 1000000 10000000}}",
                "commission_amount": 0,
                "status": "SUCCEED",
                "details": [
                    {
                        "reference_id": "{{randomValue type='UUID'}}",
                        "trace_id": "{{jsonPath request.body '$.trace_id'}}",
                        "amount": "{{jsonPath request.body '$.amount'}}",
                        "transaction_time": "{{now format='epoch'}}",
                        "transaction_detail_type": "MAIN",
                        "status": "SUCCEED",
                    }
                ],
                "is_over_draft": False,
            },
            transformers=["response-template"],
        ),
    )
)

mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{os.getenv('PAYMAN_DIRECT_DEBIT_PATH')}/v1/reports/transactions",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {os.getenv('PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN')}"
                }
            },
            bodyPatterns=[
                {"matchesJsonPath": "$.start_date"},
                {"matchesJsonPath": "$.end_date"},
            ],
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/json"},
            jsonBody=[],
            transformers=["response-template"],
        ),
    )
)

mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.GET,
            urlPathPattern=f"{os.getenv('PAYMAN_DIRECT_DEBIT_PATH')}/v1/payman/pay/trace",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {os.getenv('PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN')}"
                }
            },
            queryParameters={"trace_id": {"matches": ".*"}},
        ),
        response=MappingResponse(
            status=404,
            headers={"Content-Type": "application/json"},
            jsonBody={},
            transformers=["response-template"],
        ),
    )
)

mappings.append(
    Mapping(
        priority=4,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{os.getenv('TOMAN_COBANK_PATH')}/oauth2/token/",
            bodyPatterns=[
                {"contains": f"username={os.getenv('TOMAN_COBANK_USERNAME')}"},
                {"contains": f"password={os.getenv('TOMAN_COBANK_PASSWORD')}"},
                {"contains": f"client_id={os.getenv('TOMAN_COBANK_CLIENT_ID')}"},
                {
                    "contains": f"client_secret={os.getenv('TOMAN_COBANK_CLIENT_SECRET')}"
                },
            ],
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/json"},
            jsonBody={
                "access_token": f"{os.getenv('TOMAN_COBANK_FIXED_ACCESS_TOKEN')}",
                "expires_in": 86400,
                "token_type": "Bearer",
                "scope": "settlement.single.submit settlement.single.verify",
                "refresh_token": f"{os.getenv('TOMAN_COBANK_FIXED_REFRESH_TOKEN')}",
            },
        ),
    )
)

mappings.append(
    Mapping(
        priority=4,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{os.getenv('TOMAN_COBANK_PATH')}/oauth2/token/?",
            bodyPatterns=[
                {
                    "matchesJsonPath": f"$[?(@.refresh_token == '{os.getenv('TOMAN_COBANK_FIXED_REFRESH_TOKEN')}')]"
                }
            ],
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/json"},
            jsonBody={
                "access_token": f"{os.getenv('TOMAN_COBANK_FIXED_ACCESS_TOKEN')}",
                "expires_in": 86400,
                "token_type": "Bearer",
                "scope": "settlement.single.submit settlement.single.verify",
                "refresh_token": f"{os.getenv('TOMAN_COBANK_FIXED_REFRESH_TOKEN')}",
            },
        ),
    )
)

mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.GET,
            urlPathPattern=f"{os.getenv('TOMAN_COBANK_PATH')}/account/?",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {os.getenv('TOMAN_COBANK_FIXED_ACCESS_TOKEN')}"
                }
            },
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/json"},
            jsonBody={"count": 0, "next": None, "previous": None, "results": []},
        ),
    )
)

mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.GET,
            urlPathPattern=f"{os.getenv('TOMAN_COBANK_PATH')}/account/[0-9]+/statement/?",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {os.getenv('TOMAN_COBANK_FIXED_ACCESS_TOKEN')}"
                }
            },
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/json"},
            jsonBody={"count": 0, "next": None, "previous": None, "results": []},
        ),
    )
)

mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{os.getenv('TOMAN_COBANK_PATH')}/account/[0-9]+/revert/[0-9]+",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {os.getenv('TOMAN_COBANK_FIXED_ACCESS_TOKEN')}"
                }
            },
        ),
        response=MappingResponse(
            status=202,
            headers={"Content-Type": "application/json"},
            jsonBody={"message": "Statement revert request is being processed"},
        ),
    )
)


mappings.append(
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.GET,
            urlPathPattern=f"{os.getenv('TOMAN_COBANK_PATH')}/account/[0-9]+/check-revert/[0-9]+",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {os.getenv('TOMAN_COBANK_FIXED_ACCESS_TOKEN')}"
                }
            },
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/json"},
            jsonBody={
                "message": "Statement revert request is in progress",
                "transfer_id": "123456",
                "status": "completed",
                "has_requested_revert": True,
            },
        ),
    )
)

mappings.append(
    Mapping(
        priority=100,
        request=MappingRequest(method=HttpMethods.ANY, url_pattern=".*"),
        response=MappingResponse(status=200, body=""),
    )
)

wiremock_init_setup(mappings)
