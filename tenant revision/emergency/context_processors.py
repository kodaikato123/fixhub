from .models import EmergencyReport

def emergency_context(request):
    if request.user.is_authenticated:
        emergency_count = EmergencyReport.objects.filter(status='active').count()
        return {'emergency_count': emergency_count}
    return {'emergency_count': 0}
