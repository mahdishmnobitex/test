from clicker.use_cases.cobank.jibit_cobank.wiremock_manager.jibit_wiremock import CobankJibitWiremockManager


j = CobankJibitWiremockManager()
j.add_mapping(j.v1_tokens_generate())
j.add_mapping(j.v1_tokens_refresh())
j.add_mapping(j.v1_accounts())
j.add_mapping(j.v1_orders_augStatement_IBAN_varizPid_waitingForVerify())
j.add_mapping(j.v1_accounts_IBAN_cards())