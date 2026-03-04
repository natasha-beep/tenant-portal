from flask import Flask, redirect, url_for
from flask_login import LoginManager, current_user
from email_service import mail
import os

# Create app
template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))
static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'static'))
app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
app.secret_key = '8cfb4bfeec7e3067e8dd5e875ab468af9e62d804da0caf3b'

# Email configuration
app.config['MAIL_SERVER'] = 'localhost'
app.config['MAIL_PORT'] = 1025  # Local mail server for testing
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_DEFAULT_SENDER'] = 'noreply@mranti.my'

# Initialize Mail
mail.init_app(app)

# Initialize LoginManager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'

# Import models first
from app.models import User

# User loader callback
@login_manager.user_loader
def load_user(user_id):
    return User.get_by_id(user_id)

# Register blueprints
from app.blueprints.auth import auth_bp
from app.blueprints.admin import admin_bp
from app.blueprints.tenant import tenant_bp

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(tenant_bp)

# Root route
@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.is_admin():
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('tenant.dashboard'))
    return redirect(url_for('auth.login'))


