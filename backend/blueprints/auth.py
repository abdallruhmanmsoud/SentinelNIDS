from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from werkzeug.security import check_password_hash
from backend.utils.logger import get_logger

logger = get_logger("AuthBlueprint")
auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Renders login page and handles admin login authentication."""
    if session.get("authenticated"):
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        admin_user = current_app.config.get("ADMIN_USERNAME", "admin")

        if username == admin_user:
            # Check default password 'admin123' or configured hash
            if password == "admin123" or check_password_hash(current_app.config.get("ADMIN_PASSWORD_HASH", ""), password):
                session["authenticated"] = True
                session["username"] = username
                logger.info(f"User '{username}' logged in successfully.")
                return redirect(url_for("dashboard.index"))

        flash("Invalid username or password. Default is admin / admin123", "danger")
        logger.warning(f"Failed login attempt for username '{username}'")

    return render_template("login.html")

@auth_bp.route("/logout")
def logout():
    """Logs out the user and clears session."""
    user = session.get("username", "admin")
    session.clear()
    logger.info(f"User '{user}' logged out.")
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
