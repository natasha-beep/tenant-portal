import google_sheets
from werkzeug.security import generate_password_hash, check_password_hash

users = google_sheets.get_users_data()
last_user = users[-1]

username = last_user[0]
hash_from_sheet = last_user[1]

print(f'Username: {username}')
print(f'Hash from sheet: {hash_from_sheet}')
print(f'Hash length: {len(hash_from_sheet)}')

# Now create a NEW password hash with the SAME password and see if they match
# But we don't know what password was used...

# Actually, let me check if the issue is that the password is being stored as a STRING 
# but being compared differently

# Let me check the type
print(f'Hash type: {type(hash_from_sheet)}')

# Try to verify with a test password
test_result = check_password_hash(hash_from_sheet, 'password123')
print(f'Test verify result: {test_result}')

# What if the hash itself is corrupted? Let me check if it's a valid scrypt hash
if hash_from_sheet.startswith('scrypt:'):
    print('Hash format: Valid scrypt prefix')
else:
    print(f'Hash format: INVALID - starts with {hash_from_sheet[:20]}')
