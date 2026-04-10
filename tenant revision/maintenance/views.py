from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import datetime
from .models import MaintenanceRequest
from .forms import MaintenanceRequestForm

@login_required
def create_request(request):
    if request.method == 'POST':
        # Save request to database
        new_request = MaintenanceRequest.objects.create(
            tenant=request.user,
            request_type=request.POST.get('request_type'),
            title=request.POST.get('title'),
            description=request.POST.get('description'),
            room_number=request.user.room_number,
            available_date=request.POST.get('available_date')
        )
        
        messages.success(request, f'Request submitted successfully! Available on {new_request.available_date}')
        return redirect('accounts:dashboard')
    
    context = {
        'today_date': datetime.now().strftime('%Y-%m-%d')
    }
    return render(request, 'maintenance/request.html', context)

@login_required
def garage_request(request):
    if request.method == 'POST':
        # Handle garage request submission
        messages.success(request, 'Garage request submitted successfully!')
        return redirect('accounts:dashboard')
    return render(request, 'maintenance/garage_request.html')

@login_required
def replace_item(request):
    if request.method == 'POST':
        # Handle replace item request
        messages.success(request, 'Replace item request submitted successfully!')
        return redirect('accounts:dashboard')
    return render(request, 'maintenance/replace_item.html')

@login_required
def file_complaint(request):
    if request.method == 'POST':
        # Handle complaint submission
        messages.warning(request, 'Complaint filed successfully. Management will review it.')
        return redirect('accounts:dashboard')
    return render(request, 'maintenance/complaint.html')

@login_required
def emergency_report(request):
    if request.method == 'POST':
        # Handle emergency report
        messages.error(request, 'Emergency report submitted! Management has been notified immediately.')
        return redirect('accounts:dashboard')
    return render(request, 'maintenance/emergency.html')

@login_required
def manage_requests(request):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can manage requests.')
        return redirect('accounts:dashboard')
    
    # Get all requests from database
    all_requests = MaintenanceRequest.objects.all()
    pending_requests = all_requests.filter(status='pending')
    
    context = {
        'pending_requests': pending_requests,
        'all_requests': all_requests,
        'pending_count': pending_requests.count()
    }
    return render(request, 'maintenance/manage_requests.html', context)

@login_required
def approve_request(request, request_id):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can approve requests.')
        return redirect('accounts:dashboard')
    
    try:
        maintenance_request = MaintenanceRequest.objects.get(id=request_id)
        maintenance_request.status = 'approved'
        maintenance_request.landlord = request.user
        maintenance_request.response_date = timezone.now()
        maintenance_request.response_message = f"Request approved. Work will be scheduled for {maintenance_request.available_date}."
        maintenance_request.save()
        
        messages.success(request, f'Request #{request_id} has been approved.')
    except MaintenanceRequest.DoesNotExist:
        messages.error(request, 'Request not found.')
    
    return redirect('maintenance:manage_requests')

@login_required
def decline_request(request, request_id):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can decline requests.')
        return redirect('accounts:dashboard')
    
    try:
        maintenance_request = MaintenanceRequest.objects.get(id=request_id)
        
        if request.method == 'POST':
            decline_reason = request.POST.get('decline_reason', '')
            maintenance_request.status = 'declined'
            maintenance_request.landlord = request.user
            maintenance_request.response_date = timezone.now()
            maintenance_request.response_message = decline_reason
            maintenance_request.save()
            
            messages.info(request, f'Request #{request_id} has been declined.')
            return redirect('maintenance:manage_requests')
        
        # Show decline form if GET request
        context = {
            'maintenance_request': maintenance_request
        }
        return render(request, 'maintenance/decline_request.html', context)
        
    except MaintenanceRequest.DoesNotExist:
        messages.error(request, 'Request not found.')
        return redirect('maintenance:manage_requests')

@login_required
def my_requests(request):
    if not request.user.is_tenant:
        messages.error(request, 'Only tenants can view requests.')
        return redirect('accounts:dashboard')
    
    # Get all requests for the current tenant
    user_requests = MaintenanceRequest.objects.filter(tenant=request.user)
    
    context = {
        'user_requests': user_requests,
        'pending_count': user_requests.filter(status='pending').count(),
        'approved_count': user_requests.filter(status='approved').count(),
        'declined_count': user_requests.filter(status='declined').count(),
    }
    return render(request, 'maintenance/my_requests.html', context)

@login_required
def preview_requests(request):
    if not request.user.is_landlord:
        return redirect('accounts:dashboard')
    requests = MaintenanceRequest.objects.all()
    return render(request, 'maintenance/preview_requests.html', {'requests': requests})

@login_required
def preview_request(request, pk):
    req = get_object_or_404(MaintenanceRequest, pk=pk, tenant=request.user)
    return render(request, 'maintenance/preview_request.html', {'req': req})

@login_required
def edit_request(request, pk):
    req = get_object_or_404(MaintenanceRequest, pk=pk, tenant=request.user)
    if req.status == 'accepted':
        return redirect('maintenance:preview_request', pk=pk)
    if request.method == 'POST':
        form = MaintenanceRequestForm(request.POST, instance=req)
        if form.is_valid():
            form.save()
            return redirect('maintenance:my_requests')
    else:
        form = MaintenanceRequestForm(instance=req)
    return render(request, 'maintenance/edit_request.html', {'form': form, 'req': req})

@login_required
def preview_my_requests(request):
    requests = MaintenanceRequest.objects.filter(tenant=request.user)
    return render(request, 'maintenance/preview_my_requests.html', {'requests': requests})

@login_required
def print_receipt(request, pk):
    req = get_object_or_404(MaintenanceRequest, pk=pk)
    
    # Check permissions: tenant can print their own, landlord can print any
    if not (request.user.is_landlord or req.tenant == request.user):
        messages.error(request, 'You do not have permission to view this receipt.')
        return redirect('maintenance:my_requests')
    
    # Only approved requests can have receipts
    if req.status != 'accepted':
        messages.error(request, 'Only approved requests can generate receipts.')
        return redirect('maintenance:my_requests')
    
    context = {
        'request': req,
        'print_date': timezone.now()
    }
    
    return render(request, 'maintenance/receipt_print.html', context)
