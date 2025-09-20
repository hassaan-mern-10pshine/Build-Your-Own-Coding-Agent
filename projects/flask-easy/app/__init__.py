import os
import click
from flask import Flask
from flask.cli import with_appcontext
from flask_sqlalchemy import SQLAlchemy
from config import config

db = SQLAlchemy()


def create_app(config_name='default'):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config[config_name])
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)

    # register blueprints
    from app.views import events_blueprint, logs_blueprint
    app.register_blueprint(events_blueprint, url_prefix="/events")
    app.register_blueprint(logs_blueprint, url_prefix="/logs")

    app.cli.add_command(init_db_command)
    return app


def init_db():
    db.drop_all()
    db.create_all()


@click.command("init-db")
@with_appcontext
def init_db_command():
    init_db()
    click.echo("Initialized the database.")
