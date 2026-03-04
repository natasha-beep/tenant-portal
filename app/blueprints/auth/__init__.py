from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user
from app.models import User

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Login route"""
    if current_user.is_authenticated:
        # Redirect based on role
        if current_user.is_admin():
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('tenant.dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.get_by_username(username)
        
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            
            # Redirect based on role
            if user.is_admin():
                return redirect(next_page or url_for('admin.dashboard'))
            else:
                return redirect(next_page or url_for('tenant.dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    """Logout route"""
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Register route for tenants"""
    import google_sheets
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        full_name = request.form.get('full_name', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        company_ssm = request.form.get('company', '').strip()
        
        if not username or not email or not full_name or not password or not company_ssm:
            flash('All fields are required', 'error')
            return redirect(url_for('auth.register'))
        
        if len(username) < 3:
            flash('Username must be at least 3 characters long', 'error')
            return redirect(url_for('auth.register'))
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return redirect(url_for('auth.register'))
        
        # Check if username already exists
        if User.get_by_username(username):
            flash(f'Username "{username}" is already taken. Please choose a different username.', 'error')
            return redirect(url_for('auth.register'))
        
        # Check if email already exists
        try:
            users_data = google_sheets.get_users_data()
            if users_data:
                for user in users_data:
                    if len(user) > 3 and user[3].lower() == email.lower():
                        flash(f'Email "{email}" is already registered. Please use a different email or login instead.', 'error')
                        return redirect(url_for('auth.register'))
        except Exception as e:
            print(f"Error checking email: {e}")
        
        # Find the client by SSM
        client_data = google_sheets.find_client_by_ssm(company_ssm)
        if not client_data:
            flash('Selected company not found. Please try again.', 'error')
            return redirect(url_for('auth.register'))
        
        # Create user with company SSM reference
        user = User.create_user(username, email, password, full_name, role='tenant', tenant_id=None, ssm_number=company_ssm)
        
        if user:
            flash('Registration successful! Your account has been linked to your client profile. Please log in.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash('An error occurred during registration. Please try again.', 'error')
    
    # Get company list for dropdown
    companies = google_sheets.get_company_list()
    return render_template('auth/register.html', companies=companies)
