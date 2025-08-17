from clicker.use_cases.identity.wiremock_manager.wiremock import JibitIDEWiremockManager

j = JibitIDEWiremockManager()
j.add_mapping(j.v1_tokens_generate())
j.add_mapping(j.v1_tokens_refresh())
j.add_mapping(j.v1_ibans())
j.add_mapping(j.v1_cards())
j.add_mapping(j.v1_services_matching__cardNumber__name())
j.add_mapping(j.v1_services_matching__iban__name())
j.add_mapping(j.v1_services_matching__nationalCode__mobileNumber())
j.add_mapping(j.v1_services_matching__nationalCode__cardNumber())
j.add_mapping(j.v1_services_matching__nationalCode__iban())
j.add_mapping(j.v1_services_identity_similarity())
