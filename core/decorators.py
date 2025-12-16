"""Custom decorators for route protection and access control."""
from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user

def admin_required(f):
    """
    Decorator to require admin role for a route.
    Usage: @admin_required
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('auth.login'))
        
        if current_user.role != 'Admin':
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('main.index'))
        
        return f(*args, **kwargs)
    return decorated_function

def educator_required(f):
    """
    Decorator to require approved educator or admin role.
    Usage: @educator_required
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('auth.login'))
        
        if current_user.role not in ['Educator', 'Admin']:
            flash('Access denied. Educator privileges required.', 'error')
            return redirect(url_for('main.index'))
        
        # Check if educator is approved
        if current_user.role == 'Educator' and not current_user.is_approved:
            flash('Your educator account is pending admin approval.', 'info')
            return redirect(url_for('main.index'))
        
        return f(*args, **kwargs)
    return decorated_function

def approved_user_required(f):
    """
    Decorator to require an approved user account.
    Usage: @approved_user_required
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('auth.login'))
        
        if current_user.role == 'Educator' and not current_user.is_approved:
            flash('Your account is pending approval. Please wait for admin confirmation.', 'info')
            return redirect(url_for('main.pending_approval'))
        
        return f(*args, **kwargs)
    return decorated_function

def role_required(*roles):
    """
    Decorator to require specific role(s) for a route.
    Usage: @role_required('Admin', 'Educator')
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'error')
                return redirect(url_for('auth.login'))
            
            if current_user.role not in roles:
                flash(f'Access denied. Required role: {", ".join(roles)}', 'error')
                return redirect(url_for('main.index'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator
