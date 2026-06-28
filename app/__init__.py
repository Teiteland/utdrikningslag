import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from werkzeug.middleware.proxy_fix import ProxyFix

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app():
    app = Flask(__name__)
    app.config.from_object('config.Config')
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)

    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Du ma logge inn for a fa tilgang.'
    csrf.init_app(app)

    from app.routes.auth import auth as auth_bp
    from app.routes.main import main as main_bp
    from app.routes.admin import admin as admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)

    with app.app_context():
        from app.models import User
        db.create_all()

        # Migrate existing usernames to lowercase
        for user in User.query.all():
            if user.username != user.username.lower():
                user.username = user.username.lower()
        db.session.commit()

        if not User.query.filter_by(is_admin=True).first():
            from werkzeug.security import generate_password_hash
            pw = os.environ.get('ADMIN_PASSWORD', 'admin')
            if pw == 'admin':
                print('ADVARSEL: Standard admin-passord i bruk. Sett ADMIN_PASSWORD env-var.')
            admin = User(
                username='admin',
                password_hash=generate_password_hash(pw),
                approved=True,
                is_admin=True,
            )
            db.session.add(admin)
            db.session.commit()
            print(f'Admin-bruker opprettet (brukernavn: admin)')

    return app
