from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from core.models import User, Book, ViewLog
from core.extensions import db
from utils.validators import validate_username, validate_password
from sqlalchemy import func

profile_bp = Blueprint('profile', __name__, url_prefix='/profile')

@profile_bp.route('/settings')
@login_required
def settings():
    """User profile settings page."""
    return render_template('settings.html')

@profile_bp.route('/change-username', methods=['POST'])
@login_required
def change_username():
    """Change user's username."""
    new_username = request.form.get('new_username', '').strip()
    password = request.form.get('password', '')
    
    # Verify password
    if not check_password_hash(current_user.password, password):
        flash('Incorrect password. Please try again.', 'error')
        return redirect(url_for('profile.settings'))
    
    # Validate new username
    is_valid, error = validate_username(new_username)
    if not is_valid:
        flash(error, 'error')
        return redirect(url_for('profile.settings'))
    
    # Check if username already exists
    if User.query.filter_by(username=new_username).first():
        flash('Username already taken. Please choose another.', 'error')
        return redirect(url_for('profile.settings'))
    
    old_username = current_user.username
    current_user.username = new_username
    db.session.commit()
    
    flash(f'Username changed from "{old_username}" to "{new_username}"!', 'success')
    return redirect(url_for('profile.settings'))

@profile_bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    """Change user's password."""
    current_password = request.form.get('current_password', '')
    new_password = request.form.get('new_password', '')
    confirm_password = request.form.get('confirm_password', '')
    
    # Verify current password
    if not check_password_hash(current_user.password, current_password):
        flash('Current password is incorrect.', 'error')
        return redirect(url_for('profile.settings'))
    
    # Validate new password
    is_valid, error = validate_password(new_password)
    if not is_valid:
        flash(error, 'error')
        return redirect(url_for('profile.settings'))
    
    # Check if passwords match
    if new_password != confirm_password:
        flash('New passwords do not match.', 'error')
        return redirect(url_for('profile.settings'))
    
    current_user.password = generate_password_hash(new_password, method='pbkdf2:sha256')
    db.session.commit()
    
    flash('Password changed successfully!', 'success')
    return redirect(url_for('profile.settings'))

@profile_bp.route('/my-content')
@login_required
def my_content():
    """View user's uploaded content (for educators)."""
    if current_user.role not in ['Educator', 'Admin']:
        flash('Access denied.', 'error')
        return redirect(url_for('main.index'))
    
    books = Book.query.filter_by(uploader_id=current_user.id).order_by(Book.upload_date.desc()).all()
    
    # Get view statistics for each book
    book_stats = []
    for book in books:
        views = ViewLog.query.filter_by(book_id=book.id).count()
        unique_viewers = db.session.query(func.count(func.distinct(ViewLog.user_id)))\
            .filter(ViewLog.book_id == book.id).scalar()
        
        book_stats.append({
            'book': book,
            'total_views': views,
            'unique_viewers': unique_viewers
        })
    
    return render_template('my_content.html', book_stats=book_stats)

@profile_bp.route('/book-analytics/<int:book_id>')
@login_required
def book_analytics(book_id):
    """View detailed analytics for a specific book."""
    book = Book.query.get_or_404(book_id)
    
    # Ensure user owns this book or is admin
    if book.uploader_id != current_user.id and current_user.role != 'Admin':
        flash('Access denied.', 'error')
        return redirect(url_for('main.index'))
    
    # Get all view logs for this book
    view_logs = ViewLog.query.filter_by(book_id=book_id)\
        .order_by(ViewLog.timestamp.desc()).all()
    
    return render_template('book_analytics.html', book=book, view_logs=view_logs)
