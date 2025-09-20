from app import db
from werkzeug.security import generate_password_hash, check_password_hash

class CustomUser(db.Model):
    __tablename__ = 'custom_user'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)  # ✅ allow NULL
    password_hash = db.Column(db.String(128), nullable=False)

    def __init__(self, username, password, email=None):
        self.username = username
        self.email = email
        # ✅ accept both plain and pre-hashed passwords
        if password.startswith("scrypt:") or password.startswith("pbkdf2:"):
            self.password_hash = password
        else:
            self.set_password(password)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
