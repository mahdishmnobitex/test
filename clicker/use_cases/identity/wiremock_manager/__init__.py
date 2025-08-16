from clicker.use_cases.identity.wiremock_manager.wiremock import JibitIDEWiremockManager

j = JibitIDEWiremockManager()
j.add_mapping(j.v1_tokens_generate())
j.add_mapping(j.v1_tokens_refresh())
j.add_mapping(j.v1_ibans())
j.add_mapping(j.v1_cards())
