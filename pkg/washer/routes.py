import re
from datetime import datetime, timedelta

from flask import abort, current_app, flash, redirect, render_template, request, session, url_for
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from ..auth import require_role
from ..extensions import db
from ..finance import create_refund, enqueue_payout, money, process_payout
from ..models import (
    Booking,
    BookingSettlement,
    Lga,
    Payout,
    State,
    WasherProfile,
)
from ..paystack import (
    PaystackError,
    create_transfer_recipient,
    list_banks,
    resolve_account,
)
from . import bp

ACTIVE_BOOKING_STATUSES = ("assigned", "accepted", "arrived", "in_progress")


def _has_schedule_conflict(start, duration_minutes, bookings):
    end = start + timedelta(minutes=duration_minutes)
    return any(
        booking.scheduled_at < end
        and booking.scheduled_at
        + timedelta(minutes=booking.service.duration_minutes)
        > start
        for booking in bookings
    )


def _washer_profile():
    return db.session.scalar(
        select(WasherProfile).where(
            WasherProfile.user_id == session["user_id"]
        )
    )


@bp.get("/dashboard")
@require_role("washer")
def dashboard():
    profile = _washer_profile()
    if profile is None:
        flash("Your washer profile could not be found.", "error")
        return redirect(url_for("auth.login"))

    locations = db.session.execute(
        select(Lga, State)
        .join(State, Lga.state_id == State.id)
        .order_by(State.name, Lga.name)
    ).all()

    active_bookings = db.session.scalars(
        select(Booking)
        .options(joinedload(Booking.service))
        .where(
            Booking.washer_id == profile.id,
            Booking.status.in_(ACTIVE_BOOKING_STATUSES),
        )
        .order_by(Booking.scheduled_at, Booking.id)
    ).all()

    open_requests = []
    if profile.lga_id is not None and profile.is_available:
        open_requests = db.session.scalars(
            select(Booking)
            .options(
                joinedload(Booking.service),
                joinedload(Booking.vehicle),
            )
            .where(
                Booking.lga_id == profile.lga_id,
                Booking.status == "pending",
                Booking.scheduled_at > datetime.now(),
                Booking.settlement.has(),
            )
            .order_by(Booking.scheduled_at, Booking.id)
        ).all()

    claim_options = [
        (
            booking,
            not _has_schedule_conflict(
                booking.scheduled_at,
                booking.service.duration_minutes,
                active_bookings,
            ),
        )
        for booking in open_requests
    ]
    return render_template(
        "washer/dashboard.html",
        profile=profile,
        washer_name=profile.user.full_name,
        locations=locations,
        claim_options=claim_options,
        bookings=active_bookings,
        payout_count=db.session.scalar(
            select(db.func.count())
            .select_from(Payout)
            .join(Booking, Payout.booking_id == Booking.id)
            .where(
                Booking.washer_id == profile.id,
                Payout.status == "paid",
            )
        ),
    )


@bp.post("/profile")
@require_role("washer")
def update_profile():
    profile = db.session.scalar(
        select(WasherProfile)
        .where(WasherProfile.user_id == session["user_id"])
        .with_for_update()
    )
    if profile is None:
        flash("Your washer profile could not be found.", "error")
        return redirect(url_for("washer.dashboard"))

    phone = request.form.get("phone", "").strip()
    phone_digits = re.sub(r"\D", "", phone)
    if (
        len(phone) > 20
        or re.fullmatch(r"\+?[0-9().\-\s]+", phone) is None
        or not 7 <= len(phone_digits) <= 15
    ):
        flash("Enter a valid phone number so customers can contact you.", "error")
        return redirect(url_for("washer.dashboard"))

    lga_input = request.form.get("lga_id", "").strip()
    try:
        lga_id = int(lga_input)
    except ValueError:
        flash("Choose a valid service location.", "error")
        return redirect(url_for("washer.dashboard"))

    lga = db.session.get(Lga, lga_id)
    if lga is None:
        flash("Choose a valid service location.", "error")
        return redirect(url_for("washer.dashboard"))

    profile.lga_id = lga.id
    profile.is_available = request.form.get("is_available") == "1"
    profile.user.phone = phone
    db.session.commit()
    flash(
        "Your phone number, service area and availability have been updated.",
        "success",
    )
    return redirect(url_for("washer.dashboard"))


