import google_sheets

# Get clients data
clients = google_sheets.get_clients_data()
print('===== CLIENTS DATA STRUCTURE =====')
print(f'Total clients: {len(clients)}')
print()

if clients:
    print('First client - all columns:')
    client = clients[0]
    for i, val in enumerate(client):
        col_letter = chr(66 + i)  # B, C, D, etc (since Clients range starts at B)
        print(f'  Column {col_letter} (index {i}): {val}')
    print()
    
    print('\nSecond client:')
    if len(clients) > 1:
        client = clients[1]
        for i, val in enumerate(client):
            col_letter = chr(66 + i)
            print(f'  Column {col_letter} (index {i}): {val}')
    
# Get contracts data to count by status
contracts = google_sheets.get_contracts_data()
print('\n===== CONTRACT DATA STRUCTURE =====')
print(f'Total contracts: {len(contracts)}')
print()

if contracts:
    print('First contract - first 15 columns:')
    contract = contracts[0]
    for i, val in enumerate(contract[:15]):
        col_letter = chr(65 + i)  # A, B, C, etc
        print(f'  Column {col_letter} (index {i}): {val}')
    print()
    
    # Analyze status columns
    print('===== STATUS ANALYSIS (first 50 contracts) =====')
    status_a_values = {}
    status_b_values = {}
    
    for contract in contracts[:50]:
        if len(contract) > 0:
            val_a = contract[0]
            if val_a not in status_a_values:
                status_a_values[val_a] = 0
            status_a_values[val_a] += 1
        if len(contract) > 1:
            val_b = contract[1]
            if val_b not in status_b_values:
                status_b_values[val_b] = 0
            status_b_values[val_b] += 1
    
    print('Unique values in Column A (Status) with counts:')
    for val, count in sorted(status_a_values.items()):
        print(f'  "{val}": {count}')
    
    print('\nUnique values in Column B (Secondary Status) with counts:')
    for val, count in sorted(status_b_values.items()):
        print(f'  "{val}": {count}')
        
    # Full count
    print('\n===== FULL CONTRACT STATUS COUNT =====')
    stats = {'active': 0, 'overdue': 0, 'renewal': 0, 'terminated': 0, 'other': 0}
    
    for contract in contracts:
        status_a = contract[0].lower() if len(contract) > 0 else ''
        status_b = contract[1].lower() if len(contract) > 1 else ''
        full_status = (status_a + ' ' + status_b).lower()
        
        if 'active' in full_status:
            stats['active'] += 1
        elif 'overdue' in full_status or 'days overdue' in full_status:
            stats['overdue'] += 1
        elif 'renewal' in full_status:
            stats['renewal'] += 1
        elif 'terminate' in full_status:
            stats['terminated'] += 1
        else:
            stats['other'] += 1
    
    print(f'Active: {stats["active"]}')
    print(f'Overdue: {stats["overdue"]}')
    print(f'Renewal: {stats["renewal"]}')
    print(f'Terminated: {stats["terminated"]}')
    print(f'Other/Future: {stats["other"]}')
    print(f'Total: {sum(stats.values())}')
