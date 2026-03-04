from werkzeug.security import generate_password_hash, check_password_hash

password = 'password123'

# Generate a hash
hashed = generate_password_hash(password)
print(f'Generated hash: {hashed}')

# Try to verify
result = check_password_hash(hashed, password)
print(f'Check result: {result}')

# Try with the hash from Google Sheets
gs_hash = 'scrypt:32768:8:1$STM5RUh1bnNu4MJc$f2311920959be042e6e7f03b1e6861a245022f4b2a0a8bc0c2691c4a2f40eeedf20b0c4f16963da1bff318e0c1d1a3f423ea482fea189019e20b2e16a7a10ca5'
result2 = check_password_hash(gs_hash, password)
print(f'Check GS hash result: {result2}')
