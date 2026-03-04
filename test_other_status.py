import google_sheets

contracts = google_sheets.get_contracts_data()

# Check what the other statuses should be
print('===== OTHER STATUSES (not Active/Overdue/Renewal/Terminated/Future) =====')

status_counts = {
    'renewed': 0,
    'outstanding': 0,
    'empty': 0,
    'litigation': 0,
    'other': 0
}

for contract in contracts:
    status_a = contract[0].lower() if len(contract) > 0 else ''
    
    if status_a == 'renewed':
        status_counts['renewed'] += 1
    elif status_a == 'outstanding':
        status_counts['outstanding'] += 1
    elif status_a == '':
        status_counts['empty'] += 1
    elif status_a == 'litigation':
        status_counts['litigation'] += 1
    elif status_a not in ['active', 'overdue', 'in renewal', 'terminated', 'future tenant']:
        print(f'Unknown status: "{status_a}"')
        status_counts['other'] += 1

print('Renewed:', status_counts['renewed'])
print('Outstanding:', status_counts['outstanding'])
print('Empty:', status_counts['empty'])
print('Litigation:', status_counts['litigation'])
print('Other:', status_counts['other'])
print()
print('Total "other":', sum(status_counts.values()))

# These might be considered "ACTIVE" as well?
print('\nMaybe Renewed and Outstanding should be in ACTIVE category?')
print('  Then: Active = 203 + 85 (Renewed) + 16 (Outstanding) = 304')
print('  Future = 2 + 11 (empty) + 1 (Litigation) = 14')
