from clicker.use_cases.direct_debit.payman_wiremock_manager.payman_wiremock import (
    payman_wiremock_manager,
)

p = payman_wiremock_manager()
p.add_mapping(p.outh_token())
p.add_mapping(p.v1_payman_create())
p.add_mapping(p.create_contract_outh())
p.add_mapping(p.v1_payman_getId())
p.add_mapping(p.v1_payman_update())
p.add_mapping(p.update_contract_outh())
p.add_mapping(p.v1_payman_status_change())
p.add_mapping(p.v1_payman_pay())
p.add_mapping(p.v1_reports_transactions())
p.add_mapping(p.v1_payman_pay_trace())
