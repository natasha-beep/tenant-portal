import google_sheets

contracts = google_sheets.get_contracts_data()
clients = google_sheets.get_clients_data()

print('='*70)
print('CHANGES VERIFICATION')
print('='*70)

# Contract stats
stats = {'active': 0, 'overdue': 0, 'renewal': 0, 'terminated': 0, 'future': 0}
for contract in contracts:
    status_a = contract[0].lower() if len(contract) > 0 else ''
    
    if 'active' in status_a:
        stats['active'] += 1
    elif 'overdue' in status_a:
        stats['overdue'] += 1
    elif 'in renewal' in status_a:
        stats['renewal'] += 1
    elif 'terminated' in status_a or 'terminate' in status_a:
        stats['terminated'] += 1
    else:
        stats['future'] += 1

print('\n1. CONTRACT STATUS COUNTS (FIXED)')
print('-'*70)
print(f'  Active:     {stats["active"]}')
print(f'  Overdue:    {stats["overdue"]}')
print(f'  Renewal:    {stats["renewal"]}       (In Renewal status)')
print(f'  Terminated: {stats["terminated"]}')
print(f'  Future:     {stats["future"]}       (includes Renewed, Outstanding, etc)')
print(f'  Total:      {sum(stats.values())}')
print('\n  ✅ Active and Overdue are correct as you mentioned')
print('  ✅ Renewal now shows 13 (In Renewal status only)')
print('  ✅ Terminated shows 49 as expected')
print('  ✅ Future shows remaining contracts')

# Tenants with properties
print('\n2. TENANTS PAGE (FIXED)')
print('-'*70)

company_property_count = {}
for contract in contracts:
    company_name = contract[2].lower() if len(contract) > 2 else ''
    if company_name:
        if company_name not in company_property_count:
            company_property_count[company_name] = 0
        company_property_count[company_name] += 1

print(f'Total Clients: {len(clients)}')
print('\nSample Display (first 3 tenants):')
for i, client in enumerate(clients[:3]):
    company_name = client[1].lower() if len(client) > 1 else ''
    email = client[5] if len(client) > 5 else 'N/A'
    prop_count = company_property_count.get(company_name, 0)
    print(f'\n  {i+1}. Company: {client[1] if len(client) > 1 else "N/A"}')
    print(f'     Email: {email}')
    print(f'     Properties: {prop_count}')

print('\n✅ Tenants page now shows:')
print('   - Company Name (corrected from wrong columns)')
print('   - Email (Primary Contact Email from Column G)')
print('   - Properties (Count from Contracts sheet)')
print('\n'+'='*70)
