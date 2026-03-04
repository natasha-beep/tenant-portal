from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from functools import wraps
import google_sheets

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    """Decorator to require admin role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('You do not have permission to access this page', 'error')
            return redirect(url_for('tenant.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/add-tenant', methods=['GET', 'POST'])
@login_required
@admin_required
def add_tenant():
    # Get properties for dropdown (Ready for Tenant & Vacant)
    properties_data = google_sheets.get_properties_data()
    property_options = []
    if properties_data:
        for prop in properties_data:
            # Property ID: 0, Unit Status: 10, Occupancy Status: 11
            if len(prop) > 11 and str(prop[10]).strip().lower() == 'ready for tenant' and str(prop[11]).strip().lower() == 'vacant':
                property_options.append({
                    'property_id': prop[0],
                    'unit_type': prop[1] if len(prop) > 1 else '',
                    'phase': prop[2] if len(prop) > 2 else '',
                    'building': prop[3] if len(prop) > 3 else '',
                    'floor': prop[4] if len(prop) > 4 else '',
                    'unit': prop[5] if len(prop) > 5 else '',
                    'total_sqft': prop[6] if len(prop) > 6 else '',
                    'rental_package': prop[7] if len(prop) > 7 else '',
                    'rm_sqft': prop[8] if len(prop) > 8 else '',
                    'monthly_rental': prop[9] if len(prop) > 9 else ''
                })
    if request.method == 'POST':
        # Collect form data
        data = [
            request.form.get('ssm', ''),
            request.form.get('company_name', ''),
            request.form.get('category', 'company'),
            request.form.get('year_registered', ''),
            request.form.get('primary_contact_name', ''),
            request.form.get('primary_contact_email', ''),
            request.form.get('primary_contact_phone', ''),
            request.form.get('primary_contact_designation', ''),
            request.form.get('sec_contact_name', ''),
            request.form.get('sec_contact_email', ''),
            request.form.get('sec_contact_phone', ''),
            request.form.get('sec_contact_designation', ''),
            request.form.get('ter_contact_name', ''),
            request.form.get('ter_contact_email', ''),
            request.form.get('ter_contact_phone', ''),
            request.form.get('ter_contact_designation', ''),
            request.form.get('street_address', ''),
            request.form.get('city', ''),
            request.form.get('state', ''),
            request.form.get('postcode', ''),
            request.form.get('cluster', ''),
            request.form.get('business_category', ''),
            request.form.get('property_id', ''),
            request.form.get('unit_type', ''),
            request.form.get('phase', ''),
            request.form.get('building', ''),
            request.form.get('floor', ''),
            request.form.get('unit', ''),
            request.form.get('total_sqft', ''),
            request.form.get('rental_package', ''),
            request.form.get('rm_sqft', ''),
            request.form.get('monthly_rental', ''),
            request.form.get('start_date', ''),
            request.form.get('end_date', ''),
        ]
        # Append to Clients sheet
        try:
            service = google_sheets.get_sheets_service()
            sheet = service.spreadsheets()
            sheet.values().append(
                spreadsheetId=google_sheets.SPREADSHEET_ID,
                range="Clients!B2",
                valueInputOption="RAW",
                body={'values': [data]}
            ).execute()
            flash('Tenant added successfully!', 'success')
            return redirect(url_for('admin.tenants'))
        except Exception as e:
            flash(f'Error adding tenant: {e}', 'error')
    return render_template('admin/add_tenant.html', property_options=property_options)

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard"""
    try:
        # Fetch data from Google Sheets
        clients_data = google_sheets.get_clients_data()
        properties_data = google_sheets.get_properties_data()
        # Count unique Property IDs (column 0) for accurate property count
        property_ids = set()
        if properties_data:
            for prop in properties_data:
                if len(prop) > 0 and prop[0]:
                    property_ids.add(prop[0])
        contracts_data = google_sheets.get_contracts_data()
        complaints_data = google_sheets.get_complaints_data()
        
        # Calculate contract statistics
        contract_stats = {
            'total': 0,
            'active': 0,
            'overdue': 0,
            'renewal': 0,
            'terminated': 0,
            'future': 0,
            'total_monthly_rental': 0
        }
        
        if contracts_data:
            for contract in contracts_data:
                # Column A (index 0) is PRIMARY status - ignore Column B completely
                status_a = contract[0].lower() if len(contract) > 0 else ''
                
                # Count only clear, active status categories
                if 'active' in status_a:
                    contract_stats['active'] += 1
                    contract_stats['total'] += 1
                elif 'overdue' in status_a:
                    contract_stats['overdue'] += 1
                    contract_stats['total'] += 1
                elif 'in renewal' in status_a:
                    contract_stats['renewal'] += 1
                    contract_stats['total'] += 1
                elif 'terminated' in status_a or 'terminate' in status_a:
                    contract_stats['terminated'] += 1
                    contract_stats['total'] += 1
                elif 'future tenant' in status_a:
                    contract_stats['future'] += 1
                    contract_stats['total'] += 1
                # Other statuses (Renewed, Outstanding, empty, Litigation) are not displayed
                
                # Column G (index 6) = Monthly Rental - sum all
                if len(contract) > 6:
                    try:
                        rental = str(contract[6]).replace(',', '')
                        if rental and rental != '':
                            contract_stats['total_monthly_rental'] += float(rental)
                    except:
                        pass
        
        # Calculate complaint statistics
        complaint_stats = {
            'open': 0,
            'in_progress': 0,
            'completed': 0,
            'total': 0
        }
        
        if complaints_data:
            for complaint in complaints_data:
                complaint_stats['total'] += 1
                status = complaint[5].lower() if len(complaint) > 5 else ''
                
                if 'open' in status:
                    complaint_stats['open'] += 1
                elif 'in progress' in status or 'in_progress' in status:
                    complaint_stats['in_progress'] += 1
                elif 'completed' in status or 'resolved' in status or 'closed' in status:
                    complaint_stats['completed'] += 1
                else:
                    complaint_stats['open'] += 1  # Default to open
        
        return render_template('admin/dashboard.html',
                     clients=clients_data,
                     properties=properties_data,
                     property_ids=property_ids,
                     contracts=contracts_data,
                     contract_stats=contract_stats,
                     complaints=complaints_data,
                     complaint_stats=complaint_stats)
    except Exception as e:
        flash(f'Error loading data: {str(e)}', 'error')
        return render_template('admin/dashboard.html',
                             clients=[],
                             properties=[],
                             contracts=[],
                             contract_stats={},
                             complaints=[],
                             complaint_stats={})

