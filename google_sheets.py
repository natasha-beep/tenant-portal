from google.oauth2 import service_account
from googleapiclient.discovery import build
import os

# Path to your service account file
SERVICE_ACCOUNT_FILE = 'service_account.json'

# Define the Sheets API scope
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

# Spreadsheet ID from your link (found in the URL of your Google Sheets)
SPREADSHEET_ID = '1J0QG_KwYPwA_R3FUpRVfyUx1_n7PH6u-vuhzQ6mLs00'


# Initialize the Sheets API client
def get_sheets_service():
    creds = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)
    return service


# Read data from a specific sheet and range
def read_sheet_data(sheet_name, range_name):
    service = get_sheets_service()
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=range_name).execute()
    values = result.get('values', [])
    return values


# Function to fetch data from Clients, Properties, and Contracts sheets
def get_clients_data():
    """Get all clients from Clients sheet. Format: [SSM, Company Name, Category, Year Registered, ...]"""
    range_name = 'Clients!B2:Z'  # Skip column A (row numbers) - data starts at B
    return read_sheet_data('Clients', range_name)

def get_company_list():
    """Get list of all companies for dropdown - returns list of (ssm, company_name) tuples"""
    try:
        clients_data = get_clients_data()
        if clients_data:
            return [(client[0], client[1]) for client in clients_data if len(client) > 1]
    except Exception as e:
        print(f"Error getting company list: {e}")
    return []

def find_client_by_ssm(ssm_number):
    """Find client by SSM Number"""
    try:
        clients_data = get_clients_data()
        if clients_data:
            for client in clients_data:
                if len(client) > 0 and client[0] == ssm_number:
                    return client
    except Exception as e:
        print(f"Error finding client by SSM: {e}")
    return None

def find_client_by_company_name(company_name):
    """Find client by Company Name"""
    try:
        clients_data = get_clients_data()
        if clients_data:
            for client in clients_data:
                if len(client) > 1 and client[1].lower() == company_name.lower():
                    return client
    except Exception as e:
        print(f"Error finding client by company name: {e}")
    return None
def get_client_profile(ssm_number):
    """Get full client profile from Clients sheet by SSM Number"""
    try:
        clients_data = get_clients_data()
        if clients_data:
            for client in clients_data:
                if len(client) > 0 and client[0] == ssm_number:
                    # Return dictionary with all client fields
                    return {
                        'ssm': client[0] if len(client) > 0 else '',
                        'company_name': client[1] if len(client) > 1 else '',
                        'category': client[2] if len(client) > 2 else '',
                        'year_registered': client[3] if len(client) > 3 else '',
                        'primary_contact_name': client[4] if len(client) > 4 else '',
                        'primary_contact_email': client[5] if len(client) > 5 else '',
                        'primary_contact_phone': client[6] if len(client) > 6 else '',
                        'primary_contact_designation': client[7] if len(client) > 7 else '',
                        'sec_contact_name': client[8] if len(client) > 8 else '',
                        'sec_contact_email': client[9] if len(client) > 9 else '',
                        'sec_contact_phone': client[10] if len(client) > 10 else '',
                        'sec_contact_designation': client[11] if len(client) > 11 else '',
                        'ter_contact_name': client[12] if len(client) > 12 else '',
                        'ter_contact_email': client[13] if len(client) > 13 else '',
                        'ter_contact_phone': client[14] if len(client) > 14 else '',
                        'ter_contact_designation': client[15] if len(client) > 15 else '',
                        'street_address': client[16] if len(client) > 16 else '',
                        'city': client[17] if len(client) > 17 else '',
                        'state': client[18] if len(client) > 18 else '',
                        'postcode': client[19] if len(client) > 19 else '',
                        'cluster': client[20] if len(client) > 20 else '',
                        'business_category': client[21] if len(client) > 21 else '',
                        'first_contract_date': client[22] if len(client) > 22 else '',
                        'end_date': client[23] if len(client) > 23 else '',
                        'contract_status': client[24] if len(client) > 24 else '',
                        'tenancy_period_days': client[25] if len(client) > 25 else '',
                        'number_of_contracts': client[26] if len(client) > 26 else ''
                    }
    except Exception as e:
        print(f"Error getting client profile: {e}")
    return None

