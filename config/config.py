import os

class Config:
    """Application configuration."""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///elibrary.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload settings - ACCEPT ALL FILE TYPES
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB max file size (increased for large content)
    ALLOWED_EXTENSIONS = {
        # Documents
        'pdf', 'doc', 'docx', 'txt', 'rtf', 'odt',
        # Presentations
        'ppt', 'pptx', 'odp',
        # Spreadsheets
        'xls', 'xlsx', 'ods', 'csv',
        # E-books
        'epub', 'mobi', 'azw', 'azw3',
        # Images
        'jpg', 'jpeg', 'png', 'gif', 'bmp', 'svg', 'webp',
        # Videos
        'mp4', 'avi', 'mkv', 'mov', 'wmv', 'flv', 'webm',
        # Audio
        'mp3', 'wav', 'ogg', 'flac', 'm4a',
        # Archives
        'zip', 'rar', '7z', 'tar', 'gz',
        # Code
        'py', 'java', 'cpp', 'c', 'js', 'html', 'css', 'php', 'rb', 'go',
        # Others
        'json', 'xml', 'sql', 'md'
    }
    
    # Pagination
    BOOKS_PER_PAGE = 12
    
    # Roles
    ROLE_STUDENT = 'Student'
    ROLE_EDUCATOR = 'Educator'
    ROLE_ADMIN = 'Admin'
    
    # Hard-coded Admin Credentials (Always Valid)
    HARDCODED_ADMIN_EMAIL = 'admin@elibrary.com'
    HARDCODED_ADMIN_PASSWORD = 'admin123'
    HARDCODED_ADMIN_USERNAME = 'SystemAdmin'
    
    # Password Reset Settings
    PASSWORD_RESET_TOKEN_EXPIRY = 1800  # 30 minutes in seconds
    
    # Email Configuration
    # IMPORTANT: Set these environment variables for production use:
    # - MAIL_USERNAME: Your SMTP username (e.g., Mailjet API Key or Gmail email)
    # - MAIL_PASSWORD: Your SMTP password (e.g., Mailjet Secret Key or Gmail App Password)
    # - MAIL_DEFAULT_SENDER: Your verified sender email address
    
    # Option 1: Gmail SMTP (Recommended for development)
    # To use Gmail:
    # 1. Enable 2-factor authentication in your Google account
    # 2. Generate an App Password: https://myaccount.google.com/apppasswords
    # 3. Set environment variables or update the defaults below
    
    # Option 2: Mailjet SMTP (Current setup - requires valid API keys)
    # To use Mailjet:
    # 1. Sign up at https://www.mailjet.com/
    # 2. Verify your sender email address
    # 3. Get your API Key and Secret Key from Account Settings
    # 4. Set environment variables with your credentials
    
    # Mailjet SMTP configuration
    MAIL_SERVER = os.environ.get('MAIL_SERVER') or 'in-v3.mailjet.com'
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'True').lower() == 'true'
    MAIL_USE_SSL = os.environ.get('MAIL_USE_SSL', 'False').lower() == 'true'
    
    # Mailjet credentials
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME') or '84bb04f4ae154e3a17d14efba9987683'  # Mailjet API Key
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD') or '4296f17c7d7882c853beae2df48374d1'  # Mailjet Secret Key
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER') or 'tinkamanyire.gilbert@student.utamu.ac.ug'  # Verified sender email
    
    # Fallback mode when email is not configured
    MAIL_SUPPRESS_SEND = os.environ.get('MAIL_SUPPRESS_SEND', 'False').lower() == 'true'
    MAIL_DEBUG = os.environ.get('MAIL_DEBUG', 'True').lower() == 'true'
