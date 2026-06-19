from flask import Flask
from config import Config
from printshop.models import db, User
from flask_login import LoginManager

login_manager = LoginManager()
login_manager.login_view = 'auth.login'


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    from printshop.blueprints.auth import auth_bp
    from printshop.blueprints.dashboard import dashboard_bp
    from printshop.blueprints.jobs import jobs_bp
    from printshop.blueprints.customers import customers_bp
    from printshop.blueprints.payments import payments_bp
    from printshop.blueprints.analytics import analytics_bp
    from printshop.blueprints.stats import stats_bp
    from printshop.blueprints.exports import exports_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(jobs_bp)
    app.register_blueprint(customers_bp)
    app.register_blueprint(payments_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(stats_bp)
    app.register_blueprint(exports_bp)

    with app.app_context():
        db.create_all()

    return app


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
