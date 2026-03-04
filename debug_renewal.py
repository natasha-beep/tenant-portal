import google_sheets

contracts = google_sheets.get_contracts_data()

# Check all Status A values and their counts
print('===== COLUMN A VALUES AND COUNTS =====')
status_a_counts = {}
for contract in contracts:
    status_a = contract[0] if len(contract) > 0 else ''
    if status_a not in status_a_counts:
        status_a_counts[status_a] = 0
    status_a_counts[status_a] += 1

for status, count in sorted(status_a_counts.items(), key=lambda x: x[1], reverse=True):
    print(f'"{status}": {count}')

print('\n===== DETAILED BREAKDOWN =====')

# Contracts with "Renewal" in B but "Active" in A = Active + Renewal = NOT PURE RENEWAL
active_with_renewal = [c for c in contracts if (c[0].lower() if len(c) > 0 else '') == 'active' and (c[1].lower() if len(c) > 1 else '') == 'renewal']
print(f'Active with Renewal (B): {len(active_with_renewal)}')

# Contracts with "Renewal" in B but NOT "Active" in A = PURE RENEWAL
pure_renewal = [c for c in contracts if (c[0].lower() if len(c) > 0 else '') != 'active' and (c[1].lower() if len(c) > 1 else '') == 'renewal']
print(f'Pure Renewal (non-Active): {len(pure_renewal)}')
if pure_renewal:
    print('  Examples of Pure Renewal:')
    for i, c in enumerate(pure_renewal[:5]):
        print(f'    {i+1}. A="{c[0]}", B="{c[1]}", Company="{c[2] if len(c) > 2 else ""}"')

# Only Active contracts (Active in A, no Renewal in B)
only_active = [c for c in contracts if (c[0].lower() if len(c) > 0 else '') == 'active' and (c[1].lower() if len(c) > 1 else '') != 'renewal']
print(f'\nOnly Active (no Renewal): {len(only_active)}')

# Maybe "Renewal" means only "In Renewal" in A?
in_renewal = [c for c in contracts if 'in renewal' in (c[0].lower() if len(c) > 0 else '')]
print(f'In Renewal (Column A): {len(in_renewal)}')

# Maybe "Renewal" means only contracts with B="Renewal" AND A is empty or "Renewed"?
just_renewal_in_b = [c for c in contracts if (c[1].lower() if len(c) > 1 else '') == 'renewal']
print(f'All with Renewal in B: {len(just_renewal_in_b)}')

# Count by what's important for RENEWAL display (Column B = Renewal but NOT Active)
renewal_excluding_active = [c for c in contracts if (c[0].lower() if len(c) > 0 else '') != 'active' and (c[1].lower() if len(c) > 1 else '') == 'renewal']
print(f'Renewal (B=Renewal, A≠Active): {len(renewal_excluding_active)}')

# Maybe just check: Active in A but Renewal in B = 61, Renewed in A but not Renewal in B = 47, etc
renewed_status = [c for c in contracts if (c[0].lower() if len(c) > 0 else '') == 'renewed']
print(f'\nRenewed status (Column A): {len(renewed_status)}')

# Count ACTIVE-looking contracts
active_like = [c for c in contracts if (c[0].lower() if len(c) > 0 else '') in ['active', 'renewed', '']]
print(f'Active-like (empty A, Active, or Renewed): {len(active_like)}')
