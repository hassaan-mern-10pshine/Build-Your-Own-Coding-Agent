from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from config import config

db = SQLAlchemy()
jwt = JWTManager()

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    db.init_app(app)
    jwt.init_app(app)

    with app.app_context():
        from app.views import auth_bp, user_bp
        app.register_blueprint(auth_bp)
        app.register_blueprint(user_bp, url_prefix='/users')
        db.create_all()
    return app