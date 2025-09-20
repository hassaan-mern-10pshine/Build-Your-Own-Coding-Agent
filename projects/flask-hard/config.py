import os

FLASK_CONFIG = os.environ.get("FLASK_CONFIG", "default")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "you-will-never-guess"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"   # ✅ default fallback
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(Config):
    DEBUG = True
    CRITICAL = 10
    WARNING = 30
    INFO = 60


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"   # ✅ testing DB
    CRITICAL = 5
    WARNING = 10
    INFO = 15


class ProductionConfig(Config):
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///prod.db")
    CRITICAL = 60
    WARNING = 180
    INFO = 300


config = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
