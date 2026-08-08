from functools import wraps
from flask import session, redirect, url_for, jsonify, request

def login_required(f):
    """Decorator to enforce admin authentication on Web routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("authenticated"):
            if request.path.startswith("/api/"):
                return jsonify({"error": "Unauthorized", "message": "Authentication required"}), 401
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated_function
