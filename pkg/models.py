from sqlalchemy import CheckConstraint, FetchedValue, Index, UniqueConstraint, text
from sqlalchemy.dialects.mysql import DECIMAL, TINYINT

from .extensions import db


class State(db.Model):
    __tablename__ = "states"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)

    lgas = db.relationship("Lga", back_populates="state")


class Lga(db.Model):
    __tablename__ = "lgas"

    id = db.Column(db.Integer, primary_key=True)
    state_id = db.Column(db.Integer, db.ForeignKey("states.id"), nullable=False)
    name = db.Column(db.String(50), nullable=False)

    state = db.relationship("State", back_populates="lgas")
    washer_profiles = db.relationship("WasherProfile", back_populates="lga")
    bookings = db.relationship("Booking", back_populates="lga")


class User(db.Model):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
    )

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(
        db.Enum("customer", "washer", "admin", name="user_role"),
        nullable=False,
        server_default=text("'customer'"),
    )
    is_active = db.Column(
        db.Boolean, nullable=False, server_default=text("1")
    )
    created_at = db.Column(
        db.DateTime, nullable=False, server_default=db.func.current_timestamp()
    )

    washer_profile = db.relationship(
        "WasherProfile", back_populates="user", uselist=False
    )
    vehicles = db.relationship("Vehicle", back_populates="user")
    bookings = db.relationship(
        "Booking",
        back_populates="customer",
        foreign_keys="Booking.customer_id",
    )


