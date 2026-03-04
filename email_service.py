"""
Email service module for sending notifications
"""
from flask_mail import Mail, Message
from flask import current_app

mail = Mail()

def send_complaint_notification(complaint_data, admin_email):
    """
    Send email notification to admin when a complaint is submitted
    
    Args:
        complaint_data: dict with complaint information
        admin_email: email address of admin to notify
    """
    try:
        subject = f"New Complaint: {complaint_data.get('title', 'N/A')}"
        
        body = f"""
A new complaint has been submitted through the Tenant Portal:

Tenant ID: {complaint_data.get('tenant_id', 'N/A')}
Title: {complaint_data.get('title', 'N/A')}
Category: {complaint_data.get('category', 'N/A')}
Priority: {complaint_data.get('priority', 'N/A')}

Description:
{complaint_data.get('description', 'N/A')}

Submitted At: {complaint_data.get('created_at', 'N/A')}

Please log in to the admin portal to view and manage this complaint.
"""
        
        msg = Message(
            subject=subject,
            recipients=[admin_email],
            body=body,
            sender=current_app.config.get('MAIL_DEFAULT_SENDER', 'noreply@mranti.my')
        )
        
        mail.send(msg)
        print(f"✓ Email notification sent to {admin_email}")
        return True
    except Exception as e:
        print(f"✗ Error sending email: {str(e)}")
        return False

def send_admin_welcome_email(admin_email, username, password):
    """
    Send welcome email to admin with login credentials
    
    Args:
        admin_email: email address of admin
        username: admin username
        password: temporary password (if needed)
    """
    try:
        subject = "Admin Portal Access"
        
        body = f"""
Welcome to the MRANTI Tenant Portal Admin Dashboard!

Your admin account has been created:
Username: {username}

You can now log in to the admin portal to manage tenant complaints and view statistics.

Admin Portal URL: http://localhost:5000/admin/dashboard

Please keep your credentials secure.
"""
        
        msg = Message(
            subject=subject,
            recipients=[admin_email],
            body=body,
            sender=current_app.config.get('MAIL_DEFAULT_SENDER', 'noreply@mranti.my')
        )
        
        mail.send(msg)
        print(f"✓ Welcome email sent to {admin_email}")
        return True
    except Exception as e:
        print(f"✗ Error sending welcome email: {str(e)}")
        return False
