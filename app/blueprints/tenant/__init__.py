from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_required, current_user
from functools import wraps
from datetime import datetime
import google_sheets
from email_service import send_complaint_notification
from werkzeug.utils import secure_filename
import os

tenant_bp = Blueprint('tenant', __name__, url_prefix='/tenant')

def tenant_required(f):
    """Decorator to require tenant role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_tenant():
            flash('You do not have permission to access this page', 'error')
            return redirect(url_for('admin.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@tenant_bp.route('/dashboard')
@login_required
@tenant_required
def dashboard():
    """Tenant dashboard with complaints and payments"""
    try:
        complaints_data = google_sheets.get_complaints_data()
        payments_data = google_sheets.get_payments_data()
        
        # Filter complaints for this tenant
        tenant_complaints = []
        if complaints_data:
            for idx, complaint in enumerate(complaints_data):
                tenant_id = complaint[0] if len(complaint) > 0 else ''
                if tenant_id == (current_user.tenant_id or current_user.username):
                    tenant_complaints.append({
                        'id': idx,
                        'tenant_id': tenant_id,
                        'title': complaint[1] if len(complaint) > 1 else '',
                        'description': complaint[2] if len(complaint) > 2 else '',
                        'category': complaint[3] if len(complaint) > 3 else '',
                        'priority': complaint[4] if len(complaint) > 4 else 'normal',
                        'status': complaint[5] if len(complaint) > 5 else 'open',
                        'created_at': complaint[6] if len(complaint) > 6 else ''
                    })
        
        # Filter payments for this tenant
        tenant_payments = []
        if payments_data:
            for payment in payments_data:
                payment_tenant_id = payment[0] if len(payment) > 0 else ''
                if payment_tenant_id == (current_user.tenant_id or current_user.username):
                    tenant_payments.append(payment)
        
        return render_template('tenant/dashboard.html', complaints=tenant_complaints, payments=tenant_payments)
    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'error')
        return render_template('tenant/dashboard.html', complaints=[], payments=[])

@tenant_bp.route('/profile')
@login_required
@tenant_required
def profile():
    """Tenant profile"""
    client_data = None
    if current_user.ssm_number:
        client_data = google_sheets.get_client_profile(current_user.ssm_number)
    return render_template('tenant/profile.html', user=current_user, client=client_data)

@tenant_bp.route('/complaints')
@login_required
@tenant_required
def complaints():
    """View tenant's complaints"""
    try:
        complaints_data = google_sheets.get_complaints_data()
        # Filter complaints for this tenant
        tenant_complaints = []
        if complaints_data:
            for idx, complaint in enumerate(complaints_data):
                tenant_id = complaint[0] if len(complaint) > 0 else ''
                if tenant_id == (current_user.tenant_id or current_user.username):
                    tenant_complaints.append({
                        'id': idx,
                        'tenant_id': tenant_id,
                        'title': complaint[1] if len(complaint) > 1 else '',
                        'description': complaint[2] if len(complaint) > 2 else '',
                        'category': complaint[3] if len(complaint) > 3 else '',
                        'priority': complaint[4] if len(complaint) > 4 else 'normal',
                        'status': complaint[5] if len(complaint) > 5 else 'open',
                        'created_at': complaint[6] if len(complaint) > 6 else ''
                    })
        
        return render_template('tenant/complaints.html', complaints=tenant_complaints)
    except Exception as e:
        flash(f'Error loading complaints: {str(e)}', 'error')
        return render_template('tenant/complaints.html', complaints=[])

