from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils.dateparse import parse_date
from datetime import datetime, timedelta
from django.utils import timezone
from django.db.models import Q
from .models import Report
from .forms import ReportCreateForm, ReportUpdateForm, CounterOfferForm

@login_required
def create_report(request):
    if not request.user.is_tenant:
        messages.error(request, "Only tenants can create reports.")
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = ReportCreateForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)
            report.tenant = request.user
            report.room_number = request.user.room_number
            report.save()
            messages.success(request, 'Report submitted successfully!')
            return redirect('accounts:dashboard')
    else:
        form = ReportCreateForm()
    
    return render(request, 'reports/create_report.html', {'form': form})

@login_required
def report_list(request):
    # Enhanced filters
    status_filter = request.GET.get('status')
    tenant_filter = request.GET.get('tenant')
    room_filter = request.GET.get('room')
    price_range = request.GET.get('price_range')
    date_filter = request.GET.get('date_filter')
    time_period = request.GET.get('time_period', 'all')  # New: daily, weekly, monthly, all
    archived = request.GET.get('archived', 'false')
    
    # Base queryset
    if archived == 'true':
        reports = Report.objects.filter(is_archived=True)
    else:
        reports = Report.objects.filter(is_archived=False)
    
    # Apply enhanced filters
    if status_filter and status_filter != 'all':
        reports = reports.filter(status=status_filter)
    
    if tenant_filter:
        reports = reports.filter(
            Q(tenant__username__icontains=tenant_filter) |
            Q(tenant__first_name__icontains=tenant_filter) |
            Q(tenant__last_name__icontains=tenant_filter)
        )
    
    if room_filter:
        reports = reports.filter(room_number__icontains=room_filter)
    
    if price_range:
        if price_range == 'low':
            reports = reports.filter(price__lt=1000)
        elif price_range == 'medium':
            reports = reports.filter(price__gte=1000, price__lt=5000)
        elif price_range == 'high':
            reports = reports.filter(price__gte=5000)
        elif price_range == 'negotiated':
            reports = reports.filter(counter_offer__isnull=False)
    
    if date_filter:
        if date_filter == 'today':
            reports = reports.filter(date_posted__date=timezone.now().date())
        elif date_filter == 'week':
            week_ago = timezone.now() - timedelta(days=7)
            reports = reports.filter(date_posted__gte=week_ago)
        elif date_filter == 'month':
            month_ago = timezone.now() - timedelta(days=30)
            reports = reports.filter(date_posted__gte=month_ago)
    
    # Apply time period filter (new feature)
    if time_period:
        if time_period == 'daily':
            # Today's reports
            reports = reports.filter(date_posted__date=timezone.now().date())
        elif time_period == 'weekly':
            # Last 7 days
            week_ago = timezone.now() - timedelta(days=7)
            reports = reports.filter(date_posted__gte=week_ago)
        elif time_period == 'monthly':
            # Last 30 days
            month_ago = timezone.now() - timedelta(days=30)
            reports = reports.filter(date_posted__gte=month_ago)
        # 'all' shows everything
    
    # Order reports
    sort_by = request.GET.get('sort', 'date_posted')
    order = request.GET.get('order', 'desc')
    if order == 'desc':
        sort_by = f'-{sort_by}'
    reports = reports.order_by(sort_by)
    
    # Calculate statistics based on filtered reports
    total_reports = reports.count()
    pending_reports = reports.filter(status='pending').count()
    ongoing_reports = reports.filter(status='ongoing').count()
    completed_reports = reports.filter(status='done').count()
    
    # Pagination and context
    context = {
        'reports': reports,
        'status_filter': status_filter,
        'tenant_filter': tenant_filter,
        'room_filter': room_filter,
        'price_range': price_range,
        'date_filter': date_filter,
        'time_period': time_period,
        'archived': archived,
        'current_sort': request.GET.get('sort', 'date_posted'),
        'current_order': order,
        'is_archived_view': archived == 'true',
        'total_reports': total_reports,
        'pending_reports': pending_reports,
        'ongoing_reports': ongoing_reports,
        'completed_reports': completed_reports,
    }
    
    return render(request, 'reports/report_list.html', context)

