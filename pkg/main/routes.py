from flask import jsonify, render_template

from ..models import Service
from . import bp


@bp.get("/health")
def health_check():
    return jsonify(status="ok")


def _active_services():
    return (
        Service.query.filter_by(is_active=True)
        .order_by(Service.price.asc())
        .all()
    )


@bp.get("/")
def home():
    return render_template("main/index.html", services=_active_services())


@bp.get("/services")
def services():
    return render_template(
        "main/page.html",
        page="services",
        page_title="Services",
        page_description="Explore Wash2Go car wash packages and choose the right care for your car.",
        services=_active_services(),
    )


@bp.get("/about")
def about():
    return render_template(
        "main/page.html",
        page="about",
        page_title="About",
        page_description="Learn how Wash2Go makes arranging car care straightforward.",
    )


@bp.get("/how-it-works")
def how_it_works():
    return render_template(
        "main/page.html",
        page="how-it-works",
        page_title="How it works",
        page_description="See how to choose a package, request a time and follow your Wash2Go booking.",
    )


@bp.get("/contact")
def contact():
    return render_template(
        "main/page.html",
        page="contact",
        page_title="Contact",
        page_description="Get started with Wash2Go car care.",
    )
