from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from core.models import Department, Book
from core.extensions import db
from core.decorators import admin_required

dept_bp = Blueprint('department', __name__, url_prefix='/departments')

@dept_bp.route('/')
@login_required
def list_departments():
    """List all departments with book counts."""
    departments = Department.query.all()
    return render_template('departments.html', departments=departments)

@dept_bp.route('/<int:dept_id>')
@login_required
def view_department(dept_id):
    """View books in a specific department."""
    department = Department.query.get_or_404(dept_id)
    books = Book.query.filter_by(department_id=dept_id).order_by(Book.upload_date.desc()).all()
    return render_template('department_view.html', department=department, books=books)

@dept_bp.route('/manage')
@login_required
@admin_required
def manage():
    """Admin page to manage departments."""
    departments = Department.query.all()
    return render_template('manage_departments.html', departments=departments)

@dept_bp.route('/create', methods=['POST'])
@login_required
@admin_required
def create():
    """Create a new department."""
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    
    if not name:
        flash('Department name is required.', 'error')
        return redirect(url_for('department.manage'))
    
    # Check if department already exists
    if Department.query.filter_by(name=name).first():
        flash(f'Department "{name}" already exists.', 'error')
        return redirect(url_for('department.manage'))
    
    new_dept = Department(name=name, description=description)
    db.session.add(new_dept)
    db.session.commit()
    
    flash(f'Department "{name}" created successfully!', 'success')
    return redirect(url_for('department.manage'))

@dept_bp.route('/delete/<int:dept_id>', methods=['POST'])
@login_required
@admin_required
def delete(dept_id):
    """Delete a department (only if no books are in it)."""
    department = Department.query.get_or_404(dept_id)
    
    if department.books:
        flash(f'Cannot delete "{department.name}" because it contains {len(department.books)} book(s).', 'error')
        return redirect(url_for('department.manage'))
    
    db.session.delete(department)
    db.session.commit()
    
    flash(f'Department "{department.name}" deleted successfully.', 'success')
    return redirect(url_for('department.manage'))
