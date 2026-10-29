import hashlib
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from uuid import uuid4

from flask import current_app
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from .extensions import db
from .models import (
    Booking,
    BookingSettlement,
    CommissionEntry,
    Payment,
    PaystackWebhookEvent,
    Payout,
    PayoutAttempt,
    Refund,
    WasherProfile,
)
from .paystack import (
    PaystackError,
    get_balance,
    initiate_refund,
    initiate_transfer,
    verify_transaction,
    verify_transfer,
)

CENT = Decimal("0.01")
HUNDRED = Decimal("100")


def money(value):
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def amount_kobo(value):
    return int(money(value) * 100)


def configured_decimal(name, default, *, maximum=Decimal("100")):
    try:
        value = Decimal(str(current_app.config.get(name, default)))
    except InvalidOperation as error:
        raise RuntimeError(f"{name} must be a valid number.") from error
    if not value.is_finite() or value < 0 or value > maximum:
        raise RuntimeError(f"{name} must be between 0 and {maximum}.")
    return value


def _commission_snapshot(gross_amount):
    rate = configured_decimal("WASH2GO_COMMISSION_PERCENT", "15")
    commission = money(gross_amount * rate / HUNDRED)
    return rate, commission, money(gross_amount - commission)


def _callout_fee(gross_amount):
    percent = configured_decimal("WASH2GO_CALLOUT_PERCENT", "15")
    cap = configured_decimal(
        "WASH2GO_CALLOUT_CAP_NGN", "1000", maximum=Decimal("1000000")
    )
    return min(money(gross_amount * percent / HUNDRED), money(cap))


def create_payment_attempt(booking, customer):
    booking = db.session.scalar(
        select(Booking)
        .where(Booking.id == booking.id)
        .with_for_update()
    )
    if booking is None or booking.status != "pending":
        raise ValueError("Only an active pending booking can be paid.")
    if db.session.scalar(
        select(BookingSettlement.id).where(
            BookingSettlement.booking_id == booking.id
        )
    ):
        raise ValueError("This booking has already been paid.")
    existing = db.session.scalar(
        select(Payment)
        .where(
            Payment.booking_id == booking.id,
            Payment.status == "pending",
        )
        .order_by(Payment.id.desc())
    )
    if existing is not None:
        if existing.authorization_url:
            return existing
        raise PaystackError(
            "A previous payment attempt is still being initialized. Check again shortly.",
            code="initialization_uncertain",
        )

    reference = f"w2g-charge-{uuid4().hex}"
    payment = Payment(
        booking_id=booking.id,
        reference=reference,
        amount=money(booking.price),
        currency="NGN",
        status="pending",
    )
    db.session.add(payment)
    db.session.commit()
    try:
        from .paystack import initialize_transaction

        payment.authorization_url = initialize_transaction(
            email=customer.email,
            amount_kobo=amount_kobo(payment.amount),
            reference=payment.reference,
            callback_url=_payment_callback_url(),
            booking_id=booking.id,
        )
        db.session.commit()
    except PaystackError as error:
        db.session.rollback()
        payment = db.session.get(Payment, payment.id)
        if payment is not None:
            payment.status = "failed"
            payment.last_error = str(error)[:255]
            db.session.commit()
        raise
    return payment


def _payment_callback_url():
    from urllib.parse import urlsplit

    from flask import url_for

    base_url = current_app.config.get("PUBLIC_BASE_URL")
    if not isinstance(base_url, str):
        raise PaystackError(
            "PUBLIC_BASE_URL must point to the public Wash2Go site.",
            code="configuration",
        )
    base_url = base_url.rstrip("/")
    parsed_url = urlsplit(base_url)
    local_http = parsed_url.hostname in {"localhost", "127.0.0.1"}
    if (
        parsed_url.scheme not in {"http", "https"}
        or not parsed_url.netloc
        or (parsed_url.scheme != "https" and not local_http)
    ):
        raise PaystackError(
            "PUBLIC_BASE_URL must use HTTPS, except for local development.",
            code="configuration",
        )
    return f"{base_url}{url_for('customer.payment_callback')}"