@admin_bp.route('/tenants')
@login_required
@admin_required
def tenants():
    """List all tenants with property count from contracts"""
    try:
        clients_data = google_sheets.get_clients_data()
        contracts_data = google_sheets.get_contracts_data()
        
        # Build a map of company names to their property count
        company_property_count = {}
        if contracts_data:
            for contract in contracts_data:
                # Column 2 (index 2) = Company name in contracts
                company_name = contract[2].lower() if len(contract) > 2 else ''
                if company_name:
                    if company_name not in company_property_count:
                        company_property_count[company_name] = 0
                    company_property_count[company_name] += 1
        
        # Enhance clients data with property count
        tenants_data = []
        if clients_data:
            for client in clients_data:
                # Index 1 = Company Name, Index 5 = Primary Email
                company_name = client[1].lower() if len(client) > 1 else ''
                property_count = company_property_count.get(company_name, 0)
                
                tenants_data.append({
                    'data': client,
                    'name': client[1] if len(client) > 1 else 'N/A',
                    'email': client[5] if len(client) > 5 else 'N/A',
                    'properties': property_count
                })
        
        return render_template('admin/tenants.html', tenants=tenants_data)
    except Exception as e:
        flash(f'Error loading tenants: {str(e)}', 'error')
        return render_template('admin/tenants.html', tenants=[])

