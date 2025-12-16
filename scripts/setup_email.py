"""Interactive email configuration setup for E-Library system."""
import os
import sys

def print_header(text):
    """Print a formatted header."""
    print("\n" + "="*70)
    print(text.center(70))
    print("="*70 + "\n")

def print_section(text):
    """Print a section header."""
    print("\n" + "-"*70)
    print(text)
    print("-"*70)

def setup_gmail():
    """Setup Gmail SMTP configuration."""
    print_section("Gmail SMTP Setup")
    print("""
To use Gmail, you need:
1. A Gmail account with 2-Factor Authentication enabled
2. An App Password (NOT your regular Gmail password)

Steps to get an App Password:
1. Go to: https://myaccount.google.com/security
2. Enable 2-Step Verification if not already enabled
3. Go to: https://myaccount.google.com/apppasswords
4. Select 'Mail' and your device, then generate password
5. Copy the 16-character password (spaces will be removed automatically)
""")
    
    email = input("Enter your Gmail address: ").strip()
    app_password = input("Enter your App Password (16 characters): ").strip().replace(" ", "")
    
    return {
        'MAIL_SERVER': 'smtp.gmail.com',
        'MAIL_PORT': '587',
        'MAIL_USE_TLS': 'True',
        'MAIL_USERNAME': email,
        'MAIL_PASSWORD': app_password,
        'MAIL_DEFAULT_SENDER': email
    }

def setup_mailjet():
    """Setup Mailjet SMTP configuration."""
    print_section("Mailjet SMTP Setup")
    print("""
To use Mailjet, you need:
1. A Mailjet account (sign up at https://www.mailjet.com/)
2. A verified sender email address
3. Your API Key and Secret Key

Steps:
1. Sign up at https://www.mailjet.com/
2. Verify your sender email in Account Settings → Sender Addresses
3. Get your API credentials from Account Settings → API Keys
""")
    
    sender_email = input("Enter your verified sender email: ").strip()
    api_key = input("Enter your Mailjet API Key: ").strip()
    secret_key = input("Enter your Mailjet Secret Key: ").strip()
    
    return {
        'MAIL_SERVER': 'in-v3.mailjet.com',
        'MAIL_PORT': '587',
        'MAIL_USE_TLS': 'True',
        'MAIL_USERNAME': api_key,
        'MAIL_PASSWORD': secret_key,
        'MAIL_DEFAULT_SENDER': sender_email
    }

def setup_custom():
    """Setup custom SMTP configuration."""
    print_section("Custom SMTP Setup")
    
    server = input("Enter SMTP server (e.g., smtp.example.com): ").strip()
    port = input("Enter SMTP port (usually 587 or 465): ").strip()
    use_tls = input("Use TLS? (yes/no): ").strip().lower() == 'yes'
    username = input("Enter SMTP username: ").strip()
    password = input("Enter SMTP password: ").strip()
    sender = input("Enter sender email address: ").strip()
    
    return {
        'MAIL_SERVER': server,
        'MAIL_PORT': port,
        'MAIL_USE_TLS': 'True' if use_tls else 'False',
        'MAIL_USERNAME': username,
        'MAIL_PASSWORD': password,
        'MAIL_DEFAULT_SENDER': sender
    }

def generate_powershell_commands(config):
    """Generate PowerShell commands to set environment variables."""
    print_section("PowerShell Commands (Current Session)")
    print("\nCopy and paste these commands in your PowerShell terminal:\n")
    
    for key, value in config.items():
        print(f'$env:{key} = "{value}"')
    
    print("\n" + "-"*70)
    print("Permanent Setup (Add to your PowerShell profile)")
    print("-"*70)
    print("\nAdd these lines to your PowerShell profile:")
    print("(Run: notepad $PROFILE)\n")
    
    for key, value in config.items():
        print(f'$env:{key} = "{value}"')

def generate_config_update(config):
    """Generate config.py update instructions."""
    print_section("Alternative: Update config.py directly")
    print("""
WARNING: This method is NOT recommended for production!
Only use this for local development and testing.

Add these lines to config.py (replace existing MAIL_* settings):
""")
    
    print(f"\n    MAIL_SERVER = '{config['MAIL_SERVER']}'")
    print(f"    MAIL_PORT = {config['MAIL_PORT']}")
    print(f"    MAIL_USE_TLS = {config['MAIL_USE_TLS']}")
    print(f"    MAIL_USERNAME = '{config['MAIL_USERNAME']}'")
    print(f"    MAIL_PASSWORD = '{config['MAIL_PASSWORD']}'")
    print(f"    MAIL_DEFAULT_SENDER = '{config['MAIL_DEFAULT_SENDER']}'")

def test_configuration():
    """Prompt to test the configuration."""
    print_section("Testing Configuration")
    print("""
After setting up your email configuration, test it by running:

    python test_email.py

This will send a test email and verify your configuration is working.
""")

def main():
    """Main setup function."""
    print_header("E-Library Email Configuration Setup")
    
    print("""
This wizard will help you configure email functionality for password resets.

Choose your email provider:
1. Gmail (Recommended for development)
2. Mailjet (Current setup, requires valid credentials)
3. Custom SMTP provider
4. Exit
""")
    
    choice = input("Enter your choice (1-4): ").strip()
    
    config = None
    
    if choice == '1':
        config = setup_gmail()
    elif choice == '2':
        config = setup_mailjet()
    elif choice == '3':
        config = setup_custom()
    elif choice == '4':
        print("\nExiting setup. No changes made.")
        return
    else:
        print("\nInvalid choice. Exiting.")
        return
    
    if config:
        generate_powershell_commands(config)
        generate_config_update(config)
        test_configuration()
        
        print_header("Setup Complete!")
        print("""
Next steps:
1. Set the environment variables using the commands above
2. Restart your terminal/IDE
3. Run: python test_email.py
4. Start your Flask application and test password reset

For more information, see EMAIL_SETUP_GUIDE.md
""")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nError during setup: {str(e)}")
        sys.exit(1)