"""File upload and validation utilities."""
import os
from werkzeug.utils import secure_filename
from flask import current_app

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

def generate_unique_filename(filename, upload_folder):
    """Generate a unique filename to avoid conflicts."""
    filename = secure_filename(filename)
    base, ext = os.path.splitext(filename)
    counter = 1
    
    while os.path.exists(os.path.join(upload_folder, filename)):
        filename = f"{base}_{counter}{ext}"
        counter += 1
    
    return filename

def save_uploaded_file(file, upload_folder):
    """
    Save an uploaded file with validation.
    Returns: (success: bool, filename: str, error_message: str)
    """
    if not file or file.filename == '':
        return False, None, 'No file selected.'
    
    if not allowed_file(file.filename):
        allowed = ', '.join(current_app.config['ALLOWED_EXTENSIONS'])
        return False, None, f'Invalid file type. Allowed: {allowed}'
    
    # Generate unique filename
    filename = generate_unique_filename(file.filename, upload_folder)
    
    try:
        os.makedirs(upload_folder, exist_ok=True)
        file.save(os.path.join(upload_folder, filename))
        return True, filename, None
    except Exception as e:
        return False, None, f'Error saving file: {str(e)}'

def delete_file(filename, upload_folder):
    """
    Delete a file from the upload folder.
    Returns: (success: bool, error_message: str)
    """
    try:
        file_path = os.path.join(upload_folder, filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            return True, None
        return True, 'File not found (already deleted)'
    except Exception as e:
        return False, f'Error deleting file: {str(e)}'
