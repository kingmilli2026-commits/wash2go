from flask import Flask

from .config import Config
from .extensions import csrf, db


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config is not None:
        app.config.update(test_config)

    if not app.config["SECRET_KEY"]:
        raise RuntimeError(
            "SECRET_KEY is required. Set it in the project .env file."
        )

    db.init_app(app)
    csrf.init_app(app)

    from . import models
    from .admin import bp as admin_bp
    from .auth import bp as auth_bp
    from .customer import bp as customer_bp
    from .main import bp as main_bp
    from .washer import bp as washer_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(customer_bp, url_prefix="/customer")
    app.register_blueprint(washer_bp, url_prefix="/washer")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.cli.command("process-financial-retries")
    def process_financial_retries():
        from .finance import process_due_financial_retries

        payout_count, refund_count = process_due_financial_retries()
        print(
            f"Processed {payout_count} payout(s) and {refund_count} refund(s)."
        )

    return app
