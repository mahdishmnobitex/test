from clicker.use_cases.cobank.cobank_toman.wiremock_manager.toman_wiremock import CobankTomanWiremockManager

t = CobankTomanWiremockManager()
t.add_mapping(t.oauth2_token('access'))
t.add_mapping(t.oauth2_token('refresh'))
t.add_mapping(t.account())
t.add_mapping(t.account_accountId_statement())
t.add_mapping(t.revert())
t.add_mapping(t.revert_accountId_statementId())
