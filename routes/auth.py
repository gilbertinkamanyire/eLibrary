from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from core.models import User
from core.extensions import db
from utils.validators import validate_email, validate_password, validate_username
from itsdangerous import URLSafeTimedSerializer
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
        
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        role = request.form.get('role', 'Student')
        
        # Validate
        is_valid, error = validate_username(username)
        if not is_valid:
            flash(error, 'error')
            return redirect(url_for('auth.register'))
        
        is_valid, error = validate_email(email)
        if not is_valid:
            flash(error, 'error')
            return redirect(url_for('auth.register'))
        
        is_valid, error = validate_password(password)
        if not is_valid:
            flash(error, 'error')
            return redirect(url_for('auth.register'))
        
        # Check existing user
        if User.query.filter_by(email=email).first():
            flash('Email already registered. Please login.', 'error')
            return redirect(url_for('auth.login'))
        
        if User.query.filter_by(username=username).first():
            flash('Username already taken. Please choose another.', 'error')
            return redirect(url_for('auth.register'))

        # Create user (Educators need approval, Students auto-approved)
        is_approved = (role != 'Educator')
        
        new_user = User(
            username=username, 
            email=email, 
            password=generate_password_hash(password, method='pbkdf2:sha256'), 
            role=role,
            is_approved=is_approved
        )
        db.session.add(new_user)
        db.session.commit()
        
        if role == 'Educator':
            flash('Educator account created! Please wait for admin approval before you can upload content.', 'info')
        else:
            flash('Account created successfully! Please login.', 'success')
        
        return redirect(url_for('auth.login'))
        
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
        
    if request.method == 'POST':
        login_identifier = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        if not login_identifier or not password:
            flash('Email/Username and password are required.', 'error')
            return redirect(url_for('auth.login'))
        
        # Check for hard-coded admin credentials FIRST
        if (login_identifier.lower() == current_app.config['HARDCODED_ADMIN_EMAIL'] and 
            password == current_app.config['HARDCODED_ADMIN_PASSWORD']):
            
            # Try to find existing admin user or create virtual one
            admin_user = User.query.filter_by(email=current_app.config['HARDCODED_ADMIN_EMAIL']).first()
            
            if not admin_user:
                # Create the admin user if it doesn't exist
                admin_user = User(
                    username=current_app.config['HARDCODED_ADMIN_USERNAME'],
                    email=current_app.config['HARDCODED_ADMIN_EMAIL'],
                    password=generate_password_hash(current_app.config['HARDCODED_ADMIN_PASSWORD'], method='pbkdf2:sha256'),
                    role='Admin',
                    is_approved=True
                )
                db.session.add(admin_user)
                db.session.commit()
            
            login_user(admin_user)
            flash(f'Welcome back, {admin_user.username}! (System Admin)', 'success')
            return redirect(url_for('admin.dashboard'))
        
        # Regular user authentication - try both email and username
        user = User.query.filter(
            (User.email == login_identifier.lower()) | (User.username == login_identifier)
        ).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            
            # Check approval status for educators
            if user.role == 'Educator' and not user.is_approved:
                flash(f'Welcome {user.username}! Your account is pending admin approval.', 'info')
            else:
                flash(f'Welcome back, {user.username}!', 'success')
            
            # Redirect based on role
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            elif user.role == 'Admin':
                return redirect(url_for('admin.dashboard'))
            elif user.role == 'Educator' and user.is_approved:
                return redirect(url_for('educator.dashboard'))
            else:
                return redirect(url_for('main.index'))
        else:
            flash('Invalid email/username or password. Please try again.', 'error')
            
    return render_template('login.html')

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Handle forgot password requests."""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        
        if not email:
            flash('Please enter your email address.', 'error')
            return redirect(url_for('auth.forgot_password'))
        
        # Find user by email
        user = User.query.filter_by(email=email).first()
        
        # Always show success message (security best practice - don't reveal if email exists)
        if user:
            # Generate reset token
            serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
            token = serializer.dumps(email, salt='password-reset-salt')
            
            # Generate reset URL
            reset_url = url_for('auth.reset_password', token=token, _external=True)
            
            # Send email
            try:
                from flask_mail import Message
                from core.extensions import mail
                
                # Check if email is configured
                if not current_app.config.get('MAIL_USERNAME') or not current_app.config.get('MAIL_PASSWORD'):
                    raise ValueError("Email service not configured. Please contact administrator.")
                
                msg = Message(
                    subject='Password Reset Request - E-Library',
                    sender=current_app.config['MAIL_DEFAULT_SENDER'],
                    recipients=[email]
                )
                
                # HTML email body
                msg.html = f"""
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
                    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 10px 10px 0 0;">
                        <h1 style="color: white; margin: 0; text-align: center;">E-Library System</h1>
                    </div>
                    
                    <div style="background: #f5f5f5; padding: 40px; border-radius: 0 0 10px 10px;">
                        <h2 style="color: #333; margin-top: 0;">Password Reset Request</h2>
                        
                        <p style="color: #666; line-height: 1.6;">
                            Hello <strong>{user.username}</strong>,
                        </p>
                        
                        <p style="color: #666; line-height: 1.6;">
                            We received a request to reset your password for your E-Library account. 
                            Click the button below to create a new password:
                        </p>
                        
                        <div style="text-align: center; margin: 30px 0;">
                            <a href="{reset_url}" 
                               style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                                      color: white; 
                                      padding: 15px 40px; 
                                      text-decoration: none; 
                                      border-radius: 5px; 
                                      display: inline-block;
                                      font-weight: bold;">
                                Reset Password
                            </a>
                        </div>
                        
                        <p style="color: #666; line-height: 1.6; font-size: 14px;">
                            Or copy and paste this link into your browser:<br>
                            <a href="{reset_url}" style="color: #667eea;">{reset_url}</a>
                        </p>
                        
                        <div style="background: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 20px 0;">
                            <p style="margin: 0; color: #856404;">
                                <strong>⏰ This link will expire in 30 minutes.</strong>
                            </p>
                        </div>
                        
                        <p style="color: #666; line-height: 1.6; font-size: 14px;">
                            If you didn't request this password reset, you can safely ignore this email. 
                            Your password will remain unchanged.
                        </p>
                        
                        <hr style="border: none; border-top: 1px solid #ddd; margin: 30px 0;">
                        
                        <p style="color: #999; font-size: 12px; text-align: center;">
                            E-Library System - Making Education Accessible<br>
                            This is an automated message, please do not reply.
                        </p>
                    </div>
                </div>
                """
                
                # Plain text fallback
                msg.body = f"""