@login_required
def update_report(request, report_id):
    if not request.user.is_landlord:
        messages.error(request, "Only landlords can update reports.")
        return redirect('accounts:dashboard')
    
    report = get_object_or_404(Report, id=report_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'decline_counter_offer':
            # Handle counter offer decline
            report.counter_offer_declined = True
            report.decline_reason = request.POST.get('decline_reason', '')
            report.decline_date = timezone.now()
            report.save()
            
            messages.success(request, 'Counter offer has been declined.')
            
            # Return JSON response for AJAX
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'message': 'Counter offer declined successfully'})
            
            return redirect('reports:update_report', pk=report.id)
        
        form = ReportUpdateForm(request.POST, instance=report)
        if form.is_valid():
            updated_report = form.save(commit=False)
            updated_report.landlord = request.user
            
            # Only allow status updates if price is accepted
            if report.price_accepted:
                # Keep the original price, only update status
                updated_report.price = report.price
            
            updated_report.save()
            messages.success(request, 'Report updated successfully!')
            return redirect('reports:report_list')
    else:
        form = ReportUpdateForm(instance=report)
    
    return render(request, 'reports/update_report.html', {'form': form, 'report': report})

@login_required
def counter_offer(request, report_id):
    if not request.user.is_tenant:
        messages.error(request, "Only tenants can make counter offers.")
        return redirect('accounts:dashboard')
    
    report = get_object_or_404(Report, id=report_id, tenant=request.user)
    
    if request.method == 'POST':
        # When new counter offer is submitted, reset decline status
        report.counter_offer_declined = False
        report.decline_reason = ''
        report.decline_date = None
        
        form = CounterOfferForm(request.POST, instance=report)
        if form.is_valid():
            form.save()
            messages.success(request, 'Counter offer submitted successfully!')
            return redirect('reports:report_list')
    else:
        form = CounterOfferForm(instance=report)
    
    return render(request, 'reports/counter_offer.html', {'form': form, 'report': report})

@login_required
def accept_price(request, report_id):
    report = get_object_or_404(Report, id=report_id)
    
    if request.user.is_tenant and report.tenant == request.user:
        report.price_accepted = True
        report.save()
        messages.success(request, 'Price accepted! Landlord can now update the status.')
    elif request.user.is_landlord:
        # Landlord accepting tenant's counter offer
        if report.counter_offer:
            report.price = report.counter_offer
            report.counter_offer = None
            report.price_accepted = True
            report.save()
            messages.success(request, 'Counter offer accepted!')
    
    return redirect('reports:report_list')

@login_required
def delete_report_image(request, report_id):
    if request.method == 'POST':
        report = get_object_or_404(Report, id=report_id, tenant=request.user)
        if report.image:
            report.image.delete()
            report.save()
            return JsonResponse({'success': True})
    return JsonResponse({'success': False})

@login_required
def report_chat(request, pk):
    """Create or join a chat room for a specific report"""
    report = get_object_or_404(Report, pk=pk)
    
    # Check if user is involved in this report
    if request.user != report.tenant and request.user != report.landlord:
        messages.error(request, 'You are not authorized to access this chat.')
        return redirect('reports:report_list')
    
    # Import chat models
    try:
        from chat.models import ChatRoom, Message
        
        # Create or get report-specific chat room
        room_name = f'report-{pk}'
        room, created = ChatRoom.objects.get_or_create(
            name=room_name,
            defaults={
                'description': f'Discussion about Report #{pk} - {report.problem_description[:50]}',
                'is_private': True,
                'created_by': request.user
            }
        )
        
        # Add both tenant and landlord to the room
        if report.tenant:
            room.members.add(report.tenant)
        if report.landlord:
            room.members.add(report.landlord)
        
        return redirect('chat:room', room_name=room_name)
        
    except ImportError:
        messages.error(request, 'Chat feature is not available.')
        return redirect('reports:report_list')

