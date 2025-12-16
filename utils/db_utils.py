"""Database utilities and initialization."""
from core.extensions import db
from core.models import User, Department
from werkzeug.security import generate_password_hash

def init_database(app):
    """Initialize database and create tables."""
    with app.app_context():
        db.create_all()
        create_default_admin()
        create_default_departments()

def create_default_admin():
    """Create a default admin user if one doesn't exist."""
    admin = User.query.filter_by(role='Admin').first()
    
    if not admin:
        default_admin = User(
            username='admin',
            email='admin@elibrary.com',
            password=generate_password_hash('admin123', method='pbkdf2:sha256'),
            role='Admin',
            is_approved=True
        )
        db.session.add(default_admin)
        db.session.commit()
        print("Default admin account created (email: admin@elibrary.com, password: admin123)")

def create_default_departments():
    """Create default departments if none exist."""
    if Department.query.count() == 0:
        default_departments = [
            Department(name='Computer Science', description='Programming, Algorithms, Data Structures, AI'),
            Department(name='Business Administration (BBA)', description='Management, Finance, Marketing, Entrepreneurship'),
            Department(name='Engineering', description='Mechanical, Electrical, Civil Engineering'),
            Department(name='Mathematics', description='Calculus, Statistics, Algebra, Geometry'),
            Department(name='Science', description='Physics, Chemistry, Biology'),
            Department(name='Literature', description='English, Creative Writing, Literary Analysis'),
        ]
        
        for dept in default_departments:
            db.session.add(dept)
        
        db.session.commit()
        print(f"Created {len(default_departments)} default departments")