def verify_and_record_payment(payment_id, transaction):
    payment = db.session.scalar(
        select(Payment)
        .where(Payment.id == payment_id)
        .with_for_update()
    )
    if payment is None:
        raise PaystackError("The payment attempt no longer exists.")
    if (
        transaction.get("reference") != payment.reference
        or transaction.get("currency") != payment.currency
        or transaction.get("amount") != amount_kobo(payment.amount)
    ):
        raise PaystackError(
            "The Paystack transaction does not match this payment attempt."
        )
    if transaction.get("status") != "success":
        provider_status = transaction.get("status")
        if provider_status in {"failed", "abandoned"} and payment.status != "success":
            payment.status = provider_status
            db.session.commit()
        return payment, None
    metadata = transaction.get("metadata")
    if (
        isinstance(metadata, dict)
        and metadata.get("booking_id") is not None
        and str(metadata["booking_id"]) != str(payment.booking_id)
    ):
        raise PaystackError(
            "The Paystack transaction metadata does not match the booking."
        )

    transaction_id = transaction.get("id")
    if transaction_id is None:
        raise PaystackError("Paystack returned no transaction ID.")
    booking = db.session.scalar(
        select(Booking)
        .where(Booking.id == payment.booking_id)
        .with_for_update()
    )
    if booking is None:
        raise PaystackError("The booking for this payment could not be found.")

    settlement = db.session.scalar(
        select(BookingSettlement)
        .where(BookingSettlement.booking_id == booking.id)
        .with_for_update()
    )
    payment.status = "success"
    payment.paystack_transaction_id = str(transaction_id)[:50]
    payment.channel = str(transaction.get("channel") or "")[:30] or None
    payment.paid_at = payment.paid_at or datetime.now()

    if settlement is not None and settlement.payment_id != payment.id:
        db.session.commit()
        create_refund(
            booking=booking,
            settlement=settlement,
            payment=payment,
            amount=money(payment.amount),
            reason="Duplicate successful payment; automatic full refund",
            requested_by_user_id=booking.customer_id,
            idempotency_key=f"duplicate-charge:{payment.id}",
        )
        return payment, settlement

    if settlement is None:
        rate, commission, washer_earnings = _commission_snapshot(booking.price)
        settlement = BookingSettlement(
            booking_id=booking.id,
            payment_id=payment.id,
            gross_amount=money(booking.price),
            commission_percent=rate,
            commission_amount=commission,
            washer_earnings=washer_earnings,
        )
        db.session.add(settlement)
        db.session.flush()
        db.session.add(
            CommissionEntry(
                settlement_id=settlement.id,
                event_key=f"earned:{payment.id}",
                entry_type="earned",
                amount=commission,
            )
        )
    db.session.commit()
    return payment, settlement


def _validated_transfer(attempt, data):
    if (
        data.get("reference") != attempt.reference
        or data.get("amount") != amount_kobo(attempt.amount)
        or data.get("currency") != "NGN"
    ):
        raise PaystackError("The Paystack transfer does not match this payout.")
    return data.get("status")


def enqueue_payout(booking, settlement, amount, *, callout=False):
    existing = db.session.scalar(
        select(Payout)
        .where(Payout.booking_id == booking.id)
        .with_for_update()
    )
    if existing is not None:
        return existing
    profile = (
        db.session.scalar(
            select(WasherProfile)
            .where(WasherProfile.id == booking.washer_id)
            .with_for_update()
        )
        if booking.washer_id is not None
        else None
    )
    gross_earnings = money(amount)
    recovery_offset = Decimal("0.00")
    if profile is not None and gross_earnings > 0:
        recovery_offset = min(
            gross_earnings,
            money(profile.payout_recovery_balance),
        )
        profile.payout_recovery_balance = money(
            profile.payout_recovery_balance - recovery_offset
        )
    transfer_amount = money(gross_earnings - recovery_offset)
    eligible = (
        transfer_amount > 0
        and profile is not None
        and profile.approval_status == "approved"
        and profile.user.is_active
        and bool(profile.paystack_recipient_code)
    )
    payout = Payout(
        booking_id=booking.id,
        settlement_id=settlement.id,
        recipient_code=(
            profile.paystack_recipient_code
            if profile is not None
            else None
        ),
        amount=transfer_amount,
        gross_earnings=gross_earnings,
        recovery_offset=recovery_offset,
        status=(
            "paid"
            if transfer_amount == 0
            else "queued"
            if eligible
            else "blocked"
        ),
        next_attempt_at=datetime.now() if eligible else None,
        paid_at=datetime.now() if transfer_amount == 0 else None,
        last_error=(
            "Washer earnings applied to an outstanding refund recovery balance."
            if transfer_amount == 0
            else None
            if eligible
            else "Washer must be approved and configure a Paystack bank recipient."
        ),
    )
    db.session.add(payout)
    db.session.commit()
    return payout


