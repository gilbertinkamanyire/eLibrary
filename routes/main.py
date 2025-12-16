from flask import Blueprint, render_template, request, send_from_directory, current_app
from flask_login import login_required, current_user
from sqlalchemy import or_
from core.models import Book, Department, ViewLog
from core.extensions import db
import os

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Welcome/Home page."""
    recent_books = Book.query.order_by(Book.upload_date.desc()).limit(6).all()
    total_books = Book.query.count()
    total_departments = Department.query.count()
    return render_template('index.html', 
                         recent_books=recent_books,
                         total_books=total_books,
                         total_departments=total_departments)

@main_bp.route('/about')
def about():
    """About page with mission statement."""
    return render_template('about.html')

@main_bp.route('/library')
@login_required
def library():
    """Browse all content (students browse by department)."""
    query = request.args.get('q', '')
    department_id = request.args.get('department', '')
    
    # Base query
    books_query = Book.query
    
    # Filter by search query
    if query:
        books_query = books_query.filter(
            or_(
                Book.title.ilike(f'%{query}%'),
                Book.author.ilike(f'%{query}%'),
                Book.description.ilike(f'%{query}%')
            )
        )
    
    # Filter by department
    if department_id:
        books_query = books_query.filter_by(department_id=department_id)
    
    books = books_query.order_by(Book.upload_date.desc()).all()
    departments = Department.query.all()
    
    return render_template('library.html', 
                         books=books, 
                         departments=departments,
                         current_department=department_id)

@main_bp.route('/download/<int:book_id>')
@login_required
def download(book_id):
    """Download/view a resource and log the action."""
    book = Book.query.get_or_404(book_id)
    
    # Log the download
    log = ViewLog(
        user_id=current_user.id,
        book_id=book_id,
        action='download'
    )
    db.session.add(log)
    
    # Increment download count
    book.download_count += 1
    db.session.commit()
    
    # Serve the file
    upload_folder = os.path.join(current_app.root_path, current_app.config['UPLOAD_FOLDER'])
    return send_from_directory(upload_folder, book.filename, as_attachment=True)

@main_bp.route('/view/<int:book_id>')
@login_required
def view_resource(book_id):
    """View resource details and log the view."""
    book = Book.query.get_or_404(book_id)
    
    # Log the view
    log = ViewLog(
        user_id=current_user.id,
        book_id=book_id,
        action='view'
    )
    db.session.add(log)
    
    # Increment view count
    book.view_count += 1
    db.session.commit()
    
    return render_template('view_resource.html', book=book)

@main_bp.route('/serve-file/<int:book_id>')
@login_required
def serve_file(book_id):
    """Serve uploaded file for online viewing with proper MIME types."""
    book = Book.query.get_or_404(book_id)
    
    # Serve the file for online viewing (not as attachment)
    upload_folder = os.path.join(current_app.root_path, current_app.config['UPLOAD_FOLDER'])
    return send_from_directory(upload_folder, book.filename, as_attachment=False)

@main_bp.route('/pending-approval')
@login_required
def pending_approval():
    """Page for educators waiting approval."""
    return render_template('pending_approval.html')
