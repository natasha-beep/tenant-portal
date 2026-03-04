import google_sheets

contracts = google_sheets.get_contracts_data()

# Test updated logic
stats = {'active': 0, 'overdue': 0, 'renewal': 0, 'terminated': 0, 'future': 0}
total_rental = 0

for contract in contracts:
    status_a = contract[0].lower() if len(contract) > 0 else ''
    
    # Use Column A as primary indicator
    if 'active' in status_a:
        stats['active'] += 1
    elif 'overdue' in status_a:
        stats['overdue'] += 1
    elif 'in renewal' in status_a:
        stats['renewal'] += 1
    elif 'terminated' in status_a or 'terminate' in status_a:
        stats['terminated'] += 1
    elif 'future tenant' in status_a:
        stats['future'] += 1
    else:
        # Everything else (Renewed, Outstanding, empty, Litigation, etc)
        stats['future'] += 1
    
    if len(contract) > 6:
        try:
            rental = str(contract[6]).replace(',', '')
            if rental and rental != '':
                total_rental += float(rental)
        except:
            pass

print('FINAL CONTRACT STATUS BREAKDOWN:')
print(f'  Active: {stats["active"]}')
print(f'  Overdue: {stats["overdue"]}')
print(f'  Renewal (In Renewal): {stats["renewal"]}')
print(f'  Terminated: {stats["terminated"]}')
print(f'  Future: {stats["future"]}')
print(f'  Total: {sum(stats.values())}')
print(f'\nTotal Monthly Rental: RM {total_rental:,.2f}')

print('\n✅ Expected by User:')
print('  Future: 2')
print('  Renewal: 13')
print('  Terminated: 49')
