from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from accounts.models import User


def reader_required(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if request.user.role != User.Role.READER:
            raise PermissionDenied("Esta área é exclusiva para leitores.")
        return view(request, *args, **kwargs)

    return wrapped
