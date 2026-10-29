from decimal import Decimal, InvalidOperation

from flask import flash, redirect, render_template, request, session, url_for
from sqlalchemy import func, select
from sqlalchemy.orm import joinedload

from ..auth import require_role
from ..extensions import db
from ..finance import create_refund, process_payout, process_refund
from ..models import (
    Booking,
    BookingSettlement,
    Payout,
    Refund,
    User,
    WasherProfile,
)
from ..paystack import PaystackError
from . import bp


@bp.get("/dashboard")
@require_role("admin")
def dashboard():
    total_bookings = db.session.scalar(
        select(func.count()).select_from(Booking)
    )
    pending_bookings = db.session.scalar(
        select(func.count()).select_from(Booking).where(Booking.status == "pending")
    )
    customers = db.session.scalar(
        select(func.count()).select_from(User).where(User.role == "customer")
    )
    pending_washers = db.session.scalar(
        select(func.count())
        .select_from(WasherProfile)
        .where(WasherProfile.approval_status == "pending")
    )
    pending_washer_profiles = db.session.scalars(
        select(WasherProfile)
        .options(joinedload(WasherProfile.user))
        .where(WasherProfile.approval_status == "pending")
        .order_by(WasherProfile.created_at, WasherProfile.id)
    ).all()
    recent_bookings = db.session.scalars(
        select(Booking)
        .order_by(Booking.created_at.desc(), Booking.id.desc())
        .limit(5)
    ).all()

    return render_template(
        "dashboard.html",
        total_bookings=total_bookings,
        pending_bookings=pending_bookings,
        customers=customers,
        pending_washers=pending_washers,
        pending_washer_profiles=pending_washer_profiles,
        recent_bookings=recent_bookings,
    )


@bp.post("/washers/<int:profile_id>/approve")
@require_role("admin")
def approve_washer(profile_id):
    profile = db.session.scalar(
        select(WasherProfile)
        .where(WasherProfile.id == profile_id)
        .with_for_update()
    )
    if profile is None:
        flash("That washer application could not be found.", "error")
    elif profile.approval_status != "pending":
        flash("That washer application has already been reviewed.", "error")
    elif not profile.user.is_active:
        flash("This account is inactive and cannot be approved.", "error")
    else:
        profile.approval_status = "approved"
        db.session.commit()
        flash(f"{profile.user.full_name} is now an approved washer.", "success")
    return redirect(url_for("admin.dashboard") + "#washer-approvals")


@bp.get("/finance")
@require_role("admin")
def finance_dashboard():
    payouts = db.session.scalars(
        select(Payout)
        .options(
            joinedload(Payout.booking).joinedload(Booking.washer).joinedload(
                WasherProfile.user
            )
        )
        .order_by(Payout.created_at.desc(), Payout.id.desc())
        .limit(100)
    ).all()
    refunds = db.session.scalars(
        select(Refund)
        .options(
            joinedload(Refund.booking).joinedload(Booking.customer),
            joinedload(Refund.booking).joinedload(Booking.service),
        )
        .order_by(Refund.created_at.desc(), Refund.id.desc())
        .limit(100)
    ).all()
    settlements = db.session.scalars(
        select(BookingSettlement)
        .options(
            joinedload(BookingSettlement.booking).joinedload(Booking.customer),
            joinedload(BookingSettlement.booking).joinedload(Booking.service),
        )
        .order_by(BookingSettlement.created_at.desc())
        .limit(100)
    ).all()
    recovery_profiles = db.session.scalars(
        select(WasherProfile)
        .options(joinedload(WasherProfile.user))
        .where(WasherProfile.payout_recovery_balance > 0)
        .order_by(WasherProfile.user_id)
    ).all()
    return render_template(
        "admin/finance.html",
        payouts=payouts,
        refunds=refunds,
        settlements=settlements,
        recovery_profiles=recovery_profiles,
    )