@admin_bp.route('/tenant/<int:tenant_id>')
@login_required
@admin_required
def tenant_detail(tenant_id):
    """View tenant details and their properties with contract status"""
    try:
        clients_data = google_sheets.get_clients_data()
        tenant = None
        tenant_identifier = None
        if clients_data:
            for idx, client in enumerate(clients_data):
                if idx == tenant_id - 1:
                    tenant_identifier = client[0] if len(client) > 0 else None
                    break

        if not tenant_identifier:
            flash('Tenant not found', 'error')
            return redirect(url_for('admin.tenants'))

        # Use get_client_profile to get dict
        tenant = google_sheets.get_client_profile(tenant_identifier)
        if not tenant:
            flash('Tenant profile not found', 'error')
            return redirect(url_for('admin.tenants'))

        # Get all contracts for this tenant
        tenant_contracts = []
        contracts_data = google_sheets.get_contracts_data()
        if contracts_data and tenant.get('company_name'):
            tenant_name = tenant['company_name']
            for contract in contracts_data:
                if len(contract) > 2:
                    contract_company = contract[2].strip() if contract[2] else ""
                    if contract_company.lower() == tenant_name.lower():
                        tenant_contracts.append({
                            'status': contract[0] if len(contract) > 0 else 'N/A',
                            'property': contract[4] if len(contract) > 4 else 'N/A',
                            'rental': contract[6] if len(contract) > 6 else 'N/A',
                            'start_date': contract[7] if len(contract) > 7 else 'N/A',
                            'end_date': contract[8] if len(contract) > 8 else 'N/A',
                        })

        return render_template('admin/tenant_detail.html', tenant=tenant, tenant_id=tenant_id, contracts=tenant_contracts)
    except Exception as e:
        print(f"Error in tenant_detail: {e}")
        flash(f'Error loading tenant: {str(e)}', 'error')
        return redirect(url_for('admin.tenants'))

@admin_bp.route('/complaints')
@login_required
@admin_required
def complaints():
    """View all complaints"""
    try:
        complaints_data = google_sheets.get_complaints_data()
        # Convert to list of dicts for easier templating
        complaints_list = []
        if complaints_data:
            for idx, complaint in enumerate(complaints_data):
                complaints_list.append({
                    'id': idx,
                    'tenant_id': complaint[0] if len(complaint) > 0 else '',
                    'title': complaint[1] if len(complaint) > 1 else '',
                    'description': complaint[2] if len(complaint) > 2 else '',
                    'category': complaint[3] if len(complaint) > 3 else '',
                    'priority': complaint[4] if len(complaint) > 4 else 'normal',
                    'status': complaint[5] if len(complaint) > 5 else 'open',
                    'created_at': complaint[6] if len(complaint) > 6 else ''
                })
        return render_template('admin/complaints.html', complaints=complaints_list)
    except Exception as e:
        flash(f'Error loading complaints: {str(e)}', 'error')
        return render_template('admin/complaints.html', complaints=[])

@admin_bp.route('/complaint/<int:complaint_id>')
@login_required
@admin_required
def complaint_detail(complaint_id):
    """View complaint details"""
    try:
        complaints_data = google_sheets.get_complaints_data()
        
        if complaints_data and complaint_id < len(complaints_data):
            complaint = complaints_data[complaint_id]
            complaint_dict = {
                'id': complaint_id,
                'tenant_id': complaint[0] if len(complaint) > 0 else '',
                'title': complaint[1] if len(complaint) > 1 else '',
                'description': complaint[2] if len(complaint) > 2 else '',
                'category': complaint[3] if len(complaint) > 3 else '',
                'priority': complaint[4] if len(complaint) > 4 else 'normal',
                'status': complaint[5] if len(complaint) > 5 else 'open',
                'created_at': complaint[6] if len(complaint) > 6 else ''
            }
            return render_template('admin/complaint_detail.html', complaint=complaint_dict)
        
        flash('Complaint not found', 'error')
        return redirect(url_for('admin.complaints'))
    except Exception as e:
        flash(f'Error loading complaint: {str(e)}', 'error')
        return redirect(url_for('admin.complaints'))

