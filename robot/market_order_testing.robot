*** Settings ***
Library    clicker/InitiateClicker.py
Suite Teardown        Teardown

*** Test Cases ***
Place And Verify Sell Market Order
    [Tags]    market order market_order
    Get Spot Wallets
    Get Src Dst Balance
    Calculate 6 Usdt Amount
    Add 6 Usdt Market Order    sell
    Sleep    2    Wait for trade processor
    Get Done Orders
    Assert Added Market Order
    Get Src Dst Balance
    Assert Balances After Market Order

Place And Verify Buy Market Order
    [Tags]    market order market_order
    Get Spot Wallets
    Get Src Dst Balance
    Calculate 6 Usdt Amount
    Add 6 Usdt Market Order    buy
    Sleep    2    Wait for trade processor
    Get Done Orders
    Assert Added Market Order
    Get Src Dst Balance
    Assert Balances After Market Order