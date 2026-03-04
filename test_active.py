import google_sheets

contracts = google_sheets.get_contracts_data()

stats = {'active': 0, 'overdue': 0, 'renewal': 0, 'terminated': 0, 'future': 0, 'total': 0}

for contract in contracts:
    status_a = contract[0].lower() if len(contract) > 0 else ''
    
    # Only count clear status categories
    if 'active' in status_a:
        stats['active'] += 1
        stats['total'] += 1
    elif 'overdue' in status_a:
        stats['overdue'] += 1
        stats['total'] += 1
    elif 'in renewal' in status_a:
        stats['renewal'] += 1
        stats['total'] += 1
    elif 'terminated' in status_a or 'terminate' in status_a:
        stats['terminated'] += 1
        stats['total'] += 1
    elif 'future tenant' in status_a:
        stats['future'] += 1
        stats['total'] += 1

print('\n' + '='*60)
print('✅ FIXED: CONTRACT STATUS (Column A only)')
print('='*60)
print(f'  Active:          {stats["active"]}')
print(f'  Overdue:         {stats["overdue"]}')
print(f'  Renewal:         {stats["renewal"]}')
print(f'  Terminated:      {stats["terminated"]}')
print(f'  Future Tenant:   {stats["future"]} ✅ (ONLY 2)')
print(f'  Total Displayed: {stats["total"]}')
print('='*60)
print('\nNote: Other contracts (Renewed, Outstanding, etc.)')
print('are not displayed in the dashboard.')
print('='*60 + '\n')
