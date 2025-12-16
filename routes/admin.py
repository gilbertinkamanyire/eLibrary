from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from core.models import User, Book, Department, ViewLog
from core.extensions import db
from core.decorators import admin_required
from flask_login import login_required
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard with comprehensive statistics."""
    # User statistics
    total_users = User.query.count()
    total_students = User.query.filter_by(role='Student').count()
    total_educators = User.query.filter_by(role='Educator').count()
    pending_educators = User.query.filter_by(role='Educator', is_approved=False).count()
    
    # Content statistics
    total_books = Book.query.count()
    total_departments = Department.query.count()
    total_views = ViewLog.query.count()
    total_downloads = ViewLog.query.filter_by(action='download').count()
    
    # Top content
    top_books = db.session.query(Book, func.count(ViewLog.id).label('view_count'))\
        .outerjoin(ViewLog, Book.id == ViewLog.book_id)\
        .group_by(Book.id)\
        .order_by(func.count(ViewLog.id).desc())\
        .limit(5).all()
    
    # Recent uploads
    recent_books = Book.query.order_by(Book.upload_date.desc()).limit(5).all()
    
    # Active departments
    dept_stats = db.session.query(
        Department,
        func.count(Book.id).label('book_count')
    ).outerjoin(Book, Department.id == Book.department_id)\
     .group_by(Department.id)\
     .all()
    
    return render_template('admin_dashboard.html',
                         total_users=total_users,
                         total_students=total_students,
                         total_educators=total_educators,
                         pending_educators=pending_educators,
                         total_books=total_books,
                         total_departments=total_departments,
                         total_views=total_views,
                         total_downloads=total_downloads,
                         top_books=top_books,
                         recent_books=recent_books,
                         dept_stats=dept_stats)

@admin_bp.route('/users')
@login_required
@admin_required
def manage_users():
    """Manage all users."""
    users = User.query.order_by(User.date_created.desc()).all()
    return render_template('manage_users.html', users=users)

@admin_bp.route('/approve-educator/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def approve_educator(user_id):
    """Approve an educator account."""
    user = User.query.get_or_404(user_id)
    
    if user.role != 'Educator':
        flash('Only educators can be approved.', 'error')
        return redirect(url_for('admin.manage_users'))
    
    user.is_approved = True
    db.session.commit()
    
    flash(f'Educator "{user.username}" has been approved!', 'success')
    return redirect(url_for('admin.manage_users'))

@admin_bp.route('/revoke-educator/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def revoke_educator(user_id):
    """Revoke educator approval."""
    user = User.query.get_or_404(user_id)
    
    if user.role != 'Educator':
        flash('Only educators can be revoked.', 'error')
        return redirect(url_for('admin.manage_users'))
    
    user.is_approved = False
    db.session.commit()
    
    flash(f'Educator "{user.username}" approval has been revoked.', 'info')
    return redirect(url_for('admin.manage_users'))

@admin_bp.route('/delete-user/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    """Delete a user account."""
    user = User.query.get_or_404(user_id)
    
    if user.role == 'Admin':
        flash('Cannot delete admin accounts.', 'error')
        return redirect(url_for('admin.manage_users'))
    
    username = user.username
    db.session.delete(user)
    db.session.commit()
    
    flash(f'User "{username}" has been deleted.', 'success')
    return redirect(url_for('admin.manage_users'))
