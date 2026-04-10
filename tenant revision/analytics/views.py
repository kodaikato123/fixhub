from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.utils import timezone
from datetime import datetime, timedelta
from django.http import JsonResponse
from reports.models import Report
from accounts.models import User

@login_required
def system_analytics(request):
    if not request.user.is_landlord:
        return redirect('accounts:dashboard')
    
    # Get filter parameters
    period = request.GET.get('period', 'daily')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    # Set date range based on period
    today = timezone.now().date()
    if period == 'daily':
        start_date = today - timedelta(days=30)
        end_date = today
        date_format = '%Y-%m-%d'
    elif period == 'weekly':
        start_date = today - timedelta(weeks=12)
        end_date = today
        date_format = '%Y-W%U'
    elif period == 'yearly':
        start_date = today - timedelta(days=365)
        end_date = today
        date_format = '%Y'
    else:
        start_date = datetime.strptime(date_from, '%Y-%m-%d').date() if date_from else today - timedelta(days=30)
        end_date = datetime.strptime(date_to, '%Y-%m-%d').date() if date_to else today
        date_format = '%Y-%m-%d'
    
    # Generate analytics data
    reports_data = Report.objects.filter(date_posted__date__range=[start_date, end_date])
    
    try:
        from maintenance.models import MaintenanceRequest
        maintenance_data = MaintenanceRequest.objects.filter(created_at__date__range=[start_date, end_date])
    except ImportError:
        maintenance_data = Report.objects.none()
    
    try:
        from emergency.models import EmergencyReport
        emergency_data = EmergencyReport.objects.filter(reported_at__date__range=[start_date, end_date])
    except ImportError:
        emergency_data = Report.objects.none()
    
    analytics = {
        'total_reports': reports_data.count(),
        'pending_reports': reports_data.filter(status='pending').count(),
        'ongoing_reports': reports_data.filter(status='ongoing').count(),
        'completed_reports': reports_data.filter(status='done').count(),
        'archived_reports': reports_data.filter(is_archived=True).count(),
        'total_maintenance': maintenance_data.count(),
        'total_tenants': User.objects.filter(role='tenant').count(),
        'active_tenants': User.objects.filter(role='tenant', is_checked_in=True).count(),
        'blocked_tenants': User.objects.filter(role='tenant', is_blocked=True).count(),
        'total_emergencies': emergency_data.count(),
    }
    
    # Chart data for graphs
    chart_data = []
    current_date = start_date
    while current_date <= end_date:
        if period == 'daily':
            day_reports = reports_data.filter(date_posted__date=current_date)
            chart_data.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'reports': day_reports.count(),
                'completed': day_reports.filter(status='done').count()
            })
            current_date += timedelta(days=1)
        elif period == 'weekly':
            week_start = current_date - timedelta(days=current_date.weekday())
            week_end = week_start + timedelta(days=6)
            week_reports = reports_data.filter(date_posted__date__range=[week_start, week_end])
            chart_data.append({
                'date': f"Week {week_start.strftime('%U')}",
                'reports': week_reports.count(),
                'completed': week_reports.filter(status='done').count()
            })
            current_date += timedelta(days=7)
        else:  # yearly
            break
    
    context = {
        'analytics': analytics,
        'chart_data': chart_data,
        'period': period,
        'start_date': start_date,
        'end_date': end_date,
        'date_from': date_from,
        'date_to': date_to,
    }
    
    return render(request, 'analytics/system_analytics.html', context)