@login_required
def print_report(request, pk):
    report = get_object_or_404(Report, pk=pk)
    
    # Check permissions: tenant/landlord can print their own reports
    if not (request.user == report.tenant or request.user == report.landlord or request.user.is_landlord):
        messages.error(request, 'You do not have permission to view this report.')
        return redirect('reports:report_list')
    
    context = {
        'report': report,
        'print_date': timezone.now()
    }
    
    return render(request, 'reports/report_print.html', context)

@login_required
def print_receipt(request, pk):
    report = get_object_or_404(Report, pk=pk)
    
    context = {
        'report': report,
        'print_date': timezone.now()
    }
    
    return render(request, 'reports/receipt_print.html', context)

@login_required
def archived_reports(request):
    """View for displaying archived reports with filtering and statistics"""
    if not request.user.is_landlord:
        messages.error(request, "Only landlords can view archived reports.")
        return redirect('reports:report_list')
    
    # Enhanced filters for archived reports
    status_filter = request.GET.get('status')
    tenant_filter = request.GET.get('tenant')
    room_filter = request.GET.get('room')
    date_filter = request.GET.get('date_filter')
    
    reports = Report.objects.filter(is_archived=True)
    
    # Apply filters
    if status_filter and status_filter != 'all':
        reports = reports.filter(status=status_filter)
    
    if tenant_filter:
        reports = reports.filter(
            Q(tenant__username__icontains=tenant_filter) |
            Q(tenant__first_name__icontains=tenant_filter) |
            Q(tenant__last_name__icontains=tenant_filter)
        )
    
    if room_filter:
        reports = reports.filter(room_number__icontains=room_filter)
    
    if date_filter:
        if date_filter == 'today':
            reports = reports.filter(archived_at__date=timezone.now().date())
        elif date_filter == 'week':
            week_ago = timezone.now() - timedelta(days=7)
            reports = reports.filter(archived_at__gte=week_ago)
        elif date_filter == 'month':
            month_ago = timezone.now() - timedelta(days=30)
            reports = reports.filter(archived_at__gte=month_ago)
    
    # Order reports
    reports = reports.order_by('-archived_at')
    
    # Calculate statistics
    total_archived = reports.count()
    pending_archived = reports.filter(status='pending').count()
    ongoing_archived = reports.filter(status='ongoing').count()
    completed_archived = reports.filter(status='done').count()
    
    context = {
        'reports': reports,
        'is_archived_view': True,
        'status_filter': status_filter,
        'tenant_filter': tenant_filter,
        'room_filter': room_filter,
        'date_filter': date_filter,
        'total_archived': total_archived,
        'pending_archived': pending_archived,
        'ongoing_archived': ongoing_archived,
        'completed_archived': completed_archived,
    }
    return render(request, 'reports/archived_reports.html', context)

@login_required
def archive_report(request, pk):
    """Archive a report - only landlords can archive"""
    report = get_object_or_404(Report, pk=pk)
    
    if not request.user.is_landlord:
        messages.error(request, "Only landlords can archive reports.")
        return redirect('reports:report_list')
    
    if request.method == 'POST':
        if report.is_archived:
            messages.warning(request, f'Report #{report.id} is already archived.')
        else:
            report.archive(request.user)
            messages.success(request, f'Report #{report.id} has been archived successfully.')
        return redirect('reports:report_list')
    
    # GET request - show confirmation page
    context = {'report': report}
    return render(request, 'reports/archive_confirm.html', context)

@login_required
def unarchive_report(request, pk):
    """Unarchive a report - only landlords can unarchive"""
    report = get_object_or_404(Report, pk=pk)
    
    if not request.user.is_landlord:
        messages.error(request, "Only landlords can unarchive reports.")
        return redirect('reports:archived_reports')
    
    if request.method == 'POST':
        if not report.is_archived:
            messages.warning(request, f'Report #{report.id} is not archived.')
        else:
            report.is_archived = False
            report.archived_at = None
            report.archived_by = None
            report.save()
            messages.success(request, f'Report #{report.id} has been restored to active reports.')
        return redirect('reports:archived_reports')
    
    # GET request - show confirmation page
    context = {'report': report}
    return render(request, 'reports/unarchive_confirm.html', context)

