from clicker.client.WireMock import WiremockManager
from clicker.use_cases.direct_debit.wiremock.general_mappings import general_direct_debit_mappings

print("setup direct debit general mappings")
direct_debit_wiremock_general_mappings = WiremockManager()
for m in general_direct_debit_mappings:
    direct_debit_wiremock_general_mappings.add_mapping(m)
