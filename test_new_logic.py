import google_sheets

contracts = google_sheets.get_contracts_data()

# Test new logic
stats = {'active': 0, 'overdue': 0, 'renewal': 0, 'terminated': 0, 'future': 0}
total_rental = 0

for contract in contracts:
    status_a = contract[0].lower() if len(contract) > 0 else ''
    status_b = contract[1].lower() if len(contract) > 1 else ''
    
    # Priority logic
    if 'overdue' in status_a:
        stats['overdue'] += 1
    elif 'terminated' in status_a or 'terminate' in status_a:
        stats['terminated'] += 1
    elif 'active' in status_a and 'renewal' not in status_b:
        stats['active'] += 1
    elif 'renewal' in status_b:
        stats['renewal'] += 1
    elif 'future tenant' in status_a:
        stats['future'] += 1
    elif 'active' in status_a:
        stats['active'] += 1
    else:
        stats['future'] += 1
    
    if len(contract) > 6:
        try:
            rental = str(contract[6]).replace(',', '')
            if rental and rental != '':
                total_rental += float(rental)
        except:
            pass

print('NEW LOGIC - Contract Status Breakdown:')
print(f'  Active: {stats["active"]}')
print(f'  Overdue: {stats["overdue"]}')
print(f'  Renewal: {stats["renewal"]}')
print(f'  Terminated: {stats["terminated"]}')
print(f'  Future: {stats["future"]}')
print(f'  Total: {sum(stats.values())}')
print(f'\nTotal Monthly Rental: RM {total_rental:,.2f}')