@login_required
def bulk_archive_reports(request):
    """Bulk archive multiple reports at once"""
    if not request.user.is_landlord:
        messages.error(request, "Only landlords can archive reports.")
        return redirect('reports:report_list')
    
    if request.method == 'POST':
        report_ids = request.POST.getlist('report_ids')
        
        if not report_ids:
            messages.error(request, 'No reports selected for archiving.')
            return redirect('reports:report_list')
        
        archived_count = 0
        for report_id in report_ids:
            try:
                report = Report.objects.get(pk=report_id, is_archived=False)
                report.archive(request.user)
                archived_count += 1
            except Report.DoesNotExist:
                continue
        
        if archived_count > 0:
            messages.success(request, f'{archived_count} report(s) archived successfully.')
        else:
            messages.warning(request, 'No reports were archived.')
    
    return redirect('reports:report_list')

@login_required
def negotiate_terms(request, pk):
    report = get_object_or_404(Report, pk=pk)
    
    # Check permissions
    if not (request.user == report.tenant or request.user == report.landlord):
        return redirect('reports:report_list')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        terms = request.POST.get('terms')
        comment = request.POST.get('comment')
        
        if action == 'propose':
            report.negotiation_terms = terms
            report.terms_accepted = False
            report.terms_declined = False
            report.add_negotiation_entry(request.user, 'propose', terms, comment)
            messages.success(request, 'Negotiation terms proposed successfully.')
        
        elif action == 'accept':
            report.terms_accepted = True
            report.terms_declined = False
            report.add_negotiation_entry(request.user, 'accept', None, comment)
            messages.success(request, 'Terms accepted successfully.')
        
        elif action == 'decline':
            report.terms_declined = True
            report.terms_accepted = False
            report.add_negotiation_entry(request.user, 'decline', None, comment)
            messages.success(request, 'Terms declined.')
        
        report.save()
    
    return redirect('reports:report_detail', pk=pk)

@login_required
def create_combined(request):
    """Combined page for creating reports or maintenance requests"""
    if not request.user.is_tenant:
        return redirect('reports:report_list')
    
    if request.method == 'POST':
        submission_type = request.POST.get('submission_type')
        
        if submission_type == 'report':
            # Create Report
            description = request.POST.get('description')
            room_number = request.POST.get('room_number')
            image = request.FILES.get('image')
            
            if description and room_number:
                report = Report.objects.create(
                    tenant=request.user,
                    problem_description=description,
                    room_number=room_number,
                    image=image,
                    status='pending'
                )
                messages.success(request, f'Report submitted successfully! Report ID: #{report.id}')
                return redirect('reports:report_list')
            else:
                messages.error(request, 'Please fill in all required fields for the report.')
        
        elif submission_type == 'maintenance_request':
            # Create Maintenance Request
            try:
                from maintenance.models import MaintenanceRequest
                
                title = request.POST.get('title')
                description = request.POST.get('description')
                room_number = request.POST.get('room_number')
                request_type = request.POST.get('request_type', 'repair')
                available_date = request.POST.get('available_date')
                
                if title and description and room_number:
                    maintenance_request = MaintenanceRequest.objects.create(
                        tenant=request.user,
                        title=title,
                        description=description,
                        room_number=room_number,
                        request_type=request_type,
                        available_date=available_date,
                        status='pending'
                    )
                    messages.success(request, f'Maintenance request "{title}" submitted successfully! Request ID: #{maintenance_request.id}')
                    return redirect('maintenance:my_requests')
                else:
                    messages.error(request, 'Please fill in all required fields for the maintenance request.')
            except ImportError:
                messages.error(request, 'Maintenance request system is not available.')
    
    context = {
        'user_room_number': getattr(request.user, 'room_number', ''),
    }
    
    return render(request, 'reports/create_combined.html', context)
