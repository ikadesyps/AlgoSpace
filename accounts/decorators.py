from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from functools import wraps

def role_required(required_role):
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if request.user.role != required_role:
                return redirect('role_redirect')
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator
