from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Union
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier
from clicker.use_cases.cobank.models.db_models.cobankstatement import CobankStatement
from clicker.use_cases.wallet.models.db_models.transaction import Transaction
from clicker.use_cases.cobank.models.db_models.cobankstatement import CobankStatement
from clicker.use_cases.cobank.models.db_models.cobankstatement import CobankStatement


@dataclass
class CobankUserDesposit(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "corporate_banking_cobankuserdeposit"

    cobank_statement: CobankStatement
    transaction: Union[Transaction, int]
    user: int
    user_bank_account: int
    user_bank_card: int
    amount: Decimal
    fee: Decimal
    created_at: datetime
