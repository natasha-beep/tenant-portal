import google_sheets

users = google_sheets.get_users_data()
print(f'Total users: {len(users)}')
if users:
    u = users[0]
    print(f'First user:')
    print(f'  Username: {u[0]}')
    print(f'  Full Name: {u[2] if len(u) > 2 else "N/A"}')
    print(f'  Email: {u[3] if len(u) > 3 else "N/A"}')
    print(f'  Tenant ID: {u[5] if len(u) > 5 else "N/A"}')
    print(f'  SSM: {u[6] if len(u) > 6 else "N/A"}')
