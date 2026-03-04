from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
import google_sheets
import uuid

class User(UserMixin):
    """User model for Flask-Login - uses Google Sheets"""
    
    def __init__(self, id, username, email, full_name, role='tenant', tenant_id=None, ssm_number=None):
        self.id = id
        self.username = username
        self.email = email
        self.full_name = full_name
        self.role = role
        self.tenant_id = tenant_id
        self.ssm_number = ssm_number
    
    @staticmethod
    def get_by_username(username):
        """Get user by username from Google Sheets"""
        try:
            users_data = google_sheets.get_users_data()
            if users_data:
                for idx, user in enumerate(users_data):
                    # Assuming format: [username, password_hash, full_name, email, role, tenant_id]
                    if len(user) > 0 and user[0] == username:
                        return User(
                            id=str(idx),
                            username=user[0],
                            email=user[3] if len(user) > 3 else '',
                            full_name=user[2] if len(user) > 2 else '',
                            role=user[4] if len(user) > 4 else 'tenant',
                            tenant_id=user[5] if len(user) > 5 else None,
                            ssm_number=user[6] if len(user) > 6 else None
                        )
        except Exception as e:
            print(f"Error getting user by username: {e}")
        return None
    
    @staticmethod
    def get_by_id(user_id):
        """Get user by ID (index) from Google Sheets"""
        try:
            users_data = google_sheets.get_users_data()
            if users_data and int(user_id) < len(users_data):
                user = users_data[int(user_id)]
                if len(user) > 0:
                    return User(
                        id=user_id,
                        username=user[0],
                        email=user[3] if len(user) > 3 else '',
                        full_name=user[2] if len(user) > 2 else '',
                        role=user[4] if len(user) > 4 else 'tenant',
                        tenant_id=user[5] if len(user) > 5 else None,
                        ssm_number=user[6] if len(user) > 6 else None
                    )
        except Exception as e:
            print(f"Error getting user by ID: {e}")
        return None
    
    @staticmethod
    def create_user(username, email, password, full_name, role='tenant', tenant_id=None, ssm_number=None):
        """Create a new user in Google Sheets"""
        try:
            # Check if user already exists
            if User.get_by_username(username):
                return None
            
            # Generate tenant_id if not provided (especially for tenants)
            if tenant_id is None and role == 'tenant':
                tenant_id = f"TENANT-{uuid.uuid4().hex[:8].upper()}"
            
            # Hash the password
            hashed_password = generate_password_hash(password)
            
            # Add user to Google Sheets
            google_sheets.add_user_to_sheet(username, hashed_password, full_name, email, role, tenant_id, ssm_number)
            
            # Return the created user
            return User.get_by_username(username)
        except Exception as e:
            print(f"Error creating user: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def check_password(self, password):
        """Check if password is correct"""
        try:
            users_data = google_sheets.get_users_data()
            if users_data:
                for user in users_data:
                    if len(user) > 0 and user[0] == self.username and len(user) > 1:
                        return check_password_hash(user[1], password)
        except Exception as e:
            print(f"Error checking password: {e}")
            import traceback
            traceback.print_exc()
        return False
    
    def is_admin(self):
        """Check if user is admin"""
        return self.role == 'admin'
    
    def is_tenant(self):
        """Check if user is tenant"""
        return self.role == 'tenant'

