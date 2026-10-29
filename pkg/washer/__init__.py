from flask import Blueprint


bp = Blueprint("washer", __name__)

from . import routes