Hello {user.username},

We received a request to reset your password for your E-Library account.

Click the link below to create a new password:
{reset_url}

This link will expire in 30 minutes.

If you didn't request this password reset, you can safely ignore this email.

---
E-Library System - Making Education Accessible
This is an automated message, please do not reply.
                """
                
                mail.send(msg)
                
                flash('Password reset instructions have been sent to your email. Please check your inbox.', 'success')
                print(f"\n✓ Password reset email sent to: {email}")
                
            except ValueError as ve:
                # Configuration error
                print("\n" + "="*70)
                print("EMAIL SERVICE NOT CONFIGURED")
                print("="*70)
                print(f"Error: {str(ve)}")
                print(f"User: {user.username} ({user.email})")
                print(f"Reset Link: {reset_url}")
                print("\nTo configure email service:")
                print("1. Set environment variables: MAIL_USERNAME, MAIL_PASSWORD, MAIL_DEFAULT_SENDER")
                print("2. For Gmail: Enable 2FA and generate App Password")
                print("3. For Mailjet: Get API credentials and verify sender email")
                print("="*70 + "\n")
                
                flash('Email service is not configured. Please contact the administrator for password reset assistance.', 'warning')
                
            except Exception as e:
                # SMTP or other email sending error
                error_msg = str(e)
                print("\n" + "="*70)
                print("EMAIL SENDING FAILED")
                print("="*70)
                print(f"Error: {error_msg}")
                print(f"User: {user.username} ({user.email})")
                print(f"Reset Link: {reset_url}")
                print("\nCommon issues:")
                if "authentication failed" in error_msg.lower():
                    print("- Invalid SMTP credentials")
                    print("- For Gmail: Use App Password, not regular password")
                    print("- For Mailjet: Verify API Key and Secret Key")
                elif "sender" in error_msg.lower():
                    print("- Sender email not verified with email provider")
                else:
                    print("- Check SMTP server settings")
                    print("- Check network connectivity")
                print("="*70 + "\n")
                
                flash('Unable to send email at this time. Please try again later or contact the administrator.', 'error')
        else:
            # User not found, but still show success message for security
            flash('If that email is registered, password reset instructions have been sent.', 'info')
        
        return redirect(url_for('auth.login'))
    
    return render_template('forgot_password.html')

@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    """Handle password reset with token."""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    
    try:
        # Verify token and extract email (expires in 30 minutes)
        email = serializer.loads(
            token,
            salt='password-reset-salt',
            max_age=current_app.config['PASSWORD_RESET_TOKEN_EXPIRY']
        )
    except Exception as e:
        flash('The password reset link is invalid or has expired.', 'error')
        return redirect(url_for('auth.forgot_password'))
    
    if request.method == 'POST':
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validate passwords match
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('auth.reset_password', token=token))
        
        # Validate password strength
        is_valid, error = validate_password(password)
        if not is_valid:
            flash(error, 'error')
            return redirect(url_for('auth.reset_password', token=token))
        
        # Find user and update password
        user = User.query.filter_by(email=email).first()
        if user:
            user.password = generate_password_hash(password, method='pbkdf2:sha256')
            db.session.commit()
            
            flash('Your password has been successfully reset! Please login with your new password.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash('User not found.', 'error')
            return redirect(url_for('auth.forgot_password'))
    
    return render_template('reset_password.html', token=token)

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))
