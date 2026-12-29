import hashlib
import hmac
import logging
import re
import smtplib
import ssl
from email.message import EmailMessage
from urllib.parse import urljoin

from flask import (
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db
from ..models import User, WasherProfile
from . import bp

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128
PASSWORD_RESET_MAX_AGE = 30 * 60
logger = logging.getLogger(__name__)


def _logged_in_dashboard():
    if "user_id" not in session:
        return None

    return {
        "customer": "customer.dashboard",
        "washer": "washer.dashboard",
        "admin": "admin.dashboard",
    }.get(session.get("role"))


def valid_email(email):
    return len(email) <= 150 and EMAIL_PATTERN.fullmatch(email) is not None


def _password_reset_serializer():
    return URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"],
        salt="wash2go-password-reset",
    )


def _password_reset_token(user):
    return _password_reset_serializer().dumps(
        {
            "user_id": user.id,
            "password_hash_signature": _password_hash_signature(
                user.password_hash
            ),
        }
    )


def _password_hash_signature(password_hash):
    secret_key = current_app.config["SECRET_KEY"].encode("utf-8")
    return hmac.new(
        secret_key,
        password_hash.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def _password_reset_email_is_configured():
    return bool(
        current_app.config.get("SMTP_HOST")
        and current_app.config.get("SMTP_FROM")
        and current_app.config.get("PUBLIC_BASE_URL")
        and (
            not current_app.config.get("SMTP_USERNAME")
            or current_app.config.get("SMTP_PASSWORD")
        )
    )


def _send_password_reset_email(user, reset_url):
    host = current_app.config.get("SMTP_HOST")
    sender = current_app.config.get("SMTP_FROM")
    if not _password_reset_email_is_configured():
        raise RuntimeError(
            "SMTP_HOST, SMTP_FROM, PUBLIC_BASE_URL and SMTP credentials must be configured."
        )

    message = EmailMessage()
    message["Subject"] = "Reset your Wash2Go password"
    message["From"] = sender
    message["To"] = user.email
    message.set_content(
        "We received a request to reset your Wash2Go password.\n\n"
        f"Use this link within 30 minutes to choose a new password:\n{reset_url}\n\n"
        "If you did not request a password reset, you can ignore this email."
    )

    with smtplib.SMTP(host, current_app.config["SMTP_PORT"], timeout=15) as smtp:
        smtp.ehlo()
        if current_app.config.get("SMTP_USE_TLS", True):
            smtp.starttls(context=ssl.create_default_context())
            smtp.ehlo()
        username = current_app.config.get("SMTP_USERNAME")
        password = current_app.config.get("SMTP_PASSWORD")
        if username:
            if not password:
                raise RuntimeError("SMTP_PASSWORD is required when SMTP_USERNAME is set.")
            smtp.login(username, password)
        smtp.send_message(message)


@bp.route("/register", methods=["GET", "POST"])
def register():
    dashboard = _logged_in_dashboard()
    if dashboard is not None:
        return redirect(url_for(dashboard))

    form_data = {"full_name": "", "email": "", "role": "customer"}

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        password_confirmation = request.form.get("confirm_password", "")
        role = request.form.get("role", "")
        form_data = {"full_name": full_name, "email": email, "role": role}
        errors = []

        if not full_name or len(full_name) > 100:
            errors.append("Enter your full name (up to 100 characters).")
        if not valid_email(email):
            errors.append("Enter a valid email address.")
        if role not in {"customer", "washer"}:
            errors.append("Choose either Customer or Washer.")
        if len(password) < MIN_PASSWORD_LENGTH:
            errors.append("Password must be at least 8 characters.")
        elif len(password) > MAX_PASSWORD_LENGTH:
            errors.append("Password must be no more than 128 characters.")
        if password != password_confirmation:
            errors.append("The passwords do not match.")

        if not errors:
            existing_user = db.session.scalar(
                select(User).where(func.lower(User.email) == email)
            )
            if existing_user is not None:
                errors.append("An account with that email already exists.")

        if not errors:
            user = User(
                full_name=full_name,
                email=email,
                password_hash=generate_password_hash(password),
                role=role,
                is_active=True,
            )
            if role == "washer":
                user.washer_profile = WasherProfile(approval_status="pending")

            db.session.add(user)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                duplicate = db.session.scalar(
                    select(User.id).where(func.lower(User.email) == email)
                )
                if duplicate is None:
                    raise
                errors.append("An account with that email already exists.")
            else:
                if role == "washer":
                    flash(
                        "Your washer account is registered and is waiting for admin approval. You can log in after approval.",
                        "success",
                    )
                else:
                    flash("Your account is ready. Log in to continue.", "success")
                return redirect(url_for("auth.login"))

        for error in errors:
            flash(error, "error")

    return render_template("auth/register.html", form_data=form_data)


@bp.route("/forgot-password", methods=["GET", "POST"])
def request_password_reset():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        if not valid_email(email):
            flash("Enter a valid email address.", "error")
            return render_template("auth/forgot_password.html", email=email)

        if not _password_reset_email_is_configured():
            logger.error("Password reset email settings are not configured.")
            flash(
                "Password reset email is not configured yet. Please contact support.",
                "error",
            )
            return render_template("auth/forgot_password.html", email=email)

        user = db.session.scalar(
            select(User).where(
                func.lower(User.email) == email,
                User.is_active.is_(True),
            )
        )
        if user is not None:
            try:
                base_url = current_app.config.get("PUBLIC_BASE_URL")
                reset_path = url_for(
                    "auth.reset_password",
                    token=_password_reset_token(user),
                )
                reset_url = urljoin(
                    base_url.rstrip("/") + "/",
                    reset_path.lstrip("/"),
                )
                _send_password_reset_email(user, reset_url)
            except (OSError, RuntimeError, smtplib.SMTPException):
                logger.exception("Could not send a password reset email.")
                flash(
                    "We could not send a reset email right now. Please try again later.",
                    "error",
                )
                return render_template("auth/forgot_password.html", email=email)

        flash(
            "If an active account uses that email, a password reset link has been sent.",
            "success",
        )
        return redirect(url_for("auth.login"))

    return render_template("auth/forgot_password.html", email="")


@bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    try:
        payload = _password_reset_serializer().loads(
            token,
            max_age=PASSWORD_RESET_MAX_AGE,
        )
    except SignatureExpired:
        flash("That password reset link has expired. Request a new one.", "error")
        return redirect(url_for("auth.request_password_reset"))
    except BadSignature:
        flash("That password reset link is invalid. Request a new one.", "error")
        return redirect(url_for("auth.request_password_reset"))

    if not isinstance(payload, dict):
        flash("That password reset link is invalid. Request a new one.", "error")
        return redirect(url_for("auth.request_password_reset"))

    user_id = payload.get("user_id")
    password_hash_signature = payload.get("password_hash_signature")
    if not isinstance(user_id, int) or not isinstance(password_hash_signature, str):
        flash("That password reset link is invalid. Request a new one.", "error")
        return redirect(url_for("auth.request_password_reset"))

    user = db.session.get(User, user_id)
    if (
        user is None
        or not user.is_active
        or not hmac.compare_digest(
            password_hash_signature,
            _password_hash_signature(user.password_hash),
        )
    ):
        flash("That password reset link is no longer valid. Request a new one.", "error")
        return redirect(url_for("auth.request_password_reset"))

    if request.method == "POST":
        password = request.form.get("password", "")
        password_confirmation = request.form.get("confirm_password", "")
        if len(password) < MIN_PASSWORD_LENGTH:
            flash("Password must be at least 8 characters.", "error")
        elif len(password) > MAX_PASSWORD_LENGTH:
            flash("Password must be no more than 128 characters.", "error")
        elif password != password_confirmation:
            flash("The passwords do not match.", "error")
        else:
            user.password_hash = generate_password_hash(password)
            db.session.commit()
            flash("Your password has been reset. You can now log in.", "success")
            return redirect(url_for("auth.login"))

    return render_template("auth/reset_password.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    dashboard = _logged_in_dashboard()
    if dashboard is not None:
        return redirect(url_for(dashboard))

    email = ""

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = db.session.scalar(
            select(User).where(func.lower(User.email) == email)
        )

        if user is None or not check_password_hash(user.password_hash, password):
            flash("Email or password is incorrect.", "error")
        elif not user.is_active:
            flash("This account is inactive. Contact an administrator for help.", "error")
        elif user.role == "washer" and (
            user.washer_profile is None
            or user.washer_profile.approval_status != "approved"
        ):
            if (
                user.washer_profile is not None
                and user.washer_profile.approval_status == "suspended"
            ):
                flash("This washer account is suspended. Contact an administrator.", "error")
            else:
                flash(
                    "Your washer account is awaiting admin approval before you can log in.",
                    "error",
                )
        else:
            csrf_session_token = session.get("csrf_token")
            session.clear()
            if csrf_session_token is not None:
                session["csrf_token"] = csrf_session_token
            session["user_id"] = user.id
            session["role"] = user.role
            session["user_name"] = user.full_name
            return redirect(
                url_for(
                    {
                        "customer": "customer.dashboard",
                        "washer": "washer.dashboard",
                        "admin": "admin.dashboard",
                    }[user.role]
                )
            )

    return render_template("auth/login.html", email=email)


@bp.post("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("main.home"))
