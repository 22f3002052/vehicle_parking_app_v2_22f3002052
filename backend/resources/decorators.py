"""
Custom authentication decorators for Flask-Security routes.
"""
from functools import wraps
from flask_security import auth_required, roles_required, roles_accepted, current_user
from flask import jsonify


def admin_required():
    """
    Decorator that requires user to be authenticated AND have admin role.
    Combines @auth_required() and @roles_required('admin').
    """
    def decorator(f):
        @wraps(f)
        @auth_required()
        @roles_required('admin')
        def decorated_function(*args, **kwargs):
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def user_or_admin_required():
    """
    Decorator that requires user to be authenticated and have either user or admin role.
    """
    def decorator(f):
        @wraps(f)
        @auth_required()
        @roles_accepted('user', 'admin')
        def decorated_function(*args, **kwargs):
            return f(*args, **kwargs)
        return decorated_function
    return decorator
