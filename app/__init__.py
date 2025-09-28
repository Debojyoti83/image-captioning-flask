from flask import Flask
from config import Config
from app.models import db
from flask_login import LoginManager

# Initialize LoginManager
login_manager = LoginManager()
# The login_view tells Flask-Login which page to redirect to if a user tries to access a protected page
login_manager.login_view = 'main_bp.login' 

def create_app(config_class=Config):
    """
    Creates and configures an instance of the Flask application.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions with the app
    db.init_app(app)
    login_manager.init_app(app)

    # This function is used by Flask-Login to load a user from the DB
    from app.models import User
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Register blueprints here
    with app.app_context():
        from . import routes
        app.register_blueprint(routes.main_bp)

        # Create database tables if they don't exist
        db.create_all()

    return app