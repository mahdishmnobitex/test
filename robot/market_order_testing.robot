*** Settings ***
Library         clicker/InitiateClicker.py
Test Setup      Clear Storage    ${TEST NAME}
Test Template   Place And Verify Market Order

*** Variables ***
${AMOUNT_USDT}      6
${TRADE_TIMEOUT_S}  30
${STATUS_POLL_S}     1.5

*** Test Cases ***
Sell market order    sell
Buy market order     buy

*** Keywords ***
Place And Verify Market Order
    [Arguments]    ${side}
    Set Tags    market    order    market_order    ${side}

    Get Wallets Balances
    Calculate N Usdt Amount    ${AMOUNT_USDT}
    Add N Usdt Market Order    ${side}
    Wait Until Keyword Succeeds    ${TRADE_TIMEOUT_S}s    ${STATUS_POLL_S}s    Order Should Be Matched
    Get Done Orders
    Get Order_Details
    Assert Added Market Order
    Get Wallets Balances
    Assert Balances After Market Order

Get Wallets Balances
    Get Spot Wallets
    Get Src Dst Balance

Order Should Be Matched
    ${is_matched}=    Check If Order Is Matched
    Should Be True    ${is_matched}