from .models import Warning

def warning_context(request):
    if request.user.is_authenticated and request.user.is_tenant:
        # Get unread warnings for the tenant (we can add a read status later)
        warning_count = request.user.warnings_received.count()
        return {'tenant_warning_count': warning_count}
    return {'tenant_warning_count': 0}
