import os
import json
from datetime import date, datetime, timedelta
from uuid import uuid4

from flask import (
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import joinedload

from ..auth import require_role
from ..extensions import csrf, db
from ..models import (
    Booking,
    BookingSettlement,
    Lga,
    Payment,
    Refund,
    Service,
    State,
    User,
    Vehicle,
    WasherProfile,
)
from ..finance import (
    _callout_fee,
    create_payment_attempt,
    create_refund,
    handle_webhook,
    money,
    verify_and_record_payment,
)
from ..paystack import PaystackError, verify_transaction, verify_webhook_signature
from . import bp


def _vehicle_photo_extension(upload):
    extension = os.path.splitext(upload.filename)[1].lower()
    if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
        return None

    signature = upload.stream.read(12)
    upload.stream.seek(0)
    if extension in {".jpg", ".jpeg"} and signature.startswith(b"\xff\xd8\xff"):
        return extension
    if extension == ".png" and signature.startswith(b"\x89PNG\r\n\x1a\n"):
        return extension
    if (
        extension == ".webp"
        and signature.startswith(b"RIFF")
        and signature[8:12] == b"WEBP"
    ):
        return extension
    return None


def _remove_vehicle_photo(relative_path):
    if relative_path:
        path = os.path.join(_vehicle_upload_folder(), relative_path)
        try:
            os.remove(path)
        except FileNotFoundError:
            pass


def _vehicle_upload_folder():
    configured_folder = current_app.config.get("VEHICLE_UPLOAD_FOLDER")
    return configured_folder or os.path.join(
        current_app.instance_path, "uploads", "vehicles"
    )


@bp.get("/dashboard")
@require_role("customer")
def dashboard():
    customer_id = session["user_id"]
    customer = db.session.get(User, customer_id)
    if customer is None:
        session.clear()
        flash("Your account session has expired. Please log in again.", "error")
        return redirect(url_for("auth.login"))

    session["user_name"] = customer.full_name
    return render_template(
        "customer/dashboard.html",
        customer_name=customer.full_name,
        vehicle_count=db.session.scalar(
            select(func.count())
            .select_from(Vehicle)
            .where(Vehicle.user_id == customer_id)
        ),
        booking_count=db.session.scalar(
            select(func.count())
            .select_from(Booking)
            .where(Booking.customer_id == customer_id)
        ),
        recent_bookings=db.session.scalars(
            select(Booking)
            .options(
                joinedload(Booking.service),
                joinedload(Booking.vehicle),
                joinedload(Booking.lga).joinedload(Lga.state),
                joinedload(Booking.washer).joinedload(WasherProfile.user),
            )
            .where(Booking.customer_id == customer_id)
            .order_by(Booking.created_at.desc(), Booking.id.desc())
            .limit(3)
        ).all(),
    )


@bp.get("/vehicles/<int:vehicle_id>/photo")
@require_role("customer")
def vehicle_photo(vehicle_id):
    photo_name = db.session.scalar(
        select(Vehicle.image_path).where(
            Vehicle.id == vehicle_id,
            Vehicle.user_id == session["user_id"],
        )
    )
    if photo_name is None:
        abort(404)

    return send_from_directory(
        _vehicle_upload_folder(),
        photo_name,
        max_age=3600,
    )


@bp.route("/vehicles", methods=["GET", "POST"])
@require_role("customer")
def vehicles():
    form_data = {"make": "", "model": "", "year": "", "plate_number": ""}

    if request.method == "POST":
        make = request.form.get("make", "").strip()
        model = request.form.get("model", "").strip()
        year_input = request.form.get("year", "").strip()
        plate_number = request.form.get("plate_number", "").strip().upper()
        photo = request.files.get("photo")
        photo_extension = None
        form_data = {
            "make": make,
            "model": model,
            "year": year_input,
            "plate_number": plate_number,
        }
        errors = []
        year = None

        if not make or len(make) > 50:
            errors.append("Enter the vehicle make (up to 50 characters).")
        if not model or len(model) > 50:
            errors.append("Enter the vehicle model (up to 50 characters).")
        if year_input:
            try:
                year = int(year_input)
            except ValueError:
                errors.append("Enter a valid four-digit vehicle year.")
            else:
                if year < 1886 or year > date.today().year + 1:
                    errors.append("Enter a vehicle year between 1886 and next year.")
        if not plate_number or len(plate_number) > 20:
            errors.append("Enter the plate number (up to 20 characters).")
        if photo and photo.filename:
            photo_extension = _vehicle_photo_extension(photo)
            if photo_extension is None:
                errors.append("Upload a valid JPG, PNG or WebP vehicle photo.")

        if not errors:
            duplicate = db.session.scalar(
                select(Vehicle.id).where(
                    Vehicle.user_id == session["user_id"],
                    func.upper(Vehicle.plate_number) == plate_number,
                )
            )
            if duplicate is not None:
                errors.append("You have already added a vehicle with that plate number.")

        if not errors:
            image_path = None
            if photo and photo_extension:
                filename = f"{uuid4().hex}{photo_extension}"
                upload_path = os.path.join(_vehicle_upload_folder(), filename)
                os.makedirs(os.path.dirname(upload_path), exist_ok=True)
                photo.save(upload_path)
                image_path = filename

            vehicle = Vehicle(
                user_id=session["user_id"],
                make=make,
                model=model,
                year=year,
                plate_number=plate_number,
                image_path=image_path,
            )
            db.session.add(vehicle)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                _remove_vehicle_photo(image_path)
                duplicate = db.session.scalar(
                    select(Vehicle.id).where(
                        Vehicle.user_id == session["user_id"],
                        func.upper(Vehicle.plate_number) == plate_number,
                    )
                )
                if duplicate is None:
                    raise
                errors.append("You have already added a vehicle with that plate number.")
            except SQLAlchemyError:
                db.session.rollback()
                _remove_vehicle_photo(image_path)
                raise
            else:
                flash(f"{make} {model} was added to your vehicles.", "success")
                return redirect(url_for("customer.vehicles"))

        for error in errors:
            flash(error, "error")

    customer_vehicles = db.session.scalars(
        select(Vehicle)
        .where(Vehicle.user_id == session["user_id"])
        .order_by(Vehicle.created_at.desc(), Vehicle.id.desc())
    ).all()
    return render_template(
        "customer/vehicles.html",
        vehicles=customer_vehicles,
        form_data=form_data,
        current_year=date.today().year,
    )


@bp.route("/bookings/new", methods=["GET", "POST"])
@require_role("customer")
def new_booking():
    customer_id = session["user_id"]
    vehicles = db.session.scalars(
        select(Vehicle)
        .where(Vehicle.user_id == customer_id)
        .order_by(Vehicle.make, Vehicle.model, Vehicle.id)
    ).all()
    services = db.session.scalars(
        select(Service)
        .where(Service.is_active.is_(True))
        .order_by(Service.price, Service.name)
    ).all()
    locations = db.session.execute(
        select(Lga, State)
        .join(State, Lga.state_id == State.id)
        .order_by(State.name, Lga.name)
    ).all()
    form_data = {
        "vehicle_id": "",
        "service_id": "",
        "lga_id": "",
        "address": "",
        "scheduled_at": "",
        "notes": "",
    }

    if request.method == "POST":
        form_data = {
            "vehicle_id": request.form.get("vehicle_id", "").strip(),
            "service_id": request.form.get("service_id", "").strip(),
            "lga_id": request.form.get("lga_id", "").strip(),
            "address": request.form.get("address", "").strip(),
            "scheduled_at": request.form.get("scheduled_at", "").strip(),
            "notes": request.form.get("notes", "").strip(),
        }
        errors = []
        vehicle = None
        service = None
        lga = None
        scheduled_at = None

        try:
            vehicle_id = int(form_data["vehicle_id"])
        except ValueError:
            errors.append("Choose one of your saved vehicles.")
        else:
            vehicle = db.session.scalar(
                select(Vehicle).where(
                    Vehicle.id == vehicle_id,
                    Vehicle.user_id == customer_id,
                )
            )
            if vehicle is None:
                errors.append("Choose one of your saved vehicles.")

        try:
            service_id = int(form_data["service_id"])
        except ValueError:
            errors.append("Choose an available wash package.")
        else:
            service = db.session.scalar(
                select(Service).where(
                    Service.id == service_id,
                    Service.is_active.is_(True),
                )
            )
            if service is None:
                errors.append("Choose an available wash package.")

        try:
            lga_id = int(form_data["lga_id"])
        except ValueError:
            errors.append("Choose your service location.")
        else:
            lga = db.session.get(Lga, lga_id)
            if lga is None:
                errors.append("Choose a valid service location.")

        if not form_data["address"] or len(form_data["address"]) > 255:
            errors.append("Enter the wash address (up to 255 characters).")
        if len(form_data["notes"]) > 500:
            errors.append("Keep booking notes to 500 characters or fewer.")

        try:
            scheduled_at = datetime.strptime(
                form_data["scheduled_at"], "%Y-%m-%dT%H:%M"
            )
        except ValueError:
            errors.append("Choose a valid preferred date and time.")
        else:
            if scheduled_at <= datetime.now():
                errors.append("Choose a preferred date and time in the future.")

        if not errors:
            if service.price <= 0:
                errors.append("This wash package cannot be booked right now.")

        if not errors:
            booking = Booking(
                customer_id=customer_id,
                vehicle_id=vehicle.id,
                service_id=service.id,
                lga_id=lga.id,
                address=form_data["address"],
                scheduled_at=scheduled_at,
                price=service.price,
                status="pending",
                notes=form_data["notes"] or None,
            )
            db.session.add(booking)
            db.session.commit()
            customer = db.session.get(User, customer_id)
            try:
                payment = create_payment_attempt(booking, customer)
            except PaystackError as error:
                current_app.logger.exception(
                    "Could not initialize Paystack checkout for booking %s (%s).",
                    booking.id,
                    error.code,
                )
                flash(
                    "Your booking was saved, but payment could not be started. Retry from My bookings.",
                    "error",
                )
                return redirect(url_for("customer.bookings"))
            return redirect(payment.authorization_url)

        for error in errors:
            flash(error, "error")

    return render_template(
        "customer/new_booking.html",
        vehicles=vehicles,
        services=services,
        locations=locations,
        form_data=form_data,
        minimum_datetime=(datetime.now() + timedelta(minutes=1)).strftime(
            "%Y-%m-%dT%H:%M"
        ),
    )


@bp.post("/bookings/<int:booking_id>/pay")
@require_role("customer")
def pay_for_booking(booking_id):
    booking = db.session.scalar(
        select(Booking)
        .where(
            Booking.id == booking_id,
            Booking.customer_id == session["user_id"],
        )
        .with_for_update()
    )
    if booking is None:
        abort(404)
    if booking.status != "pending":
        flash("Only pending bookings can start or retry payment.", "error")
        return redirect(url_for("customer.bookings"))
    if db.session.scalar(
        select(BookingSettlement.id).where(
            BookingSettlement.booking_id == booking.id
        )
    ):
        flash("This booking has already been paid.", "success")
        return redirect(url_for("customer.bookings"))

    customer = db.session.get(User, session["user_id"])
    try:
        payment = create_payment_attempt(booking, customer)
    except (PaystackError, ValueError) as error:
        current_app.logger.exception(
            "Could not create Paystack checkout for booking %s.", booking.id
        )
        flash(
            "We couldn't start payment. Please check your booking and try again.",
            "error",
        )
        return redirect(url_for("customer.bookings"))
    return redirect(payment.authorization_url)


@bp.get("/payments/paystack/callback")
def payment_callback():
    reference = request.args.get("reference") or request.args.get("trxref")
    if not reference or len(reference) > 100:
        abort(400)
    payment = db.session.scalar(
        select(Payment).where(Payment.reference == reference)
    )
    if payment is None:
        abort(404)
    try:
        transaction = verify_transaction(reference)
        payment, settlement = verify_and_record_payment(payment.id, transaction)
    except PaystackError as error:
        current_app.logger.exception(
            "Paystack transaction verification failed (%s).", error.code
        )
        flash(
            "We couldn't confirm payment yet. Check My bookings before retrying.",
            "error",
        )
        return redirect(url_for("customer.bookings"))

    if payment.status == "success" and settlement is not None:
        if payment.booking.status == "cancelled":
            try:
                create_refund(
                    booking=payment.booking,
                    settlement=settlement,
                    amount=money(settlement.gross_amount),
                    reason="Customer cancellation after payment completion",
                    requested_by_user_id=payment.booking.customer_id,
                    idempotency_key=f"late-charge:{payment.id}",
                )
            except (PaystackError, ValueError):
                current_app.logger.exception(
                    "Could not refund payment for cancelled booking %s.",
                    payment.booking_id,
                )
                flash(
                    "Payment was received for a cancelled booking. Refund review is required.",
                    "error",
                )
            else:
                flash(
                    "Payment was received after cancellation; a full refund has been started.",
                    "info",
                )
        else:
            flash(
                "Payment verified. Your wash request is now available to matching washers.",
                "success",
            )
    elif payment.status in {"failed", "abandoned"}:
        flash("Payment was not completed. You can try again from My bookings.", "error")
    else:
        flash("Payment is still being processed. Check My bookings shortly.", "info")
    return redirect(url_for("customer.bookings"))


@bp.post("/payments/paystack/webhook")
@csrf.exempt
def paystack_webhook():
    payload = request.get_data()
    try:
        valid_signature = verify_webhook_signature(
            payload, request.headers.get("X-Paystack-Signature")
        )
    except PaystackError:
        current_app.logger.exception("Paystack webhook secret is unavailable.")
        abort(500)
    if not valid_signature:
        abort(401)
    try:
        event = json.loads(payload)
    except (UnicodeDecodeError, json.JSONDecodeError):
        abort(400)
    if not isinstance(event, dict):
        abort(400)
    try:
        handle_webhook(payload, event)
    except PaystackError as error:
        current_app.logger.exception(
            "Paystack webhook processing failed (%s).", error.code
        )
        abort(502)
    except ValueError:
        abort(400)
    return "", 200


@bp.get("/bookings")
@require_role("customer")
def bookings():
    now = datetime.now()
    customer_bookings = db.session.scalars(
        select(Booking)
        .options(
            joinedload(Booking.service),
            joinedload(Booking.vehicle),
            joinedload(Booking.lga).joinedload(Lga.state),
            joinedload(Booking.washer).joinedload(WasherProfile.user),
        )
        .where(Booking.customer_id == session["user_id"])
        .order_by(Booking.scheduled_at.desc(), Booking.id.desc())
    ).all()
    cancellable_booking_ids = {
        booking.id
        for booking in customer_bookings
        if booking.status in {"pending", "accepted", "arrived"}
    }
    payment_status_by_booking = {}
    paid_booking_ids = set()
    refund_status_by_booking = {}
    if customer_bookings:
        payments = db.session.scalars(
            select(Payment)
            .where(
                Payment.booking_id.in_(
                    booking.id for booking in customer_bookings
                )
            )
            .order_by(Payment.created_at.desc(), Payment.id.desc())
        ).all()
        for payment in payments:
            if payment.status == "success":
                payment_status_by_booking[payment.booking_id] = "paid"
                paid_booking_ids.add(payment.booking_id)
            else:
                payment_status_by_booking.setdefault(
                    payment.booking_id, payment.status
                )
        refunds = db.session.scalars(
            select(Refund)
            .where(Refund.booking_id.in_([booking.id for booking in customer_bookings]))
            .order_by(Refund.created_at.desc(), Refund.id.desc())
        ).all()
        for refund in refunds:
            refund_status_by_booking.setdefault(
                refund.booking_id, (refund.status, refund.amount)
            )
    return render_template(
        "customer/bookings.html",
        bookings=customer_bookings,
        cancellable_booking_ids=cancellable_booking_ids,
        payment_status_by_booking=payment_status_by_booking,
        paid_booking_ids=paid_booking_ids,
        refund_status_by_booking=refund_status_by_booking,
    )


@bp.post("/bookings/<int:booking_id>/cancel")
@require_role("customer")
def cancel_booking(booking_id):
    booking = db.session.scalar(
        select(Booking)
        .where(
            Booking.id == booking_id,
            Booking.customer_id == session["user_id"],
        )
        .with_for_update()
    )
    if booking is None:
        flash("That booking could not be found.", "error")
        return redirect(url_for("customer.bookings"))
    elif booking.status not in {"pending", "accepted", "arrived"}:
        flash(
            "This booking can no longer be cancelled automatically. Contact support for a review.",
            "error",
        )
        return redirect(url_for("customer.bookings"))

    settlement = db.session.scalar(
        select(BookingSettlement)
        .where(BookingSettlement.booking_id == booking.id)
        .with_for_update()
    )
    was_arrived = booking.status == "arrived"
    booking.status = "cancelled"
    if settlement is not None and was_arrived:
        settlement.callout_fee_paid = _callout_fee(settlement.gross_amount)
    db.session.commit()

    if settlement is None:
        flash("Your unpaid wash request has been cancelled.", "success")
        return redirect(url_for("customer.bookings"))

    refund_amount = money(
        settlement.gross_amount - settlement.callout_fee_paid
    )
    try:
        refund = create_refund(
            booking=booking,
            settlement=settlement,
            amount=refund_amount,
            reason=(
                "Customer cancellation after washer arrival"
                if was_arrived
                else "Customer cancellation before washer arrival"
            ),
            requested_by_user_id=session["user_id"],
            idempotency_key=f"customer-cancel:{booking.id}",
        )
    except (PaystackError, ValueError):
        current_app.logger.exception(
            "Could not start refund for cancelled booking %s.", booking.id
        )
        flash(
            "Your booking is cancelled, but its refund needs administrator review.",
            "error",
        )
    else:
        if refund.status == "queued":
            flash(
                "Your cancellation was recorded. The refund is queued until Paystack has sufficient balance.",
                "info",
            )
        elif refund.status in {"pending", "success"}:
            if was_arrived:
                flash(
                    "Your booking is cancelled. The refund, less the agreed washer call-out fee, has been started.",
                    "success",
                )
            else:
                flash("Your cancellation and full refund have been started.", "success")
        else:
            flash(
                "Your booking is cancelled, but the refund requires administrator review.",
                "error",
            )
    return redirect(url_for("customer.bookings"))
