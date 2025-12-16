"""Check Mailjet account status and sender verification."""
import requests
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config.config import Config

def check_mailjet_status():
    """Check Mailjet account and sender status."""
    api_key = Config.MAIL_USERNAME
    secret_key = Config.MAIL_PASSWORD
    sender_email = Config.MAIL_DEFAULT_SENDER
    
    print("\n" + "="*70)
    print("MAILJET ACCOUNT STATUS CHECK")
    print("="*70)
    print(f"API Key: {api_key[:20]}...")
    print(f"Sender Email: {sender_email}")
    print("="*70)
    
    # Check sender status
    print("\nChecking sender email verification status...")
    try:
        url = "https://api.mailjet.com/v3/REST/sender"
        response = requests.get(url, auth=(api_key, secret_key))
        
        if response.status_code == 200:
            data = response.json()
            senders = data.get('Data', [])
            
            if not senders:
                print("\n⚠ WARNING: No sender emails found in your Mailjet account!")
                print("\nYou need to add and verify your sender email:")
                print("1. Go to: https://app.mailjet.com/account/sender")
                print("2. Click 'Add a Sender Domain or Address'")
                print(f"3. Add: {sender_email}")
                print("4. Verify the email by clicking the link sent to your inbox")
            else:
                print(f"\n✓ Found {len(senders)} sender(s) in your account:")
                
                sender_found = False
                for sender in senders:
                    email = sender.get('Email', 'N/A')
                    status = sender.get('Status', 'N/A')
                    
                    if email.lower() == sender_email.lower():
                        sender_found = True
                        if status == 'Active':
                            print(f"\n✓ {email} - Status: {status} (VERIFIED)")
                        else:
                            print(f"\n⚠ {email} - Status: {status} (NOT VERIFIED)")
                            print("\nYour sender email is not verified!")
                            print("Check your email inbox for verification link from Mailjet.")
                    else:
                        print(f"  - {email} - Status: {status}")
                
                if not sender_found:
                    print(f"\n⚠ WARNING: {sender_email} is NOT in your verified senders list!")
                    print("\nYou need to add and verify this email:")
                    print("1. Go to: https://app.mailjet.com/account/sender")
                    print("2. Click 'Add a Sender Domain or Address'")
                    print(f"3. Add: {sender_email}")
                    print("4. Verify the email by clicking the link sent to your inbox")
        else:
            print(f"\n✗ Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"\n✗ Error checking sender status: {str(e)}")
    
    # Check account info
    print("\n" + "-"*70)
    print("Checking account information...")
    try:
        url = "https://api.mailjet.com/v3/REST/myprofile"
        response = requests.get(url, auth=(api_key, secret_key))
        
        if response.status_code == 200:
            data = response.json()
            profile = data.get('Data', [{}])[0]
            
            print(f"\n✓ Account Email: {profile.get('Email', 'N/A')}")
            print(f"✓ Account Name: {profile.get('Firstname', '')} {profile.get('Lastname', '')}")
            
        else:
            print(f"\n⚠ Could not retrieve account info: {response.status_code}")
            
    except Exception as e:
        print(f"\n✗ Error checking account: {str(e)}")
    
    print("\n" + "="*70)
    print("NEXT STEPS:")
    print("="*70)
    print("1. Verify your sender email at: https://app.mailjet.com/account/sender")
    print("2. Check spam/junk folder for test emails")
    print("3. If still having issues, contact Mailjet support")
    print("="*70 + "\n")

if __name__ == '__main__':
    try:
        check_mailjet_status()
    except Exception as e:
        print(f"\nError: {str(e)}")
        print("\nMake sure 'requests' library is installed:")
        print("  pip install requests")