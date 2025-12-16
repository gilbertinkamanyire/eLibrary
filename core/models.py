from core.extensions import db
from flask_login import UserMixin
from datetime import datetime

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(50), nullable=False, default='Student')  # Student, Educator, Admin
    is_approved = db.Column(db.Boolean, default=True)  # For educator approval (Students auto-approved)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    uploaded_books = db.relationship('Book', backref='uploader', lazy=True, foreign_keys='Book.uploader_id')
    view_logs = db.relationship('ViewLog', backref='viewer', lazy=True)

class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    books = db.relationship('Book', backref='department', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'book_count': len(self.books)
        }

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(150), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('department.id'), nullable=False)
    description = db.Column(db.Text, nullable=True)
    filename = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(50), nullable=True)  # pdf, doc, video, etc.
    uploader_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    view_count = db.Column(db.Integer, default=0)
    download_count = db.Column(db.Integer, default=0)
    
    # Relationships
    view_logs = db.relationship('ViewLog', backref='book', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'author': self.author,
            'department': self.department.name if self.department else 'Unknown',
            'description': self.description,
            'filename': self.filename,
            'file_type': self.file_type,
            'view_count': self.view_count,
            'download_count': self.download_count
        }

class ViewLog(db.Model):
    """Track when users view/download content."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    action = db.Column(db.String(20), nullable=False)  # 'view' or 'download'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user': self.viewer.username if self.viewer else 'Unknown',
            'book': self.book.title if self.book else 'Unknown',
            'action': self.action,
            'timestamp': self.timestamp.strftime('%Y-%m-%d %H:%M')
        }
