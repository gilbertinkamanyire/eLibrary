"""
E-Library Application - Main Entry Point
Enhanced version with department-based organization, educator approval system,
and comprehensive analytics.
"""
from flask import Flask, render_template
from core.extensions import db, login_manager, mail
from core.models import User
from config.config import Config
from utils.db_utils import init_database
import os

def create_app(config_class=Config):
    """Application factory function."""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize Extensions
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register ALL Blueprints
    from routes.main import main_bp
    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.educator import educator_bp
    from routes.departments import dept_bp
    from routes.profile import profile_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(educator_bp)
    app.register_blueprint(dept_bp)
    app.register_blueprint(profile_bp)
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return render_template('404.html'), 404
    
    @app.errorhandler(500)
    def server_error(e):
        return render_template('500.html'), 500

    # Initialize database and create upload folder
    init_database(app)
    
    with app.app_context():
        upload_path = os.path.join(app.root_path, app.config['UPLOAD_FOLDER'])
        os.makedirs(upload_path, exist_ok=True)

    return app

if __name__ == '__main__':
    app = create_app()
    print("\n" + "="*60)
    print("E-Library System - Enhanced Edition")
    print("="*60)
    print("New Features:")
    print("  - Department-based content organization")
    print("  - Educator approval system")
    print("  - Comprehensive analytics and statistics")
    print("  - Profile management (change username/password)")
    print("  - All file types supported")
    print("\nAccess the application at: http://127.0.0.1:5000")
    print("="*60 + "\n")
    app.run(debug=True, host='127.0.0.1', port=5000)
