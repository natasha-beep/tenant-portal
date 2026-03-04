import google_sheets

# Read with full range to see structure
contracts_full = google_sheets.read_sheet_data('Contracts', 'Contracts!A2:Z')

print('First 5 contracts with FULL range A2:Z:')
for i, contract in enumerate(contracts_full[:5]):
    print(f'\nContract {i+1}:')
    print(f'  A (Row#): "{contract[0] if len(contract) > 0 else ""}"')
    print(f'  B (Status): "{contract[1] if len(contract) > 1 else ""}"')
    print(f'  C (Contract): "{contract[2] if len(contract) > 2 else ""}"')
    print(f'  D (Company): "{contract[3] if len(contract) > 3 else ""}"')
    print(f'  E (Lease): "{contract[4] if len(contract) > 4 else ""}"')
    print(f'  F (Property): "{contract[5] if len(contract) > 5 else ""}"')
    print(f'  G (SqFt): "{contract[6] if len(contract) > 6 else ""}"')
    print(f'  H (Rental): "{contract[7] if len(contract) > 7 else ""}"')
