from functools import wraps

from flask import Blueprint, flash, redirect, session, url_for

bp = Blueprint("auth", __name__)


def require_role(role):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if "user_id" not in session:
                flash("Please log in to continue.", "error")
                return redirect(url_for("auth.login"))

            if session.get("role") != role:
                flash("You do not have permission to view that page.", "error")
                dashboard = {
                    "customer": "customer.dashboard",
                    "washer": "washer.dashboard",
                    "admin": "admin.dashboard",
                }.get(session.get("role"), "auth.login")
                return redirect(url_for(dashboard))

            return view(*args, **kwargs)

        return wrapped

    return decorator


from . import routes
