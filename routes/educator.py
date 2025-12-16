from flask import Blueprint, render_template, request, redirect, url_for, flash, send_from_directory, current_app
from flask_login import login_required, current_user
from core.models import Book, Department, ViewLog
from core.extensions import db
from core.decorators import educator_required
from utils.file_utils import save_uploaded_file, delete_file
from utils.validators import validate_book_data
import os
from datetime import datetime

educator_bp = Blueprint('educator', __name__, url_prefix='/educator')

@educator_bp.route('/dashboard')
@login_required
@educator_required
def dashboard():
    """Educator dashboard for uploading content."""
    books = Book.query.filter_by(uploader_id=current_user.id).order_by(Book.upload_date.desc()).all()
    departments = Department.query.all()
    return render_template('educator_dashboard.html', books=books, departments=departments)

@educator_bp.route('/upload', methods=['POST'])
@login_required
@educator_required
def upload_resource():
    """Handle resource upload."""
    title = request.form.get('title', '').strip()
    author = request.form.get('author', '').strip()
    department_id = request.form.get('department_id')
    description = request.form.get('description', '').strip()
    file = request.files.get('file')
    
    # Validate department
    if not department_id:
        flash('Please select a department.', 'error')
        return redirect(url_for('educator.dashboard'))
    
    department = Department.query.get(department_id)
    if not department:
        flash('Invalid department selected.', 'error')
        return redirect(url_for('educator.dashboard'))
    
    # Validate book data
    is_valid, error = validate_book_data(title, author, department.name)
    if not is_valid:
        flash(error, 'error')
        return redirect(url_for('educator.dashboard'))
    
    # Save file
    upload_folder = os.path.join(current_app.root_path, current_app.config['UPLOAD_FOLDER'])
    success, filename, error = save_uploaded_file(file, upload_folder)
    
    if not success:
        flash(error, 'error')
        return redirect(url_for('educator.dashboard'))
    
    # Determine file type
    file_ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else 'unknown'
    
    # Create database record
    new_book = Book(
        title=title,
        author=author,
        department_id=department_id,
        description=description,
        filename=filename,
        file_type=file_ext,
        uploader_id=current_user.id
    )
    db.session.add(new_book)
    db.session.commit()
    
    flash(f'Resource "{title}" uploaded successfully to {department.name}!', 'success')
    return redirect(url_for('educator.dashboard'))

@educator_bp.route('/create-document', methods=['GET', 'POST'])
@login_required
@educator_required
def create_document():
    """Create a new document using rich text or markdown editor."""
    departments = Department.query.all()
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip() or current_user.username
        department_id = request.form.get('department_id')
        description = request.form.get('description', '').strip()
        editor_type = request.form.get('editor_type', 'rich')
        
        # Validate department
        if not department_id:
            flash('Please select a department.', 'error')
            return redirect(url_for('educator.create_document'))
        
        department = Department.query.get(department_id)
        if not department:
            flash('Invalid department selected.', 'error')
            return redirect(url_for('educator.create_document'))
        
        # Validate title
        if not title:
            flash('Document title is required.', 'error')
            return redirect(url_for('educator.create_document'))
        
        # Get content based on editor type
        if editor_type == 'markdown':
            markdown_content = request.form.get('markdown_content', '').strip()
            if not markdown_content:
                flash('Document content cannot be empty.', 'error')
                return redirect(url_for('educator.create_document'))
            
            # Convert markdown to HTML - simple implementation
            # For production, consider using markdown2 or markdown library
            html_content = markdown_content.replace('\n', '<br>')
            file_type = 'md'
            
            # Create markdown file
            upload_folder = os.path.join(current_app.root_path, current_app.config['UPLOAD_FOLDER'])
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"doc_{timestamp}_{current_user.id}.md"
            filepath = os.path.join(upload_folder, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
        else:
            # Rich text editor
            rich_content = request.form.get('content', '').strip()
            if not rich_content or rich_content == '<p><br></p>':
                flash('Document content cannot be empty.', 'error')
                return redirect(url_for('educator.create_document'))
            
            file_type = 'html'
            
            # Create HTML file with styling
            html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.8;
            max-width: 800px;
            margin: 0 auto;
            padding: 40px 20px;
            color: #333;
            background: #f5f5f5;
        }}
        .document-header {{
            border-bottom: 3px solid #667eea;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }}
        h1 {{ color: #667eea; margin: 0 0 10px 0; }}
        .meta {{ color: #666; font-size: 0.9rem; }}
        .content {{
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
    </style>
</head>
<body>
    <div class="document-header">
        <h1>{title}</h1>
        <div class="meta">By {author} | {department.name}</div>
    </div>
    <div class="content">
        {rich_content}
    </div>
</body>
</html>"""
            
            # Save HTML file
            upload_folder = os.path.join(current_app.root_path, current_app.config['UPLOAD_FOLDER'])
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"doc_{timestamp}_{current_user.id}.html"
            filepath = os.path.join(upload_folder, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html_template)
        
        # Create database record
        new_book = Book(
            title=title,
            author=author,
            department_id=department_id,
            description=description or 'Created using online document editor',
            filename=filename,
            file_type=file_type,
            uploader_id=current_user.id
        )
        db.session.add(new_book)
        db.session.commit()
        
        flash(f'Document "{title}" created successfully!', 'success')
        return redirect(url_for('educator.dashboard'))
    
    return render_template('create_document.html', departments=departments)

@educator_bp.route('/delete/<int:book_id>', methods=['POST'])
@login_required
@educator_required
def delete_resource(book_id):
    """Delete uploaded resource."""
    book = Book.query.get_or_404(book_id)
    
    # Ensure user owns this book or is admin
    if book.uploader_id != current_user.id and current_user.role != 'Admin':
        flash('Access denied.', 'error')
        return redirect(url_for('educator.dashboard'))
    
    # Delete file
    upload_folder = os.path.join(current_app.root_path, current_app.config['UPLOAD_FOLDER'])
    success, error = delete_file(book.filename, upload_folder)
    
    if not success:
        flash(error, 'error')
    
    # Delete from database
    db.session.delete(book)
    db.session.commit()
    
    flash('Resource deleted successfully.', 'success')
    return redirect(url_for('educator.dashboard'))
