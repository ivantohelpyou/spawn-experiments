"""
Custom error handling for REST API.

GREEN PHASE: Implements consistent error format for tests.
"""

from flask import jsonify
from werkzeug.exceptions import HTTPException


def api_abort(status_code, message):
    """
    Abort with consistent error format.

    Always returns: {'error': '...', 'message': '...'}
    """
    from werkzeug.exceptions import abort as werkzeug_abort
    from flask import current_app

    error_names = {
        400: 'Bad Request',
        403: 'Forbidden',
        404: 'Not Found',
        405: 'Method Not Allowed',
        409: 'Conflict',
        500: 'Internal Server Error'
    }

    error_name = error_names.get(status_code, 'Error')

    # Create response with our format
    response_data = {
        'error': error_name,
        'message': message
    }

    # Use Flask-RESTful's error format but with our custom fields
    from werkzeug.exceptions import HTTPException

    class CustomHTTPException(HTTPException):
        def __init__(self, response_data, status_code):
            super().__init__()
            self.code = status_code
            self.data = response_data

        def get_body(self, environ=None):
            return jsonify(self.data).get_data()

        def get_headers(self, environ=None):
            return [('Content-Type', 'application/json')]

    error = CustomHTTPException(response_data, status_code)
    raise error
