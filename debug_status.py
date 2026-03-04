import google_sheets

contracts = google_sheets.get_contracts_data()

# Look at contracts with different statuses
print('===== ANALYZING CONTRACT STATUSES =====\n')

# Group by Column A and B combinations
status_combos = {}
for contract in contracts:
    status_a = contract[0] if len(contract) > 0 else ''
    status_b = contract[1] if len(contract) > 1 else ''
    key = f'A:"{status_a}" | B:"{status_b}"'
    
    if key not in status_combos:
        status_combos[key] = 0
    status_combos[key] += 1

print('All Status Combinations:')
for combo, count in sorted(status_combos.items(), key=lambda x: x[1], reverse=True):
    print(f'{combo} => {count}')

print('\n===== CHECKING FOR SPECIFIC KEYWORDS =====\n')

# Check what values are in Column A and B that should indicate status
renewal_contracts = [c for c in contracts if len(c) > 1 and 'renewal' in c[1].lower()]
terminated_contracts = [c for c in contracts if len(c) > 1 and 'terminate' in c[1].lower()]
overdue_contracts = [c for c in contracts if (len(c) > 0 and 'overdue' in c[0].lower()) or (len(c) > 1 and 'overdue' in c[1].lower())]

print(f'Renewal contracts (keyword in B): {len(renewal_contracts)}')
if renewal_contracts:
    print(f'  Example: A="{renewal_contracts[0][0]}", B="{renewal_contracts[0][1]}"')

print(f'\nTerminated contracts (keyword in B): {len(terminated_contracts)}')
if terminated_contracts:
    print(f'  Example: A="{terminated_contracts[0][0]}", B="{terminated_contracts[0][1]}"')

print(f'\nOverdue contracts (keyword in A or B): {len(overdue_contracts)}')
if overdue_contracts:
    print(f'  Example: A="{overdue_contracts[0][0]}", B="{overdue_contracts[0][1]}"')

print('\n===== FUTURE/OTHER CONTRACTS =====\n')
future_contracts = []
for contract in contracts:
    status_a = contract[0].lower() if len(contract) > 0 else ''
    status_b = contract[1].lower() if len(contract) > 1 else ''
    full_status = (status_a + ' ' + status_b).lower()
    
    if 'active' not in full_status and 'overdue' not in full_status and 'renewal' not in full_status and 'terminate' not in full_status:
        future_contracts.append(contract)

print(f'Future/Other contracts: {len(future_contracts)}')
print(f'Examples:')
for i, contract in enumerate(future_contracts[:5]):
    print(f'  {i+1}. A="{contract[0]}", B="{contract[1]}", Company="{contract[2] if len(contract) > 2 else ""}"')