def _finish_transfer_attempt(attempt_id, data):
    attempt = db.session.scalar(
        select(PayoutAttempt)
        .where(PayoutAttempt.id == attempt_id)
        .with_for_update()
    )
    if attempt is None:
        raise PaystackError("The payout attempt could not be found.")
    provider_status = _validated_transfer(attempt, data)
    attempt.paystack_transfer_id = (
        str(data["id"])[:50] if data.get("id") is not None else None
    )
    attempt.transfer_code = (
        str(data["transfer_code"])[:100]
        if data.get("transfer_code")
        else None
    )
    attempt.status = {
        "success": "success",
        "failed": "failed",
        "reversed": "reversed",
        "otp": "otp",
    }.get(provider_status, "pending")
    payout = db.session.scalar(
        select(Payout)
        .where(Payout.id == attempt.payout_id)
        .with_for_update()
    )
    if payout is None:
        raise PaystackError("The payout record could not be found.")
    if attempt.status == "success":
        payout.status = "paid"
        payout.paid_at = payout.paid_at or datetime.now()
        payout.last_error = None
    elif attempt.status in {"failed", "reversed"}:
        payout.status = "queued" if attempt.status == "failed" else "review"
        payout.next_attempt_at = datetime.now() + _retry_delay()
        payout.last_error = f"Paystack transfer {attempt.status}."
    elif attempt.status == "otp":
        payout.status = "review"
        payout.last_error = "Paystack requires transfer OTP authorization."
    else:
        payout.status = "processing"
        payout.next_attempt_at = datetime.now() + _retry_delay()
    db.session.commit()
    return payout


def _retry_delay():
    minutes = int(current_app.config.get("WASH2GO_PAYOUT_RETRY_MINUTES", 15))
    if minutes < 1 or minutes > 1440:
        raise RuntimeError(
            "WASH2GO_PAYOUT_RETRY_MINUTES must be between 1 and 1440."
        )
    return timedelta(minutes=minutes)


def process_payout(payout_id):
    payout = db.session.scalar(
        select(Payout)
        .where(Payout.id == payout_id)
        .with_for_update()
    )
    if payout is None or payout.status in {"paid", "review"}:
        return payout
    if payout.next_attempt_at and payout.next_attempt_at > datetime.now():
        return payout
    booking = db.session.get(Booking, payout.booking_id)
    profile = db.session.get(WasherProfile, booking.washer_id) if booking else None
    settlement = db.session.get(BookingSettlement, payout.settlement_id)
    refund_in_flight = db.session.scalar(
        select(Refund.id).where(
            Refund.booking_id == payout.booking_id,
            Refund.status.in_(("pending", "review")),
        )
    )
    booking_eligible = (
        booking is not None
        and settlement is not None
        and (
            booking.status == "completed"
            or (
                booking.status == "cancelled"
                and settlement.callout_fee_paid > 0
            )
        )
        and profile is not None
        and profile.user.is_active
        and profile.approval_status == "approved"
        and payout.amount > 0
        and refund_in_flight is None
    )
    if not booking_eligible:
        payout.status = "blocked"
        payout.last_error = "Payout eligibility requirements are not met."
        db.session.commit()
        return payout
    if not payout.recipient_code and profile.paystack_recipient_code:
        payout.recipient_code = profile.paystack_recipient_code
    if not payout.recipient_code:
        payout.status = "blocked"
        payout.last_error = "Washer has not configured a Paystack payout account."
        db.session.commit()
        return payout

    uncertain_attempt = db.session.scalar(
        select(PayoutAttempt)
        .where(
            PayoutAttempt.payout_id == payout.id,
            PayoutAttempt.status.in_(("initiating", "uncertain", "pending")),
        )
        .order_by(PayoutAttempt.id.desc())
        .with_for_update()
    )
    if uncertain_attempt is not None:
        try:
            transfer = verify_transfer(uncertain_attempt.reference)
        except PaystackError as error:
            payout.status = "processing"
            payout.last_error = (
                "Transfer outcome is being reconciled; no duplicate was sent."
            )
            payout.next_attempt_at = datetime.now() + _retry_delay()
            db.session.commit()
            current_app.logger.warning(
                "Payout %s transfer reconciliation failed (%s).",
                payout.id,
                error.code,
            )
            return payout
        _finish_transfer_attempt(uncertain_attempt.id, transfer)
        return db.session.get(Payout, payout.id)

    try:
        available_balance = get_balance()
    except PaystackError as error:
        payout.status = "queued" if error.retryable else "blocked"
        payout.next_attempt_at = datetime.now() + _retry_delay()
        payout.last_error = str(error)[:255]
        db.session.commit()
        return payout
    if not isinstance(available_balance, int):
        payout.status = "blocked"
        payout.last_error = "Paystack returned an invalid transfer balance."
        db.session.commit()
        return payout
    if available_balance < amount_kobo(payout.amount):
        payout.status = "queued"
        payout.next_attempt_at = datetime.now() + _retry_delay()
        payout.last_error = "Insufficient available Paystack balance."
        db.session.commit()
        return payout

    attempt = PayoutAttempt(
        payout_id=payout.id,
        reference=f"w2g-transfer-{uuid4().hex}",
        amount=money(payout.amount),
        status="initiating",
    )
    payout.status = "processing"
    payout.last_error = None
    db.session.add(attempt)
    db.session.commit()
    try:
        transfer = initiate_transfer(
            amount_kobo=amount_kobo(attempt.amount),
            recipient_code=payout.recipient_code,
            reference=attempt.reference,
            reason=f"Wash2Go booking {booking.id} washer earnings",
        )
    except PaystackError as error:
        attempt.status = "uncertain" if error.retryable else "failed"
        attempt.last_error = str(error)[:255]
        payout.status = (
            "processing"
            if error.retryable
            else "queued"
            if error.code == "insufficient_balance"
            else "blocked"
        )
        payout.last_error = str(error)[:255]
        payout.next_attempt_at = (
            datetime.now() + _retry_delay()
            if payout.status == "queued"
            else None
        )
        db.session.commit()
        return payout
    return _finish_transfer_attempt(attempt.id, transfer)