@tenant_bp.route('/complaint/new', methods=['GET', 'POST'])
@login_required
@tenant_required
def new_complaint():
    """Submit a new complaint"""
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        category = request.form.get('category')
        priority = request.form.get('priority', 'normal')
        
        try:
            google_sheets.add_complaint_to_sheet(
                current_user.tenant_id or current_user.username,
                title,
                description,
                category,
                priority
            )
            
            # Send email notification to admin
            complaint_data = {
                'tenant_id': current_user.tenant_id or current_user.username,
                'title': title,
                'description': description,
                'category': category,
                'priority': priority,
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            admin_email = 'natasha@mranti.my'
            send_complaint_notification(complaint_data, admin_email)
            
            flash('Complaint submitted successfully', 'success')
            return redirect(url_for('tenant.complaints'))
        except Exception as e:
            flash(f'Error submitting complaint: {str(e)}', 'error')
    
    return render_template('tenant/new_complaint.html')

@tenant_bp.route('/complaint/<int:complaint_id>')
@login_required
@tenant_required
def complaint_detail(complaint_id):
    """View complaint details"""
    try:
        complaints_data = google_sheets.get_complaints_data()
        
        if complaints_data and complaint_id < len(complaints_data):
            complaint = complaints_data[complaint_id]
            tenant_id = complaint[0] if len(complaint) > 0 else ''
            
            # Check if complaint belongs to current tenant
            if tenant_id == (current_user.tenant_id or current_user.username):
                complaint_dict = {
                    'id': complaint_id,
                    'tenant_id': tenant_id,
                    'title': complaint[1] if len(complaint) > 1 else '',
                    'description': complaint[2] if len(complaint) > 2 else '',
                    'category': complaint[3] if len(complaint) > 3 else '',
                    'priority': complaint[4] if len(complaint) > 4 else 'normal',
                    'status': complaint[5] if len(complaint) > 5 else 'open',
                    'created_at': complaint[6] if len(complaint) > 6 else ''
                }
                return render_template('tenant/complaint_detail.html', complaint=complaint_dict)
        
        flash('Complaint not found', 'error')
        return redirect(url_for('tenant.complaints'))
    except Exception as e:
        flash(f'Error loading complaint: {str(e)}', 'error')
        return redirect(url_for('tenant.complaints'))

@tenant_bp.route('/payments')
@login_required
@tenant_required
def payments():
    """View tenant's payment history"""
    try:
        payments_data = google_sheets.get_payments_data()
        # Filter payments for this tenant
        tenant_payments = []
        if payments_data:
            for idx, payment in enumerate(payments_data):
                tenant_id = payment[0] if len(payment) > 0 else ''
                if tenant_id == (current_user.tenant_id or current_user.username):
                    tenant_payments.append({
                        'id': idx,
                        'tenant_id': tenant_id,
                        'amount': payment[1] if len(payment) > 1 else '',
                        'receipt_file': payment[2] if len(payment) > 2 else '',
                        'payment_date': payment[3] if len(payment) > 3 else '',
                        'status': payment[4] if len(payment) > 4 else 'pending',
                        'verified_by': payment[5] if len(payment) > 5 else '',
                        'created_at': payment[6] if len(payment) > 6 else ''
                    })
        
        return render_template('tenant/payments.html', payments=tenant_payments)
    except Exception as e:
        flash(f'Error loading payments: {str(e)}', 'error')
        return render_template('tenant/payments.html', payments=[])

@tenant_bp.route('/payment/new', methods=['GET', 'POST'])
@login_required
@tenant_required
def new_payment():
    """Submit a new payment with receipt upload"""
    if request.method == 'POST':
        amount = request.form.get('amount')
        payment_date = request.form.get('payment_date')
        receipt_file = request.files.get('receipt_file')
        
        try:
            if not amount or not payment_date:
                flash('Amount and payment date are required', 'error')
                return redirect(url_for('tenant.new_payment'))
            
            if not receipt_file or receipt_file.filename == '':
                flash('Receipt file is required', 'error')
                return redirect(url_for('tenant.new_payment'))
            
            # Validate file type
            if not receipt_file.filename.lower().endswith('.pdf'):
                flash('Only PDF files are allowed', 'error')
                return redirect(url_for('tenant.new_payment'))
            
            # Create uploads directory if it doesn't exist
            upload_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'uploads')
            os.makedirs(upload_dir, exist_ok=True)
            
            # Generate unique filename
            tenant_id = current_user.tenant_id or current_user.username
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = secure_filename(f"{tenant_id}_{timestamp}_{receipt_file.filename}")
            filepath = os.path.join(upload_dir, filename)
            
            # Save file
            receipt_file.save(filepath)
            
            # Store file path in sheet (just filename, not full path)
            google_sheets.add_payment_to_sheet(
                tenant_id,
                amount,
                filename,  # Store just the filename
                payment_date
            )
            
            flash('Payment submitted successfully with receipt! Admin will verify and update your account.', 'success')
            return redirect(url_for('tenant.payments'))
        except Exception as e:
            flash(f'Error submitting payment: {str(e)}', 'error')
    
    return render_template('tenant/new_payment.html')

@tenant_bp.route('/payment/receipt/<filename>')
@login_required
def download_receipt(filename):
    """Download payment receipt PDF"""
    try:
        upload_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'uploads')
        filepath = os.path.join(upload_dir, secure_filename(filename))
        
        # Security check: verify file exists and is a PDF
        if not os.path.exists(filepath) or not filepath.lower().endswith('.pdf'):
            flash('Receipt file not found', 'error')
            return redirect(url_for('tenant.payments'))
        
        return send_file(filepath, as_attachment=True, download_name=filename)
    except Exception as e:
        flash(f'Error downloading receipt: {str(e)}', 'error')
        return redirect(url_for('tenant.payments'))