@bp.route("/payout-account", methods=["GET", "POST"])
@require_role("washer")
def payout_account():
    profile = db.session.scalar(
        select(WasherProfile).where(
            WasherProfile.user_id == session["user_id"]
        )
    )
    if profile is None:
        abort(404)

    banks = []
    try:
        banks = list_banks()
    except PaystackError as error:
        current_app.logger.exception(
            "Could not retrieve Paystack banks for washer %s (%s).",
            profile.id,
            error.code,
        )
        flash("Bank list is temporarily unavailable. Please try again later.", "error")

    if request.method == "POST":
        account_number = request.form.get("account_number", "").strip()
        bank_code = request.form.get("bank_code", "").strip()
        bank = next(
            (item for item in banks if item["code"] == bank_code),
            None,
        )
        if not account_number.isdigit() or len(account_number) != 10 or bank is None:
            flash("Choose a valid bank and enter its 10-digit account number.", "error")
            return render_template(
                "washer/payout_account.html",
                profile=profile,
                banks=banks,
            )
        try:
            resolved = resolve_account(account_number, bank_code)
            account_name = resolved.get("account_name")
            if not isinstance(account_name, str) or not account_name.strip():
                raise PaystackError("Paystack could not verify that bank account.")
            recipient = create_transfer_recipient(
                name=account_name.strip(),
                account_number=account_number,
                bank_code=bank_code,
                email=profile.user.email,
            )
            recipient_code = recipient.get("recipient_code")
            if not isinstance(recipient_code, str) or not recipient_code:
                raise PaystackError("Paystack returned an invalid bank recipient.")
        except PaystackError as error:
            current_app.logger.exception(
                "Could not save Paystack bank recipient for washer %s (%s).",
                profile.id,
                error.code,
            )
            flash(
                "Paystack could not verify this bank account. Check the account and bank, then retry.",
                "error",
            )
            return render_template(
                "washer/payout_account.html",
                profile=profile,
                banks=banks,
            )

        profile.paystack_recipient_code = recipient_code[:100]
        profile.payout_bank_name = bank["name"][:100]
        profile.payout_account_name = account_name.strip()[:100]
        profile.payout_account_last4 = account_number[-4:]
        blocked_payouts = db.session.scalars(
            select(Payout)
            .join(Booking, Payout.booking_id == Booking.id)
            .where(
                Booking.washer_id == profile.id,
                Payout.status == "blocked",
            )
            .with_for_update()
        ).all()
        for payout in blocked_payouts:
            payout.recipient_code = profile.paystack_recipient_code
            payout.status = "queued"
            payout.next_attempt_at = datetime.now()
            payout.last_error = None
        db.session.commit()
        flash(
            "Your Paystack payout account was verified and saved. Your full account number was not stored.",
            "success",
        )
        return redirect(url_for("washer.payout_account"))

    return render_template(
        "washer/payout_account.html",
        profile=profile,
        banks=banks,
    )


@bp.post("/bookings/<int:booking_id>/claim")
@require_role("washer")
def claim_booking(booking_id):
    booking = db.session.scalar(
        select(Booking)
        .where(Booking.id == booking_id)
        .with_for_update()
    )
    if booking is None or booking.status != "pending":
        flash("That wash request is no longer available to claim.", "error")
        return redirect(url_for("washer.dashboard"))
    if booking.settlement is None:
        flash("This request is not available until payment is verified.", "error")
        return redirect(url_for("washer.dashboard"))

    profile = db.session.scalar(
        select(WasherProfile)
        .where(WasherProfile.user_id == session["user_id"])
        .with_for_update()
    )
    if (
        profile is None
        or not profile.user.is_active
        or profile.approval_status != "approved"
        or not profile.is_available
        or profile.lga_id != booking.lga_id
    ):
        flash(
            "This request is not available to your approved service area.",
            "error",
        )
        return redirect(url_for("washer.dashboard"))
    if booking.scheduled_at <= datetime.now():
        flash("This request has passed its preferred time.", "error")
        return redirect(url_for("washer.dashboard"))

    active_bookings = db.session.scalars(
        select(Booking)
        .where(
            Booking.washer_id == profile.id,
            Booking.status.in_(ACTIVE_BOOKING_STATUSES),
            Booking.scheduled_at
            < booking.scheduled_at
            + timedelta(minutes=booking.service.duration_minutes),
        )
        .with_for_update()
    ).all()
    if _has_schedule_conflict(
        booking.scheduled_at,
        booking.service.duration_minutes,
        active_bookings,
    ):
        flash("You already have a wash scheduled during that time.", "error")
        return redirect(url_for("washer.dashboard"))

    booking.washer_id = profile.id
    booking.status = "accepted"
    db.session.commit()
    flash("You claimed the wash request. It is now confirmed.", "success")
    return redirect(url_for("washer.dashboard"))


@bp.post("/bookings/<int:booking_id>/arrive")
@require_role("washer")
def arrive_booking(booking_id):
    profile = _washer_profile()
    if profile is None:
        flash("Your washer profile could not be found.", "error")
        return redirect(url_for("auth.login"))
    booking = db.session.scalar(
        select(Booking)
        .where(
            Booking.id == booking_id,
            Booking.washer_id == profile.id,
        )
        .with_for_update()
    )
    if (
        booking is None
        or booking.status != "accepted"
        or booking.settlement is None
    ):
        flash("This paid booking is not ready to mark as arrived.", "error")
    else:
        booking.status = "arrived"
        booking.arrived_at = datetime.now()
        db.session.commit()
        flash(
            "Arrival recorded. A customer cancellation from now may include the call-out fee.",
            "success",
        )
    return redirect(url_for("washer.dashboard"))


