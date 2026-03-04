import google_sheets
from app.models import User

# Test getting user by username
username = 'danishsyahmi'
password = 'password123'  # The password used during registration

user = User.get_by_username(username)
print(f'User found: {user}')
if user:
    print(f'  Username: {user.username}')
    print(f'  Full Name: {user.full_name}')
    print(f'  Email: {user.email}')
    print(f'  Role: {user.role}')
    
    # Test password check
    password_correct = user.check_password(password)
    print(f'\nPassword check for "{password}": {password_correct}')
else:
    print(f'User not found!')
    
# Check raw data
users_data = google_sheets.get_users_data()
print(f'\nTotal users: {len(users_data)}')
print(f'Last user: {users_data[-1][0]} (should be danishsyahmi)')