def create_refund(
    *,
    booking,
    settlement,
    amount,
    reason,
    payment=None,
    requested_by_user_id=None,
    reviewed_by_user_id=None,
    idempotency_key=None,
):
    if idempotency_key:
        existing = db.session.scalar(
            select(Refund)
            .where(Refund.idempotency_key == idempotency_key)
            .with_for_update()
        )
        if existing is not None:
            return existing
    settlement = db.session.scalar(
        select(BookingSettlement)
        .where(BookingSettlement.id == settlement.id)
        .with_for_update()
    )
    if settlement is None:
        raise ValueError("A booking settlement is required to refund.")
    payment = payment or db.session.get(Payment, settlement.payment_id)
    if payment is None or payment.status != "success":
        raise ValueError("A verified successful payment is required to refund.")
    amount = money(amount)
    if payment.id == settlement.payment_id:
        reserved_refunds = db.session.scalar(
            select(func.coalesce(func.sum(Refund.amount), 0)).where(
                Refund.payment_id == payment.id,
                Refund.status.in_(("pending", "queued", "review")),
            )
        )
        remaining = money(
            settlement.gross_amount
            - settlement.refunded_amount
            - money(reserved_refunds or 0)
        )
    else:
        remaining = money(payment.amount)
    if amount <= 0 or amount > remaining:
        raise ValueError("Refund must be positive and no greater than the unrefunded amount.")
    refund = Refund(
        booking_id=booking.id,
        payment_id=payment.id,
        reference=f"w2g-refund-{uuid4().hex}",
        idempotency_key=idempotency_key,
        amount=amount,
        reason=reason[:255],
        requested_by_user_id=requested_by_user_id,
        reviewed_by_user_id=reviewed_by_user_id,
        status="pending",
    )
    db.session.add(refund)
    db.session.commit()
    try:
        response = initiate_refund(
            transaction_id=payment.paystack_transaction_id,
            amount_kobo=amount_kobo(refund.amount),
            reason=refund.reason,
        )
    except PaystackError as error:
        refund.status = (
            "review"
            if error.retryable
            else "queued"
            if error.code == "insufficient_balance"
            else "failed"
        )
        refund.last_error = str(error)[:255]
        if refund.status == "queued":
            refund.next_attempt_at = datetime.now() + _retry_delay()
        db.session.commit()
        current_app.logger.exception(
            "Paystack refund initialization failed for booking %s (%s).",
            booking.id,
            error.code,
        )
        return refund
    _complete_refund(refund.id, response)
    return db.session.get(Refund, refund.id)