@bp.post("/payouts/<int:payout_id>/retry")
@require_role("admin")
def retry_payout(payout_id):
    payout = db.session.scalar(
        select(Payout).where(Payout.id == payout_id).with_for_update()
    )
    if payout is None:
        flash("That payout could not be found.", "error")
        return redirect(url_for("admin.finance_dashboard"))
    if payout.status not in {"blocked", "queued"}:
        flash(
            "Only blocked or queued payouts can be retried. Processing or review payouts must be reconciled first.",
            "error",
        )
        return redirect(url_for("admin.finance_dashboard"))
    payout.status = "queued"
    payout.next_attempt_at = None
    payout.last_error = None
    db.session.commit()
    result = process_payout(payout.id)
    flash(
        "Payout retry completed."
        if result.status == "paid"
        else "Payout retry was queued or needs review; check the finance status.",
        "success" if result.status == "paid" else "info",
    )
    return redirect(url_for("admin.finance_dashboard"))


@bp.post("/refunds/<int:refund_id>/retry")
@require_role("admin")
def retry_refund(refund_id):
    refund = db.session.scalar(
        select(Refund).where(Refund.id == refund_id).with_for_update()
    )
    if refund is None:
        flash("That refund could not be found.", "error")
        return redirect(url_for("admin.finance_dashboard"))
    if refund.status != "queued":
        flash("Only a queued refund can be retried safely.", "error")
        return redirect(url_for("admin.finance_dashboard"))
    refund.next_attempt_at = None
    db.session.commit()
    result = process_refund(refund.id)
    flash(
        "Refund retry completed."
        if result.status == "success"
        else "Refund retry was queued or needs review; check the finance status.",
        "success" if result.status == "success" else "info",
    )
    return redirect(url_for("admin.finance_dashboard"))


@bp.post("/bookings/<int:booking_id>/refund")
@require_role("admin")
def admin_refund_booking(booking_id):
    booking = db.session.scalar(
        select(Booking).where(Booking.id == booking_id).with_for_update()
    )
    if booking is None:
        flash("That booking could not be found.", "error")
        return redirect(url_for("admin.finance_dashboard"))
    settlement = db.session.scalar(
        select(BookingSettlement)
        .where(BookingSettlement.booking_id == booking.id)
        .with_for_update()
    )
    if settlement is None:
        flash("This booking has no verified Paystack payment to refund.", "error")
        return redirect(url_for("admin.finance_dashboard"))
    if booking.status not in {"in_progress", "completed"}:
        flash(
            "Administrator-reviewed refunds are available for washes in progress or completed washes.",
            "error",
        )
        return redirect(url_for("admin.finance_dashboard"))
    payout = db.session.scalar(
        select(Payout)
        .where(Payout.booking_id == booking.id)
        .with_for_update()
    )
    if payout is not None and payout.status in {"processing", "review"}:
        flash(
            "Reconcile the washer transfer before issuing a refund; its outcome is not yet final.",
            "error",
        )
        return redirect(url_for("admin.finance_dashboard"))
    try:
        amount = Decimal(request.form.get("amount", "").strip())
    except (InvalidOperation, ValueError):
        flash("Enter a valid refund amount in naira.", "error")
        return redirect(url_for("admin.finance_dashboard"))
    reason = request.form.get("reason", "").strip()
    if not reason or len(reason) > 255:
        flash("Enter a refund reason (up to 255 characters).", "error")
        return redirect(url_for("admin.finance_dashboard"))
    try:
        refund = create_refund(
            booking=booking,
            settlement=settlement,
            amount=amount,
            reason=reason,
            requested_by_user_id=session["user_id"],
            reviewed_by_user_id=session["user_id"],
        )
    except (ValueError, PaystackError) as error:
        flash(str(error), "error")
        return redirect(url_for("admin.finance_dashboard"))
    flash(
        f"Refund {refund.status}. Review the finance page for its final status.",
        "success" if refund.status in {"pending", "success"} else "info",
    )
    return redirect(url_for("admin.finance_dashboard"))
