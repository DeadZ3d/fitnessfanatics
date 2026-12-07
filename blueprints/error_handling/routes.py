import logging

from flask import Blueprint, render_template
from werkzeug.exceptions import HTTPException

error_bp = Blueprint('error', __name__)
logger = logging.getLogger(__name__)


@error_bp.app_errorhandler(404)
def page_not_found(e):

    logger.warning('Page Not Found!: %s', e)

    return render_template('errors/404.html'), 404


@error_bp.app_errorhandler(Exception)
def handle_exception(e):

    if isinstance(e, HTTPException):
        return e

    logger.exception('Unexpected application error')

    return render_template('errors/500.html'), 500