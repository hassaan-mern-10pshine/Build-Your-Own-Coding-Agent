# app/__init__.py
import os
import click
from flask import Flask
from flask.cli import with_appcontext
from flask_sqlalchemy import SQLAlchemy
from config import config
from app.views import logs_blueprint


def create_app(config_name=None):
    app = Flask(__name__)
    app.register_blueprint(logs_blueprint)
    return app

db = SQLAlchemy()

def create_app(config_name='default'):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config[config_name])
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)

    # Register blueprints
    from app.views import logs_blueprint
    # app/__init__.py
    app.register_blueprint(logs_blueprint)  # Remove url_prefix='/events'


    # Add shutdown hook to properly stop log processor
    @app.teardown_appcontext
    def shutdown_log_processor(exception=None):
        from app.log_processor import log_processor
        log_processor.shutdown()

    app.cli.add_command(init_db_command)
    return app

def init_db():
    db.drop_all()
    db.create_all()

@click.command('init-db')
@with_appcontext
def init_db_command():
    init_db()
    click.echo('Initialized the database.')