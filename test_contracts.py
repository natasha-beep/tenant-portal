import google_sheets

contracts = google_sheets.get_contracts_data()

print('Sample contract statuses (first 50):')
statuses = {}
for i, contract in enumerate(contracts[:50]):
    status = contract[0] if len(contract) > 0 else ''
    if status not in statuses:
        statuses[status] = 0
    statuses[status] += 1

for status, count in sorted(statuses.items()):
    print(f'  "{status}": {count}')

print()
print('Sample contracts with all details:')
for contract in contracts[:10]:
    status = contract[0] if len(contract) > 0 else 'EMPTY'
    contract_name = contract[1] if len(contract) > 1 else 'N/A'
    company = contract[2] if len(contract) > 2 else 'N/A'
    rental = contract[6] if len(contract) > 6 else 'N/A'
    print(f'Status="{status}" | Contract="{contract_name}" | Company="{company}" | Rental="{rental}"')
