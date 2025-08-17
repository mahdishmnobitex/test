*** Settings ***
Library    clicker/InitiateClicker.py
Test Setup        Clear Storage    ${TEST NAME}

*** Variables ***
${sell_order}    sell
${buy_order}    buy

*** Test Cases ***
Place And Verify Sell Market Order
    [Tags]    market order market_order`
    Get Spot Wallets
    Get Src Dst Balance
    Calculate 6 Usdt Amount
    Add 6 Usdt Market Order    ${sell_order}
    Sleep    3    Wait for trade processor
    Get Done Orders
    Get Order_Details
    Assert Added Market Order
    Get Spot Wallets
    Get Src Dst Balance
    Assert Balances After Market Order

Place And Verify Buy Market Order
    [Tags]    market order market_order
    Get Spot Wallets
    Get Src Dst Balance
    Calculate 6 Usdt Amount
    Add 6 Usdt Market Order    ${buy_order}
    Sleep    3    Wait for trade processor
    Get Done Orders
    Get Order_Details
    Assert Added Market Order
    Get Spot Wallets
    Get Src Dst Balance
    Assert Balances After Market Order