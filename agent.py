import sys
import os

# ------------------ Choose project ------------------
PROJECT = "flask-easy"   # Change to: "flask-easy", "flask-intermediate", or "flask-hard"

# Add the project's app folder to PYTHONPATH
project_path = os.path.join(os.path.dirname(__file__), "projects", PROJECT)
sys.path.insert(0, project_path)

# ------------------ Import Flask app ------------------
from app import create_app

# Create app based on project
app = create_app("default")

# ------------------ Simple Project Info ------------------
@app.route("/")
def home():
    return {
        "project": PROJECT,
        "status": "running", 
        "message": f"Hello from {PROJECT}!",
        "endpoints": get_project_endpoints()
    }

def get_project_endpoints():
    if PROJECT == "flask-easy":
        return [
            "POST /events - Create event",
            "GET /events - List events", 
            "POST /events/purchase - Buy tickets",
            "GET /logs - View logs",
            "GET /metrics - View metrics"
        ]
    elif PROJECT == "flask-intermediate":
        return [
            "POST /token/ - Login",
            "GET /list/ - List users (auth required)",
            "GET /users - List users (auth required)"
        ]
    elif PROJECT == "flask-hard":
        return [
            "POST /logs - Add log",
            "GET /logs - View logs", 
            "GET /metrics - View metrics"
        ]

if __name__ == "__main__":
    print(f"🚀 Starting {PROJECT}...")
    print(f"📋 Available endpoints for {PROJECT}:")
    for endpoint in get_project_endpoints():
        print(f"  - {endpoint}")
    app.run(host="0.0.0.0", port=5000, debug=True, threaded=True, use_reloader=False)