def get_properties_data():
    # Fetch all columns B to Z (adjust if more columns are needed)
    range_name = 'Properties!B2:Z'
    return read_sheet_data('Properties', range_name)


def get_contracts_data():
    range_name = 'Contracts!A2:Z'  # Include column A (empty row numbers) to align with Contract Status in B
    return read_sheet_data('Contracts', range_name)

def get_users_data():
    """Get all users from Users sheet. Format: [username, password_hash, full_name, email, role, tenant_id, ssm_number]"""
    range_name = 'Users!A2:G'  # Users sheet does NOT have row numbers - data starts at A
    return read_sheet_data('Users', range_name)

def add_user_to_sheet(username, password_hash, full_name, email, role, tenant_id, ssm_number=None):
    """Add a new user to the Users sheet"""
    service = get_sheets_service()
    sheet = service.spreadsheets()
    
    # Prepare data row: [username, password_hash, full_name, email, role, tenant_id, ssm_number]
    data = [[username, password_hash, full_name, email, role, tenant_id or '', ssm_number or '']]
    
    # Append to Users sheet (Users sheet does NOT have row numbers, so start at A2)
    sheet.values().append(
        spreadsheetId=SPREADSHEET_ID,
        range="Users!A2",
        valueInputOption="RAW",
        body={'values': data}
    ).execute()

def get_complaints_data():
    """Get all complaints from Complaints sheet. Format: [tenant_id, title, description, category, priority, status, created_at]"""
    range_name = 'Complaints!A2:G'  # Complaints sheet does NOT have row numbers - data starts at A
    return read_sheet_data('Complaints', range_name)

def add_complaint_to_sheet(tenant_id, title, description, category, priority='normal'):
    """Add a new complaint to the Complaints sheet"""
    service = get_sheets_service()
    sheet = service.spreadsheets()
    
    from datetime import datetime
    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Prepare data row: [tenant_id, title, description, category, priority, status, created_at]
    data = [[tenant_id, title, description, category, priority, 'open', created_at]]
    
    # Append to Complaints sheet (starting at column B to skip row number column)
    sheet.values().append(
        spreadsheetId=SPREADSHEET_ID,
        range="Complaints!B2",
        valueInputOption="RAW",
        body={'values': data}
    ).execute()

def update_complaint_status(complaint_row_index, status):
    """Update complaint status in Google Sheets"""
    service = get_sheets_service()
    sheet = service.spreadsheets()
    
    # Row index in sheet (accounting for header)
    actual_row = complaint_row_index + 2
    
    # Update status column (F = 6th column)
    sheet.values().update(
        spreadsheetId=SPREADSHEET_ID,
        range=f"Complaints!F{actual_row}",
        valueInputOption="RAW",
        body={'values': [[status]]}
    ).execute()

def get_payments_data():
    """Get all payments from Payments sheet. Format: [tenant_id, amount, receipt_file, payment_date, status, verified_by, created_at]"""
    try:
        range_name = 'Payments!A2:G'  # Payments sheet does NOT have row numbers
        return read_sheet_data('Payments', range_name)
    except Exception as e:
        # If Payments sheet doesn't exist or is empty, return empty list
        print(f"Error reading Payments sheet: {e}")
        return []

def add_payment_to_sheet(tenant_id, amount, receipt_file, payment_date):
    """Add a new payment submission to the Payments sheet"""
    try:
        service = get_sheets_service()
        sheet = service.spreadsheets()
        
        from datetime import datetime
        
        # Prepare data row: [tenant_id, amount, receipt_file, payment_date, status, verified_by, created_at]
        data = [[
            tenant_id, 
            amount, 
            receipt_file, 
            payment_date, 
            'pending',  # status
            '',         # verified_by (admin fills this)
            datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        ]]
        
        # Append to Payments sheet
        sheet.values().append(
            spreadsheetId=SPREADSHEET_ID,
            range="Payments!A2",
            valueInputOption="RAW",
            body={'values': data}
        ).execute()
    except Exception as e:
        print(f"Error adding payment: {e}")
        raise

