from django.shortcuts import redirect
from django.urls import reverse

class BlockedTenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Allow blocked tenants to access logout and blocked page
        allowed_paths = [
            reverse('accounts:blocked_tenant'),
            reverse('accounts:logout'),
        ]
        if (
            request.user.is_authenticated and
            hasattr(request.user, 'is_tenant') and
            request.user.is_tenant and
            request.user.is_blocked and
            request.path not in allowed_paths and
            not request.path.startswith('/static/') and
            not request.path.startswith('/media/')
        ):
            return redirect('accounts:blocked_tenant')
        return self.get_response(request)