@admin_bp.route('/complaint/<int:complaint_id>/status', methods=['POST'])
@login_required
@admin_required
def update_complaint_status(complaint_id):
    """Update complaint status"""
    status = request.form.get('status')
    
    try:
        google_sheets.update_complaint_status(complaint_id, status)
        flash('Complaint status updated', 'success')
    except Exception as e:
        flash(f'Error updating complaint: {str(e)}', 'error')
    
    return redirect(url_for('admin.complaint_detail', complaint_id=complaint_id))

@admin_bp.route('/payments')
@login_required
@admin_required
def payments():
    """View and manage all payments"""
    try:
        payments_data = google_sheets.get_payments_data()
        
        # Organize payments by status
        pending_payments = []
        verified_payments = []
        rejected_payments = []
        
        if payments_data:
            for idx, payment in enumerate(payments_data):
                payment_dict = {
                    'id': idx,
                    'tenant_id': payment[0] if len(payment) > 0 else '',
                    'amount': payment[1] if len(payment) > 1 else '',
                    'receipt_file': payment[2] if len(payment) > 2 else '',
                    'payment_date': payment[3] if len(payment) > 3 else '',
                    'status': payment[4].lower() if len(payment) > 4 else 'pending',
                    'verified_by': payment[5] if len(payment) > 5 else '',
                    'created_at': payment[6] if len(payment) > 6 else ''
                }
                
                if payment_dict['status'] == 'pending':
                    pending_payments.append(payment_dict)
                elif payment_dict['status'] == 'verified':
                    verified_payments.append(payment_dict)
                else:
                    rejected_payments.append(payment_dict)
        
        return render_template('admin/payments.html',
                             pending_payments=pending_payments,
                             verified_payments=verified_payments,
                             rejected_payments=rejected_payments,
                             total_pending=len(pending_payments),
                             total_verified=len(verified_payments))
    except Exception as e:
        flash(f'Error loading payments: {str(e)}', 'error')
        return render_template('admin/payments.html',
                             pending_payments=[],
                             verified_payments=[],
                             rejected_payments=[],
                             total_pending=0,
                             total_verified=0)

@admin_bp.route('/payment/<int:payment_id>/verify', methods=['POST'])
@login_required
@admin_required
def verify_payment(payment_id):
    """Verify a payment submission and automatically update contract status if verified and amount is sufficient"""
    status = request.form.get('status', 'verified')
    
    try:
        # Get payment details to find tenant ID and amount
        payments_data = google_sheets.get_payments_data()
        tenant_id = None
        payment_amount = None
        
        if payments_data and int(payment_id) < len(payments_data):
            payment = payments_data[int(payment_id)]
            tenant_id = payment[0] if len(payment) > 0 else None
            try:
                payment_amount = float(payment[1]) if len(payment) > 1 else None
            except (ValueError, TypeError):
                payment_amount = None
        
        # Update payment status
        google_sheets.update_payment_status(payment_id, status, current_user.username)
        
        # If payment verified, check amount and update contract status from Overdue to Active
        if status.lower() == 'verified' and tenant_id and payment_amount:
            contracts_data = google_sheets.get_contracts_data()
            if contracts_data:
                for idx, contract in enumerate(contracts_data):
                    # Check if this contract belongs to the tenant
                    contract_str = str(contract).lower()
                    if str(tenant_id) in contract_str:
                        # Check if contract is currently Overdue
                        current_status = contract[0].lower() if len(contract) > 0 else ''
                        
                        # Get monthly rental amount from column G (index 6)
                        try:
                            monthly_rental = float(str(contract[6]).replace(',', '')) if len(contract) > 6 else 0
                        except (ValueError, TypeError):
                            monthly_rental = 0
                        
                        if 'overdue' in current_status and monthly_rental > 0:
                            # Check if payment amount is >= monthly rental
                            if payment_amount >= monthly_rental:
                                google_sheets.update_contract_status(idx, 'Active')
                                flash(f'Payment verified for RM{payment_amount:.2f}! Contract status updated to Active for Tenant {tenant_id}', 'success')
                            else:
                                flash(f'Payment of RM{payment_amount:.2f} received (required: RM{monthly_rental:.2f}). Partial payment accepted but contract remains Overdue.', 'warning')
                        else:
                            flash(f'Payment verified for RM{payment_amount:.2f}!', 'success')
                        break
        else:
            flash(f'Payment {status}', 'success')
    except Exception as e:
        flash(f'Error updating payment: {str(e)}', 'error')
    
    return redirect(url_for('admin.payments'))
