*** Settings ***
Library         clicker/InitiateClicker.py
Test Setup      Clear Storage    ${TEST NAME}
Test Template   Wallet Transfer And Verify Transfer

*** Test Cases ***
Spot To Margin Transfer    spot    margin
Margin To Spot Transfer    margin    spot

*** Keywords ***
Wallet Transfer And Verify Transfer
    [Arguments]    ${source}    ${destination}
    Set Tags    wallet    transfer    wallet_transfer

    Get Source And Destination Wallet Details    ${source}    ${destination}
    Transfer Between Wallets    ${source}    ${destination}
    Get Source And Destination Wallet Details    ${source}    ${destination}
    Verify Wallet Balances After Transfer

Get Source And Destination Wallet Details
    [Arguments]    ${source}    ${destination}

    Get Spot Wallets
    Get Margin Wallets
    Get Wallet Balances For Transfer    ${source}    ${destination}