def _complete_refund(refund_id, data):
    refund = db.session.scalar(
        select(Refund).where(Refund.id == refund_id).with_for_update()
    )
    if refund is None:
        raise PaystackError("The refund record could not be found.")
    if (
        data.get("amount") != amount_kobo(refund.amount)
        or data.get("currency") != "NGN"
    ):
        raise PaystackError("The Paystack refund does not match this request.")
    refund_id_from_provider = data.get("id")
    if refund_id_from_provider is not None:
        refund.paystack_refund_id = str(refund_id_from_provider)[:50]
    provider_status = data.get("status")
    if provider_status in {"failed", "reversed"}:
        refund.status = "failed"
        refund.last_error = f"Paystack refund {provider_status}."
        refund.next_attempt_at = None
        db.session.commit()
        return refund
    if provider_status not in {"processed", "success"}:
        refund.status = (
            "pending"
            if provider_status in {"pending", "processing"}
            else "review"
        )
        if refund.status == "review":
            refund.last_error = "Paystack returned an unrecognized refund status."
        db.session.commit()
        return refund

    if refund.status != "success":
        settlement = db.session.scalar(
            select(BookingSettlement)
            .where(BookingSettlement.booking_id == refund.booking_id)
            .with_for_update()
        )
        if settlement is None:
            raise PaystackError("The booking settlement record could not be found.")
        booking = db.session.scalar(
            select(Booking)
            .where(Booking.id == refund.booking_id)
            .with_for_update()
        )
        if refund.payment_id == settlement.payment_id:
            settlement.refunded_amount = money(
                settlement.refunded_amount + refund.amount
            )
            if refund.reason.startswith(("Customer cancellation", "Washer cancellation")):
                reversed_amount = money(
                    settlement.commission_amount
                    - settlement.commission_reversed_amount
                )
            else:
                reversed_amount = money(
                    settlement.commission_amount
                    * refund.amount
                    / settlement.gross_amount
                )
                reversed_amount = min(
                    reversed_amount,
                    money(
                        settlement.commission_amount
                        - settlement.commission_reversed_amount
                    ),
                )
            if reversed_amount > 0:
                settlement.commission_reversed_amount = money(
                    settlement.commission_reversed_amount + reversed_amount
                )
                db.session.add(
                    CommissionEntry(
                        settlement_id=settlement.id,
                        event_key=f"refund:{refund.id}",
                        entry_type="reversed",
                        amount=reversed_amount,
                    )
                )
            if (
                booking is not None
                and booking.status in {"in_progress", "completed"}
            ):
                washer_reversal = min(
                    money(refund.amount - reversed_amount),
                    money(
                        settlement.washer_earnings
                        - settlement.washer_earnings_reversed_amount
                    ),
                )
                settlement.washer_earnings_reversed_amount = money(
                    settlement.washer_earnings_reversed_amount
                    + washer_reversal
                )
                payout = db.session.scalar(
                    select(Payout)
                    .where(Payout.booking_id == booking.id)
                    .with_for_update()
                )
                if payout is not None and washer_reversal > 0:
                    profile = db.session.scalar(
                        select(WasherProfile)
                        .where(WasherProfile.id == booking.washer_id)
                        .with_for_update()
                    )
                    if payout.status == "paid":
                        if profile is not None:
                            profile.payout_recovery_balance = money(
                                profile.payout_recovery_balance
                                + washer_reversal
                            )
                    elif payout.status in {"queued", "blocked"}:
                        amount_recovered = min(
                            money(payout.amount),
                            washer_reversal,
                        )
                        payout.amount = money(
                            payout.amount - amount_recovered
                        )
                        payout.gross_earnings = money(
                            payout.gross_earnings - washer_reversal
                        )
                        debt = money(washer_reversal - amount_recovered)
                        payout.recovery_offset = money(
                            payout.recovery_offset - debt
                        )
                        if debt > 0 and profile is not None:
                            profile.payout_recovery_balance = money(
                                profile.payout_recovery_balance + debt
                            )
                        if payout.amount == 0:
                            payout.status = "paid"
                            payout.paid_at = datetime.now()
                            payout.last_error = (
                                "Washer earnings offset against approved refund."
                            )
        refund.status = "success"
        refund.processed_at = datetime.now()
        db.session.flush()

        if (
            money(settlement.refunded_amount) >= money(settlement.gross_amount)
            and refund.payment_id == settlement.payment_id
        ):
            refund.payment.status = "refunded"
        if (
            booking is not None
            and booking.status == "cancelled"
            and settlement.callout_fee_paid > 0
            and db.session.scalar(
                select(Payout.id).where(Payout.booking_id == booking.id)
            )
            is None
        ):
            enqueue_payout(
                booking,
                settlement,
                settlement.callout_fee_paid,
                callout=True,
            )
    db.session.commit()


