# E-Library System

A modern, full-featured digital library management system built with Flask, designed to bridge the educational gap in low-income schools.

## 📁 Project Structure

```
eLibrary/
│
├── app.py                  # Main application entry point (binds all modules)
├── config.py               # Application configuration settings
├── extensions.py           # Flask extensions (SQLAlchemy, LoginManager)
├── models.py               # Database models (User, Book)
├── decorators.py           # Custom decorators (admin_required, role_required)
│
├── routes/                 # Application routes (Blueprints)
│   ├── auth.py            # Authentication routes (login, register, logout)
│   ├── main.py            # Public routes (home, library)
│   └── admin.py           # Admin routes (dashboard, upload, delete)
│
├── utils/                  # Utility functions
│   ├── __init__.py        # Package initialization
│   ├── file_utils.py      # File upload/validation/deletion
│   ├── validators.py      # Input validation functions
│   └── db_utils.py        # Database initialization utilities
│
├── templates/              # HTML templates (Jinja2)
│   ├── base.html          # Base template with navbar/footer
│   ├── index.html         # Home page
│   ├── library.html       # Book browsing page
│   ├── login.html         # Login page
│   ├── register.html      # Registration page
│   ├── dashboard.html     # Admin dashboard
│   ├── 404.html           # 404 error page
│   └── 500.html           # 500 error page
│
├── static/                 # Static files
│   ├── css/
│   │   └── style.css      # Premium dark theme with glassmorphism
│   ├── js/                # JavaScript files (if needed)
│   ├── images/            # Static images
│   └── uploads/           # Uploaded book files
│
├── instance/               # Instance-specific files (database)
│   └── elibrary.db        # SQLite database (auto-generated)
│
├── venv/                   # Virtual environment
└── requirements.txt        # Python dependencies
```

## 🎯 Features

### User Features
- **User Authentication**: Secure registration and login system
- **Password Reset**: Email-based password recovery system
- **Book Browsing**: Browse digital library with category filters
- **Advanced Search**: Search books by title or author
- **Download Books**: Download educational materials in various formats

### Admin Features
- **Book Management**: Upload, view, and delete books
- **User Roles**: Admin, Teacher, and Student roles
- **Dashboard**: Comprehensive admin panel for content management

### Technical Features
- **Modular Architecture**: Separated concerns (routes, utilities, validators)
- **Input Validation**: Robust validation for all user inputs
- **File Security**: Secure file uploads with type validation
- **Premium UI**: Dark theme with glassmorphism effects
- **Responsive Design**: Mobile-friendly interface
- **Error Handling**: Custom 404 and 500 error pages

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Navigate to project directory**:
   ```bash
   cd c:\Users\gilbe\eLibrary
   ```

2. **Activate virtual environment**:
   ```bash
   .\venv\Scripts\activate
   ```

3. **Install dependencies** (if not already installed):
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Email (Optional but Recommended)**:
   
   For password reset functionality, you need to configure email settings:
   
   ```bash
   # Run the interactive setup wizard
   python setup_email.py
   ```
   
   Or manually set environment variables (PowerShell):
   ```powershell
   # For Gmail (Recommended)
   $env:MAIL_SERVER = "smtp.gmail.com"
   $env:MAIL_PORT = "587"
   $env:MAIL_USE_TLS = "True"
   $env:MAIL_USERNAME = "your-email@gmail.com"
   $env:MAIL_PASSWORD = "your-app-password"
   $env:MAIL_DEFAULT_SENDER = "your-email@gmail.com"
   ```
   
   See [EMAIL_SETUP_GUIDE.md](EMAIL_SETUP_GUIDE.md) for detailed instructions.

5. **Run the application**:
   ```bash
   python app.py
   ```

6. **Access the application**:
   Open your browser and navigate to: `http://127.0.0.1:5000`

### Default Admin Account
- **Email**: admin@elibrary.com
- **Password**: admin123

(Change these credentials immediately after first login)

## 🛠️ Technology Stack

- **Backend**: Python Flask
- **Database**: SQLite (SQLAlchemy ORM)
- **Authentication**: Flask-Login
- **Email**: Flask-Mail (SMTP)
- **Frontend**: HTML5, CSS3 (Custom)
- **Icons**: Font Awesome
- **Fonts**: Google Fonts (Inter, Playfair Display)

## 📚 Module Descriptions

### Core Modules

**app.py**
- Application factory function
- Binds all modules together
- Registers blueprints
- Configures error handlers

**config.py**
- Application settings
- Upload configurations
- Database URI

**extensions.py**
- Flask-SQLAlchemy instance
- Flask-Login manager

**models.py**
- User model (authentication)
- Book model (library content)

**decorators.py**
- `@admin_required`: Restricts access to admins
- `@role_required`: Flexible role-based access control

### Route Modules (Blueprints)

**routes/auth.py**
- User registration with validation
- User login/logout
- Session management

**routes/main.py**
- Home page with recent books
- Library catalog with search and filters
- Public-facing content

**routes/admin.py**
- Admin dashboard
- Book upload with validation
- Book deletion

### Utility Modules

**utils/file_utils.py**
- File type validation
- Unique filename generation
- Secure file upload/deletion

**utils/validators.py**
- Email format validation
- Password strength checking
- Username validation
- Book data validation

**utils/db_utils.py**
- Database initialization
- Default admin account creation

## 🎨 UI/UX Features

- **Dark Theme**: Modern dark color scheme with vibrant gradients
- **Glassmorphism**: Translucent card effects with blur
- **Smooth Animations**: Hover effects and transitions
- **Responsive**: Works on desktop, tablet, and mobile
- **Accessible**: Semantic HTML and proper contrast ratios

## 📝 License

This project is developed as part of a diploma project at Uganda Technology and Management University.

## 👨‍💻 Developer

**Tinkamanyire Gilbert**
- Institution: Uganda Technology and Management University
- School: School of Computing and Engineering
- Project: Bridging the Educational Gap Through an E-Library System

---

**Note**: This is a development server configuration. For production deployment, use a production WSGI server like Gunicorn and update the SECRET_KEY configuration.
