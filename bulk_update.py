#!/usr/bin/env python3
"""Mass update all template files with new colors"""

import os
import re

def update_file(filepath):
    """Update colors in a file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Replace color codes
        content = content.replace('#667eea', '#135190')  # Purple to Navy
        content = content.replace('#764ba2', '#009fbd')   # Dark Purple to Teal
        
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False

# List of all template files
templates_dir = r'c:\Users\Nur Liyana\Desktop\tenant-portal\templates'
files = [
    'admin/complaints.html',
    'admin/complaint_detail.html',
    'admin/tenant_detail.html',
    'admin/payments.html',
    'tenant/profile.html',
    'tenant/complaints.html',
    'tenant/complaint_detail.html',
    'tenant/new_complaint.html',
    'tenant/payments.html',
    'tenant/new_payment.html',
    'tenant/dashboard.html',
    'admin/dashboard.html',
    'auth/login.html',
    'auth/register.html',
]

print("Updating template files...")
for file in files:
    filepath = os.path.join(templates_dir, file)
    if os.path.exists(filepath):
        if update_file(filepath):
            print(f"✓ Updated: {file}")
        else:
            print(f"  No changes: {file}")
    else:
        print(f"✗ Not found: {file}")

print("\nDone!")
