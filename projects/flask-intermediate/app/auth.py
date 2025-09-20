import jwt
from datetime import datetime, timezone, timedelta
from flask import current_app
from app.models import CustomUser

SECRET = "change-me"   # keep it simple for the exercise

def generate_token(username: str) -> str:
    payload = {
        "sub": str(username),  # 🔑 always string
        "exp": datetime.now(timezone.utc) + timedelta(hours=1)
    }
    return jwt.encode(payload, SECRET, algorithm="HS256")


def verify_token(token: str) -> str | None:
    try:
        payload = jwt.decode(token, SECRET, algorithms=["HS256"])
        return payload.get("sub")
    except Exception:
        return None
