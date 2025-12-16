"""Test email configuration for the E-Library system."""
from flask import Flask
from flask_mail import Mail, Message
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config.config import Config

def test_email():
    """Test the email configuration."""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    mail = Mail(app)
    
    print("\n" + "="*70)
    print("EMAIL CONFIGURATION TEST")
    print("="*70)
    print(f"MAIL_SERVER: {app.config.get('MAIL_SERVER', 'Not Set')}")
    print(f"MAIL_PORT: {app.config.get('MAIL_PORT', 'Not Set')}")
    print(f"MAIL_USE_TLS: {app.config.get('MAIL_USE_TLS', 'Not Set')}")
    print(f"MAIL_USERNAME: {app.config.get('MAIL_USERNAME', 'Not Set')}")
    
    password = app.config.get('MAIL_PASSWORD')
    if password:
        print(f"MAIL_PASSWORD: {'*' * len(password)} (Set)")
    else:
        print(f"MAIL_PASSWORD: Not Set")
    
    print(f"MAIL_DEFAULT_SENDER: {app.config.get('MAIL_DEFAULT_SENDER', 'Not Set')}")
    print("="*70)
    
    # Check if configuration is complete
    if not app.config.get('MAIL_USERNAME') or not app.config.get('MAIL_PASSWORD'):
        print("\n⚠ WARNING: Email is not configured!")
        print("\nTo configure email, run:")
        print("  python setup_email.py")
        print("\nOr see QUICK_EMAIL_FIX.md for quick setup instructions.")
        print("="*70 + "\n")
        return
    
    try:
        print("\nAttempting to send test email...")
        
        with app.app_context():
            msg = Message(
                subject='E-Library Email Test',
                sender=app.config['MAIL_DEFAULT_SENDER'],
                recipients=[app.config['MAIL_DEFAULT_SENDER']]  # Send to self for testing
            )
            
            msg.body = """
This is a test email from the E-Library system.

If you received this email, the email configuration is working correctly!

E-Library System
"""
            
            msg.html = """
<div style="font-family: Arial, sans-serif; padding: 20px;">
    <h2>E-Library Email Test</h2>
    <p>This is a test email from the E-Library system.</p>
    <p>If you received this email, the email configuration is working correctly!</p>
    <hr>
    <p style="color: #666; font-size: 12px;">E-Library System</p>
</div>
"""
            
            mail.send(msg)
            print("\n" + "="*70)
            print("✓ EMAIL SENT SUCCESSFULLY!")
            print("="*70)
            print(f"✓ Test email sent to: {app.config['MAIL_DEFAULT_SENDER']}")
            print("\nPlease check your inbox (and spam folder) to confirm receipt.")
            print("\nYour email configuration is working correctly!")
            print("You can now use the password reset feature in the application.")
            
    except Exception as e:
        print("\n" + "="*70)
        print("✗ EMAIL SENDING FAILED!")
        print("="*70)
        print(f"Error: {str(e)}")
        print("\nCommon Solutions:")
        
        error_msg = str(e).lower()
        if "authentication" in error_msg or "535" in error_msg:
            print("\n1. AUTHENTICATION ERROR")
            print("   - For Gmail: Use App Password, not regular password")
            print("   - For Mailjet: Verify API Key and Secret Key")
            print("   - Run: python setup_email.py")
        elif "sender" in error_msg or "from" in error_msg:
            print("\n2. SENDER EMAIL ERROR")
            print("   - Verify sender email with your email provider")
            print("   - For Gmail: Use same email for username and sender")
        else:
            print("\n3. CONNECTION ERROR")
            print("   - Check your internet connection")
            print("   - Verify SMTP server and port settings")
            print("   - Check firewall/antivirus settings")
        
        print("\nFor detailed setup instructions, see:")
        print("  - QUICK_EMAIL_FIX.md (quick 5-minute setup)")
        print("  - EMAIL_SETUP_GUIDE.md (comprehensive guide)")
        
    print("="*70 + "\n")

if __name__ == '__main__':
    test_email()