class WasherProfile(db.Model):
    __tablename__ = "washer_profiles"
    __table_args__ = (
        UniqueConstraint("user_id", name="uq_washer_profiles_user"),
        CheckConstraint("payout_recovery_balance >= 0"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    lga_id = db.Column(db.Integer, db.ForeignKey("lgas.id"), nullable=True)
    approval_status = db.Column(
        db.Enum("pending", "approved", "suspended", name="approval_status"),
        nullable=False,
        server_default=text("'pending'"),
    )
    is_available = db.Column(
        db.Boolean, nullable=False, server_default=text("1")
    )
    paystack_recipient_code = db.Column(db.String(100), nullable=True)
    payout_bank_name = db.Column(db.String(100), nullable=True)
    payout_account_name = db.Column(db.String(100), nullable=True)
    payout_account_last4 = db.Column(db.String(4), nullable=True)
    payout_recovery_balance = db.Column(
        DECIMAL(10, 2), nullable=False, server_default=text("0")
    )
    created_at = db.Column(
        db.DateTime, nullable=False, server_default=db.func.current_timestamp()
    )

    user = db.relationship("User", back_populates="washer_profile")
    lga = db.relationship("Lga", back_populates="washer_profiles")
    bookings = db.relationship("Booking", back_populates="washer")


class Vehicle(db.Model):
    __tablename__ = "vehicles"
    __table_args__ = (
        UniqueConstraint(
            "user_id", "plate_number", name="uq_vehicles_user_plate"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    make = db.Column(db.String(50), nullable=False)
    model = db.Column(db.String(50), nullable=False)
    year = db.Column(db.SmallInteger, nullable=True)
    plate_number = db.Column(db.String(20), nullable=False)
    image_path = db.Column(db.String(255), nullable=True)
    created_at = db.Column(
        db.DateTime, nullable=False, server_default=db.func.current_timestamp()
    )

    user = db.relationship("User", back_populates="vehicles")
    bookings = db.relationship("Booking", back_populates="vehicle")


class Service(db.Model):
    __tablename__ = "services"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(DECIMAL(10, 2), nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    is_active = db.Column(
        db.Boolean, nullable=False, server_default=text("1")
    )
    created_at = db.Column(
        db.DateTime, nullable=False, server_default=db.func.current_timestamp()
    )

    bookings = db.relationship("Booking", back_populates="service")


class Booking(db.Model):
    __tablename__ = "bookings"
    __table_args__ = (
        Index("idx_bookings_customer", "customer_id"),
        Index("idx_bookings_washer_time", "washer_id", "scheduled_at"),
    )

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )
    vehicle_id = db.Column(
        db.Integer, db.ForeignKey("vehicles.id"), nullable=False
    )
    service_id = db.Column(
        db.Integer, db.ForeignKey("services.id"), nullable=False
    )
    washer_id = db.Column(
        db.Integer, db.ForeignKey("washer_profiles.id"), nullable=True
    )
    lga_id = db.Column(db.Integer, db.ForeignKey("lgas.id"), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    scheduled_at = db.Column(db.DateTime, nullable=False)
    arrived_at = db.Column(db.DateTime, nullable=True)
    price = db.Column(DECIMAL(10, 2), nullable=False)
    status = db.Column(
        db.Enum(
            "pending",
            "assigned",
            "accepted",
            "arrived",
            "in_progress",
            "completed",
            "cancelled",
            name="booking_status",
        ),
        nullable=False,
        server_default=text("'pending'"),
    )
    notes = db.Column(db.String(500), nullable=True)
    created_at = db.Column(
        db.DateTime, nullable=False, server_default=db.func.current_timestamp()
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp(),
        server_onupdate=FetchedValue(),
    )

    customer = db.relationship(
        "User", back_populates="bookings", foreign_keys=[customer_id]
    )
    vehicle = db.relationship("Vehicle", back_populates="bookings")
    service = db.relationship("Service", back_populates="bookings")
    washer = db.relationship("WasherProfile", back_populates="bookings")
    lga = db.relationship("Lga", back_populates="bookings")
    payments = db.relationship("Payment", back_populates="booking")
    settlement = db.relationship(
        "BookingSettlement", back_populates="booking", uselist=False
    )
    payouts = db.relationship("Payout", back_populates="booking")
    refunds = db.relationship("Refund", back_populates="booking")
    review = db.relationship("Review", back_populates="booking", uselist=False)


class Payment(db.Model):
    __tablename__ = "payments"
    __table_args__ = (
        UniqueConstraint("reference", name="uq_payments_reference"),
        UniqueConstraint(
            "paystack_transaction_id",
            name="uq_payments_paystack_transaction",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(
        db.Integer, db.ForeignKey("bookings.id"), nullable=False
    )
    reference = db.Column(db.String(100), nullable=False)
    amount = db.Column(DECIMAL(10, 2), nullable=False)
    currency = db.Column(db.CHAR(3), nullable=False, server_default=text("'NGN'"))
    status = db.Column(
        db.Enum(
            "pending",
            "success",
            "failed",
            "abandoned",
            "refunded",
            name="payment_status",
        ),
        nullable=False,
        server_default=text("'pending'"),
    )
    channel = db.Column(db.String(30), nullable=True)
    paystack_transaction_id = db.Column(db.String(50), nullable=True)
    authorization_url = db.Column(db.String(500), nullable=True)
    last_error = db.Column(db.String(255), nullable=True)
    created_at = db.Column(
        db.DateTime, nullable=False, server_default=db.func.current_timestamp()
    )
    paid_at = db.Column(db.DateTime, nullable=True)

    booking = db.relationship("Booking", back_populates="payments")
    settlement = db.relationship(
        "BookingSettlement", back_populates="payment", uselist=False
    )


class BookingSettlement(db.Model):
    __tablename__ = "booking_settlements"
    __table_args__ = (
        UniqueConstraint("booking_id", name="uq_settlements_booking"),
        UniqueConstraint("payment_id", name="uq_settlements_payment"),
        CheckConstraint("commission_percent BETWEEN 0 AND 100"),
        CheckConstraint("gross_amount >= 0"),
        CheckConstraint("commission_amount >= 0"),
        CheckConstraint("washer_earnings >= 0"),
        CheckConstraint("refunded_amount >= 0"),
        CheckConstraint("washer_earnings_reversed_amount >= 0"),
        CheckConstraint("commission_reversed_amount >= 0"),
    )

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(
        db.Integer, db.ForeignKey("bookings.id"), nullable=False
    )
    payment_id = db.Column(
        db.Integer, db.ForeignKey("payments.id"), nullable=False
    )
    gross_amount = db.Column(DECIMAL(10, 2), nullable=False)
    commission_percent = db.Column(DECIMAL(5, 2), nullable=False)
    commission_amount = db.Column(DECIMAL(10, 2), nullable=False)
    washer_earnings = db.Column(DECIMAL(10, 2), nullable=False)
    callout_fee_paid = db.Column(
        DECIMAL(10, 2), nullable=False, server_default=text("0")
    )
    refunded_amount = db.Column(
        DECIMAL(10, 2), nullable=False, server_default=text("0")
    )
    washer_earnings_reversed_amount = db.Column(
        DECIMAL(10, 2), nullable=False, server_default=text("0")
    )
    commission_reversed_amount = db.Column(
        DECIMAL(10, 2), nullable=False, server_default=text("0")
    )
    created_at = db.Column(
        db.DateTime, nullable=False, server_default=db.func.current_timestamp()
    )

    booking = db.relationship("Booking", back_populates="settlement")
    payment = db.relationship("Payment", back_populates="settlement")
    commission_entries = db.relationship(
        "CommissionEntry", back_populates="settlement"
    )
    payouts = db.relationship("Payout", back_populates="settlement")


class CommissionEntry(db.Model):
    __tablename__ = "commission_entries"
    __table_args__ = (
        UniqueConstraint("event_key", name="uq_commission_event_key"),
        CheckConstraint("amount >= 0"),
    )

    id = db.Column(db.Integer, primary_key=True)
    settlement_id = db.Column(
        db.Integer, db.ForeignKey("booking_settlements.id"), nullable=False
    )
    event_key = db.Column(db.String(120), nullable=False)
    entry_type = db.Column(
        db.Enum("earned", "reversed", name="commission_entry_type"),
        nullable=False,
    )
    amount = db.Column(DECIMAL(10, 2), nullable=False)
    created_at = db.Column(
        db.DateTime, nullable=False, server_default=db.func.current_timestamp()
    )

    settlement = db.relationship(
        "BookingSettlement", back_populates="commission_entries"
    )


class Payout(db.Model):
    __tablename__ = "payouts"
    __table_args__ = (
        UniqueConstraint("booking_id", name="uq_payouts_booking"),
        CheckConstraint("amount >= 0"),
        CheckConstraint("gross_earnings >= 0"),
        CheckConstraint("recovery_offset >= 0"),
        CheckConstraint("amount + recovery_offset <= gross_earnings"),
    )

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(
        db.Integer, db.ForeignKey("bookings.id"), nullable=False
    )
    settlement_id = db.Column(
        db.Integer, db.ForeignKey("booking_settlements.id"), nullable=False
    )
    recipient_code = db.Column(db.String(100), nullable=True)
    amount = db.Column(DECIMAL(10, 2), nullable=False)
    gross_earnings = db.Column(DECIMAL(10, 2), nullable=False)
    recovery_offset = db.Column(
        DECIMAL(10, 2), nullable=False, server_default=text("0")
    )
    currency = db.Column(db.CHAR(3), nullable=False, server_default=text("'NGN'"))
    status = db.Column(
        db.Enum(
            "queued",
            "processing",
            "paid",
            "blocked",
            "review",
            name="payout_status",
        ),
        nullable=False,
        server_default=text("'queued'"),
    )
    next_attempt_at = db.Column(db.DateTime, nullable=True)
    last_error = db.Column(db.String(255), nullable=True)
    created_at = db.Column(
        db.DateTime, nullable=False, server_default=db.func.current_timestamp()
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp(),
        server_onupdate=FetchedValue(),
    )
    paid_at = db.Column(db.DateTime, nullable=True)

    booking = db.relationship("Booking", back_populates="payouts")
    settlement = db.relationship("BookingSettlement", back_populates="payouts")
    attempts = db.relationship("PayoutAttempt", back_populates="payout")


class PayoutAttempt(db.Model):
    __tablename__ = "payout_attempts"
    __table_args__ = (
        UniqueConstraint("reference", name="uq_payout_attempts_reference"),
        UniqueConstraint(
            "paystack_transfer_id", name="uq_payout_attempts_transfer_id"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    payout_id = db.Column(
        db.Integer, db.ForeignKey("payouts.id"), nullable=False
    )
    reference = db.Column(db.String(100), nullable=False)
    amount = db.Column(DECIMAL(10, 2), nullable=False)
    status = db.Column(
        db.Enum(
            "initiating",
            "pending",
            "otp",
            "success",
            "failed",
            "reversed",
            "uncertain",
            name="payout_attempt_status",
        ),
        nullable=False,
        server_default=text("'initiating'"),
    )
    paystack_transfer_id = db.Column(db.String(50), nullable=True)
    transfer_code = db.Column(db.String(100), nullable=True)
    last_error = db.Column(db.String(255), nullable=True)
    created_at = db.Column(
        db.DateTime, nullable=False, server_default=db.func.current_timestamp()
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp(),
        server_onupdate=FetchedValue(),
    )

    payout = db.relationship("Payout", back_populates="attempts")


class Refund(db.Model):
    __tablename__ = "refunds"
    __table_args__ = (
        UniqueConstraint("reference", name="uq_refunds_reference"),
        UniqueConstraint(
            "idempotency_key", name="uq_refunds_idempotency_key"
        ),
        UniqueConstraint(
            "paystack_refund_id", name="uq_refunds_paystack_refund_id"
        ),
        CheckConstraint("amount > 0"),
    )

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(
        db.Integer, db.ForeignKey("bookings.id"), nullable=False
    )
    payment_id = db.Column(
        db.Integer, db.ForeignKey("payments.id"), nullable=False
    )
    reference = db.Column(db.String(100), nullable=False)
    idempotency_key = db.Column(db.String(120), nullable=True)
    amount = db.Column(DECIMAL(10, 2), nullable=False)
    reason = db.Column(db.String(255), nullable=False)
    status = db.Column(
        db.Enum(
            "pending",
            "queued",
            "success",
            "failed",
            "review",
            name="refund_status",
        ),
        nullable=False,
        server_default=text("'pending'"),
    )
    paystack_refund_id = db.Column(db.String(50), nullable=True)
    requested_by_user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True
    )
    reviewed_by_user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True
    )
    last_error = db.Column(db.String(255), nullable=True)
    next_attempt_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(
        db.DateTime, nullable=False, server_default=db.func.current_timestamp()
    )
    processed_at = db.Column(db.DateTime, nullable=True)

    booking = db.relationship("Booking", back_populates="refunds")
    payment = db.relationship("Payment")


class PaystackWebhookEvent(db.Model):
    __tablename__ = "paystack_webhook_events"
    __table_args__ = (
        UniqueConstraint("payload_hash", name="uq_webhook_payload_hash"),
    )

    id = db.Column(db.Integer, primary_key=True)
    payload_hash = db.Column(db.String(64), nullable=False)
    event_name = db.Column(db.String(80), nullable=False)
    reference = db.Column(db.String(100), nullable=True)
    received_at = db.Column(
        db.DateTime, nullable=False, server_default=db.func.current_timestamp()
    )


class Review(db.Model):
    __tablename__ = "reviews"
    __table_args__ = (
        UniqueConstraint("booking_id", name="uq_reviews_booking"),
        CheckConstraint("rating BETWEEN 1 AND 5", name="chk_reviews_rating"),
    )

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(
        db.Integer, db.ForeignKey("bookings.id"), nullable=False
    )
    rating = db.Column(TINYINT, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime, nullable=False, server_default=db.func.current_timestamp()
    )

    booking = db.relationship("Booking", back_populates="review")
