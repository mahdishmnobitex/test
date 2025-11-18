from dataclasses import dataclass
from typing import Optional
from clicker.client.DatabaseBaseModelQuerier import DatabaseBaseModelQuerier


@dataclass
class CobankStatement(DatabaseBaseModelQuerier):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def table_name(self):
        return "corporate_banking_cobankuserdeposit"

    cobank_statement: CoBankStatement
    transaction: Transaction
    user: User
    user_bank_account: Optional["BankAccount"]
    user_bank_card: Optional["BankCard"]
    amount: Decimal
    fee: Decimal
    created_at: datetime