def update_payment_status(payment_index, status, verified_by=None):
    """Update payment status (admin verification)"""
    try:
        service = get_sheets_service()
        sheet = service.spreadsheets()
        
        actual_row = payment_index + 2  # Accounting for header
        
        # Update status column (E = 5th column)
        sheet.values().update(
            spreadsheetId=SPREADSHEET_ID,
            range=f"Payments!E{actual_row}",
            valueInputOption="RAW",
            body={'values': [[status]]}
        ).execute()
        
        # Update verified_by if provided (F = 6th column)
        if verified_by:
            sheet.values().update(
                spreadsheetId=SPREADSHEET_ID,
                range=f"Payments!F{actual_row}",
                valueInputOption="RAW",
                body={'values': [[verified_by]]}
            ).execute()
    except Exception as e:
        print(f"Error updating payment status: {e}")
        raise


def update_contract_status(contract_row_index, new_status):
    """Update contract status in Google Sheets. Row index is 0-based, actual row is index + 2."""
    try:
        service = get_sheets_service()
        sheet = service.spreadsheets()
        
        actual_row = contract_row_index + 2  # Accounting for header
        
        # Update status column A (1st column)
        sheet.values().update(
            spreadsheetId=SPREADSHEET_ID,
            range=f"Contracts!A{actual_row}",
            valueInputOption="RAW",
            body={'values': [[new_status]]}
        ).execute()
        print(f"Updated contract row {actual_row} to status: {new_status}")
    except Exception as e:
        print(f"Error updating contract status: {e}")
        raise


def get_tenant_contracts(tenant_id):
    """Get all contract rows for a specific tenant. Returns list of (row_index, contract_data) tuples."""
    try:
        contracts_data = get_contracts_data()
        tenant_contracts = []
        
        if contracts_data:
            for idx, contract in enumerate(contracts_data):
                # Check if this contract belongs to the tenant by searching all columns
                if len(contract) > 0:
                    contract_str = str(contract).lower()
                    if str(tenant_id) in contract_str:
                        tenant_contracts.append((idx, contract))
        
        return tenant_contracts
    except Exception as e:
        print(f"Error getting tenant contracts: {e}")
        return []


def create_payments_sheet():
    """Create the Payments sheet if it doesn't exist"""
    try:
        service = get_sheets_service()
        sheets = service.spreadsheets()
        
        # First, get the spreadsheet to check existing sheets
        spreadsheet = sheets.get(spreadsheetId=SPREADSHEET_ID).execute()
        sheet_titles = [sheet['properties']['title'] for sheet in spreadsheet['sheets']]
        
        # If Payments sheet already exists, just add headers if needed
        if 'Payments' in sheet_titles:
            print("Payments sheet already exists")
            return True
        
        # Create new sheet
        batch_update_request = {
            'requests': [
                {
                    'addSheet': {
                        'properties': {
                            'title': 'Payments',
                            'gridProperties': {
                                'rowCount': 100,
                                'columnCount': 7
                            }
                        }
                    }
                }
            ]
        }
        
        response = sheets.batchUpdate(
            spreadsheetId=SPREADSHEET_ID,
            body=batch_update_request
        ).execute()
        
        print(f"Payments sheet created: {response}")
        
        # Add headers
        headers = [[
            'Tenant ID',
            'Amount',
            'Receipt Ref',
            'Payment Date',
            'Status',
            'Verified By',
            'Created At'
        ]]
        
        sheets.values().update(
            spreadsheetId=SPREADSHEET_ID,
            range="Payments!A1:G1",
            valueInputOption="RAW",
            body={'values': headers}
        ).execute()
        
        print("Payments sheet headers added successfully")
        return True
        
    except Exception as e:
        print(f"Error creating Payments sheet: {e}")
        return False