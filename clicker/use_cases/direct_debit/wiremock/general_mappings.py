from wiremock.client import (
    Mapping,
    MappingRequest,
    MappingResponse,
    HttpMethods,
)

from clicker.client.WireMock import get_wiremock_config 
config = get_wiremock_config()
general_direct_debit_mappings = [
    Mapping(
        priority=4,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{config.PAYMAN_DIRECT_DEBIT_PATH}/oauth/token",
            bodyPatterns=[
                {"contains": f"client_id={config.PAYMAN_DIRECT_DEBIT_CLIENTID}"},
                {
                    "contains": f"client_secret={config.PAYMAN_DIRECT_DEBIT_CLIENT_SECRET}"
                },
            ],
        ),
        response=MappingResponse(
            status=200,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            jsonBody={
                "access_token": f"{config.PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN}",
                "token_type": "bearer",
                "scope": ["all"],
                "expires_in": 100000000,
            },
        ),
    ),
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{config.PAYMAN_DIRECT_DEBIT_PATH}/v1/payman/create",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {config.PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN}"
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
                "Location": f"{config.WIREMOCK_BASEURL}{config.PAYMAN_DIRECT_DEBIT_PATH}/contract-oauth?trace_id={{{{jsonPath request.body '$.trace_id'}}}}&redirect_url={{{{jsonPath request.body '$.redirect_url'}}}}",
            },
            transformers=["response-template"],
        ),
    ),
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.GET,
            urlPathPattern=f"{config.PAYMAN_DIRECT_DEBIT_PATH}/contract-oauth",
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
    ),
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.GET,
            urlPathPattern=f"{config.PAYMAN_DIRECT_DEBIT_PATH}/v1/payman/getId",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {config.PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN}"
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
    ),
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{config.PAYMAN_DIRECT_DEBIT_PATH}/v1/payman/update",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {config.PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN}"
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
                "Location": f"{config.WIREMOCK_BASEURL}{config.PAYMAN_DIRECT_DEBIT_PATH}/contract-oauth?payman_id={{{{jsonPath request.body '$.payman_id'}}}}&redirect_url={{{{jsonPath request.body '$.redirect_url'}}}}",
            },
            transformers=["response-template"],
        ),
    ),
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.GET,
            urlPathPattern=f"{config.PAYMAN_DIRECT_DEBIT_PATH}/contract-oauth",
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
    ),
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{config.PAYMAN_DIRECT_DEBIT_PATH}/v1/payman/status/change",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {config.PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN}"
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
    ),
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{config.PAYMAN_DIRECT_DEBIT_PATH}/v1/payman/pay",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {config.PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN}"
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
    ),
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.POST,
            urlPathPattern=f"{config.PAYMAN_DIRECT_DEBIT_PATH}/v1/reports/transactions",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {config.PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN}"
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
    ),
    Mapping(
        priority=7,
        request=MappingRequest(
            method=HttpMethods.GET,
            urlPathPattern=f"{config.PAYMAN_DIRECT_DEBIT_PATH}/v1/payman/pay/trace",
            headers={
                "Authorization": {
                    "equalTo": f"Bearer {config.PAYMAN_DIRECT_DEBIT_FIXED_ACCESS_TOKEN}"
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
    ),
]
