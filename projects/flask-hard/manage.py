import click
import pytest
import os
from app import create_app
from app import views
from app import log_processor
from flask import Flask

config_name = os.getenv("FLASK_CONFIG", "default")
app = create_app(config_name)


@app.cli.command("run")
def run():
    """Run the Flask application."""
    app.run()


@app.cli.command("test")
@click.argument("path", default="tests")
def test(path):
    """Run the tests."""
    result = pytest.main(["-v", path])
    exit(result)

app = Flask(__name__)

# initialize your routes here from views
# e.g., app.register_blueprint(some_blueprint)

if __name__ == "__main__":
    app.run(debug=True)