@bp.post("/bookings/<int:booking_id>/cancel")
@require_role("washer")
def cancel_booking(booking_id):
    profile = _washer_profile()
    if profile is None:
        flash("Your washer profile could not be found.", "error")
        return redirect(url_for("auth.login"))

    booking = db.session.scalar(
        select(Booking)
        .where(
            Booking.id == booking_id,
            Booking.washer_id == profile.id,
        )
        .with_for_update()
    )
    if booking is None or booking.status not in {"assigned", "accepted", "arrived"}:
        flash("This booking can no longer be cancelled by you.", "error")
    elif booking.settlement is not None:
        settlement = db.session.scalar(
            select(BookingSettlement)
            .where(BookingSettlement.booking_id == booking.id)
            .with_for_update()
        )
        booking.status = "cancelled"
        db.session.commit()
        try:
            create_refund(
                booking=booking,
                settlement=settlement,
                amount=money(settlement.gross_amount - settlement.refunded_amount),
                reason="Washer cancellation; full customer refund",
                requested_by_user_id=session["user_id"],
                idempotency_key=f"washer-cancel:{booking.id}",
            )
        except (PaystackError, ValueError):
            current_app.logger.exception(
                "Could not start washer cancellation refund for booking %s.",
                booking.id,
            )
            flash(
                "Booking cancelled, but the customer refund needs administrator review.",
                "error",
            )
        else:
            flash(
                "Booking cancelled. The customer refund has been queued or started.",
                "success",
            )
    elif booking.scheduled_at > datetime.now():
        booking.washer_id = None
        booking.status = "pending"
        db.session.commit()
        flash("The wash request is open again for matching washers.", "success")
    else:
        booking.washer_id = None
        booking.status = "cancelled"
        db.session.commit()
        flash(
            "The booking time has passed, so it was cancelled instead of reopened.",
            "success",
        )
    return redirect(url_for("washer.dashboard"))


@bp.post("/bookings/<int:booking_id>/start")
@require_role("washer")
def start_booking(booking_id):
    profile = _washer_profile()
    if profile is None:
        flash("Your washer profile could not be found.", "error")
        return redirect(url_for("auth.login"))

    booking = db.session.scalar(
        select(Booking)
        .where(
            Booking.id == booking_id,
            Booking.washer_id == profile.id,
        )
        .with_for_update()
    )
    if booking is None or not (
        booking.status == "arrived"
        or (
            booking.status in {"assigned", "accepted"}
            and booking.settlement is None
        )
    ):
        flash("This booking is not ready to start.", "error")
    else:
        booking.status = "in_progress"
        db.session.commit()
        flash("The wash is now marked as in progress.", "success")
    return redirect(url_for("washer.dashboard"))


@bp.post("/bookings/<int:booking_id>/complete")
@require_role("washer")
def complete_booking(booking_id):
    profile = _washer_profile()
    if profile is None:
        flash("Your washer profile could not be found.", "error")
        return redirect(url_for("auth.login"))

    booking = db.session.scalar(
        select(Booking)
        .where(
            Booking.id == booking_id,
            Booking.washer_id == profile.id,
        )
        .with_for_update()
    )
    if booking is None or booking.status != "in_progress":
        flash("This wash is not currently in progress.", "error")
    else:
        booking.status = "completed"
        db.session.commit()
        settlement = db.session.scalar(
            select(BookingSettlement).where(
                BookingSettlement.booking_id == booking.id
            )
        )
        if settlement is None:
            flash(
                "The legacy wash was completed; no automatic payout was sent because no verified Paystack payment exists.",
                "warning",
            )
        elif settlement.washer_earnings <= 0:
            flash("Wash completed. No washer payout is due.", "success")
        elif (
            settlement.washer_earnings
            <= settlement.washer_earnings_reversed_amount
        ):
            flash(
                "Wash completed. Approved refunds have reduced washer earnings to zero.",
                "success",
            )
        else:
            payout = enqueue_payout(
                booking,
                settlement,
                settlement.washer_earnings
                - settlement.washer_earnings_reversed_amount,
            )
            payout = process_payout(payout.id)
            if payout.status == "paid" and payout.amount == 0:
                completion_message = (
                    "Wash completed. Washer earnings were applied to outstanding refund recovery; no transfer was due."
                    if payout.recovery_offset > 0
                    else "Wash completed. Approved refunds reduced washer earnings to zero; no transfer was due."
                )
                flash(
                    completion_message,
                    "success",
                )
            elif payout.status == "paid":
                flash("Wash completed and washer payout was sent.", "success")
            elif payout.status == "queued":
                flash(
                    "Wash completed. Washer payout is queued until funds are available.",
                    "info",
                )
            else:
                flash(
                    "Wash completed. Payout needs account setup or administrator review.",
                    "warning",
                )
    return redirect(url_for("washer.dashboard"))
