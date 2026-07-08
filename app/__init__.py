import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_jwt_extended import JWTManager
from flask_admin import Admin
from flask_mail import Mail
from app.config import config_by_name

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
jwt = JWTManager()
admin = Admin(name='ORAS Admin', url='/flask-admin')
mail = Mail()


def create_app(config_name=None):
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    jwt.init_app(app)
    mail.init_app(app)

    from app.models.user import User
    from app.models.department import Department
    from app.models.role import Role
    from app.models.request import Request
    from app.models.approval import Approval
    from app.models.attachment import Attachment
    from app.models.audit_log import AuditLog
    from app.models.workflow import Workflow
    from app.models.request_type import RequestType

    from app.routes.auth import auth_bp
    from app.routes.requests import requests_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.admin import admin_bp
    from app.routes.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(requests_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp, url_prefix='/api')

    from app.admin_views import init_admin_views
    init_admin_views(app)
    admin.init_app(app)

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(os.path.join(
                os.path.dirname(os.path.dirname(__file__)), 'logs', 'app.log'
            )),
        ]
    )

    @app.cli.command("seed")
    def seed_data():
        from app.seeds import run_seeds
        run_seeds()

    return app