@admin_bp.route('/contracts/<status>')
@login_required
@admin_required
def contracts_by_status(status):
    """View contracts by status (active, overdue, renewal, terminated, future)"""
    from datetime import datetime, timedelta
    
    try:
        contracts_data = google_sheets.get_contracts_data()
        payments_data = google_sheets.get_payments_data()
        
        # Filter contracts by status
        filtered_contracts = []
        status_lower = status.lower()
        
        if contracts_data:
            for idx, contract in enumerate(contracts_data):
                status_a = contract[0].lower() if len(contract) > 0 else ''
                status_b = contract[1].lower() if len(contract) > 1 else ''
                
                # Check if contract matches requested status (using Column A as primary)
                match = False
                if status_lower == 'active' and 'active' in status_a:
                    match = True
                elif status_lower == 'overdue' and 'overdue' in status_a:
                    match = True
                elif status_lower == 'renewal' and 'in renewal' in status_a:
                    match = True
                elif status_lower == 'terminated' and ('terminated' in status_a or 'terminate' in status_a):
                    match = True
                elif status_lower == 'future' and 'future tenant' in status_a:
                    match = True
                
                if match:
                    # Get company name from contract[2] - this is the actual company/contract name
                    company_name = contract[2] if len(contract) > 2 else ''
                    
                    # Get tenant ID from contract (look for numeric ID in the row)
                    tenant_id = None
                    for field in contract:
                        if field and str(field).isdigit():
                            tenant_id = field
                            break
                    
                    # Calculate days overdue for overdue contracts
                    days_overdue = '-'
                    if status_lower == 'overdue':
                        try:
                            end_date_str = contract[8] if len(contract) > 8 else ''
                            if end_date_str:
                                end_date = datetime.strptime(end_date_str, '%d %b %Y')
                                days_overdue = (datetime.now() - end_date).days
                                if days_overdue < 0:
                                    days_overdue = '-'
                        except:
                            days_overdue = '-'
                    
                    # Get latest payment info for this tenant
                    payment_made = 'No'
                    payment_date = '-'
                    if payments_data and company_name:
                        for payment in payments_data:
                            # Search by company name or tenant ID
                            if len(payment) > 0:
                                payment_str = str(payment[0]).lower()
                                if company_name.lower() in payment_str or (tenant_id and str(tenant_id) in payment_str):
                                    if len(payment) > 4 and payment[4].lower() == 'verified':
                                        payment_made = 'Yes'
                                        if len(payment) > 6:
                                            payment_date = payment[6]
                                        break
                    
                    filtered_contracts.append({
                        'id': idx,
                        'status_a': status_a,
                        'status_b': status_b,
                        'company': company_name,
                        'property': contract[4] if len(contract) > 4 else '',
                        'rental': contract[6] if len(contract) > 6 else '',
                        'start_date': contract[7] if len(contract) > 7 else '',
                        'end_date': contract[8] if len(contract) > 8 else '',
                        'remaining_tenure': contract[9] if len(contract) > 9 else '',
                        'days_overdue': days_overdue,
                        'payment_made': payment_made,
                        'payment_date': payment_date
                    })
        
        return render_template('admin/contracts_by_status.html',
                             status=status,
                             contracts=filtered_contracts,
                             total=len(filtered_contracts))
    except Exception as e:
        flash(f'Error loading contracts: {str(e)}', 'error')
        return render_template('admin/contracts_by_status.html',
                             status=status,
                             contracts=[],
                             total=0)