def process_refund(refund_id):
    refund = db.session.scalar(
        select(Refund)
        .where(Refund.id == refund_id)
        .with_for_update()
    )
    if (
        refund is None
        or refund.status != "queued"
        or (refund.next_attempt_at and refund.next_attempt_at > datetime.now())
    ):
        return refund
    payment = db.session.get(Payment, refund.payment_id)
    if payment is None or payment.paystack_transaction_id is None:
        refund.status = "review"
        refund.last_error = "Verified Paystack transaction ID is missing."
        db.session.commit()
        return refund
    try:
        response = initiate_refund(
            transaction_id=payment.paystack_transaction_id,
            amount_kobo=amount_kobo(refund.amount),
            reason=refund.reason,
        )
    except PaystackError as error:
        refund.status = (
            "queued"
            if error.code == "insufficient_balance"
            else "review"
            if error.retryable
            else "failed"
        )
        refund.last_error = str(error)[:255]
        refund.next_attempt_at = (
            datetime.now() + _retry_delay()
            if refund.status == "queued"
            else None
        )
        db.session.commit()
        return refund
    _complete_refund(refund.id, response)
    return db.session.get(Refund, refund.id)


def handle_webhook(payload, event):
    event_name = event.get("event")
    data = event.get("data")
    if not isinstance(event_name, str) or not isinstance(data, dict):
        raise ValueError("Invalid Paystack webhook event.")
    reference = data.get("reference")
    payload_hash = hashlib.sha256(payload).hexdigest()
    if db.session.scalar(
        select(PaystackWebhookEvent.id).where(
            PaystackWebhookEvent.payload_hash == payload_hash
        )
    ):
        return

    if event_name == "charge.success" and isinstance(reference, str):
        payment = db.session.scalar(
            select(Payment).where(Payment.reference == reference)
        )
        if payment is not None:
            transaction = verify_transaction(reference)
            payment, _ = verify_and_record_payment(payment.id, transaction)
            if payment.booking.status == "cancelled":
                settlement = db.session.scalar(
                    select(BookingSettlement).where(
                        BookingSettlement.booking_id == payment.booking_id
                    )
                )
                if settlement is not None:
                    create_refund(
                        booking=payment.booking,
                        settlement=settlement,
                        amount=money(settlement.gross_amount),
                        reason="Customer cancellation after payment completion",
                        requested_by_user_id=payment.booking.customer_id,
                        idempotency_key=f"late-charge:{payment.id}",
                    )
    elif event_name.startswith("transfer.") and isinstance(reference, str):
        attempt = db.session.scalar(
            select(PayoutAttempt).where(PayoutAttempt.reference == reference)
        )
        if attempt is not None:
            transfer = verify_transfer(reference)
            _finish_transfer_attempt(attempt.id, transfer)
    elif event_name == "refund.processed":
        provider_refund_id = data.get("id")
        refund = (
            db.session.scalar(
                select(Refund).where(
                    Refund.paystack_refund_id == str(provider_refund_id)
                )
            )
            if provider_refund_id is not None
            else None
        )
        if refund is not None:
            if (
                data.get("amount") != amount_kobo(refund.amount)
                or data.get("currency") != "NGN"
            ):
                raise PaystackError("Paystack refund webhook did not match the refund.")
            _complete_refund(refund.id, data)

    db.session.add(
        PaystackWebhookEvent(
            payload_hash=payload_hash,
            event_name=event_name[:80],
            reference=reference[:100] if isinstance(reference, str) else None,
        )
    )
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()


def process_due_financial_retries(limit=100):
    retry_at = datetime.now()
    payout_ids = db.session.scalars(
        select(Payout.id)
        .where(
            Payout.status.in_(("queued", "processing")),
            (Payout.next_attempt_at.is_(None))
            | (Payout.next_attempt_at <= retry_at),
        )
        .order_by(Payout.next_attempt_at, Payout.id)
        .limit(limit)
    ).all()
    refund_ids = db.session.scalars(
        select(Refund.id)
        .where(
            Refund.status == "queued",
            (Refund.next_attempt_at.is_(None))
            | (Refund.next_attempt_at <= retry_at),
        )
        .order_by(Refund.next_attempt_at, Refund.id)
        .limit(limit)
    ).all()
    for payout_id in payout_ids:
        process_payout(payout_id)
    for refund_id in refund_ids:
        process_refund(refund_id)
    return len(payout_ids), len(refund_ids)
