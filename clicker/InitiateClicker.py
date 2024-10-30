from clicker.use_cases.market.apis.market_methods import Market
from clicker.use_cases.wallet.apis.wallet_methods import Wallet


class InitiateClicker(Market, Wallet):
    def __init__(self):
        super().__init__()


InitiateClicker()
