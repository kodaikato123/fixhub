from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Warning, Appeal
from .forms import WarningForm, AppealForm
from accounts.models import User

@login_required
def issue_warning(request, tenant_id):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can issue warnings.')
        return redirect('accounts:dashboard')
    
    tenant = get_object_or_404(User, id=tenant_id, role='tenant')
    
    if request.method == 'POST':
        form = WarningForm(request.POST)
        if form.is_valid():
            warning = form.save(commit=False)
            warning.tenant = tenant
            warning.issued_by = request.user
            warning.save()
            
            # Check if tenant should be blocked
            if tenant.should_be_blocked():
                tenant.is_blocked = True
                tenant.blocked_at = timezone.now()
                tenant.blocked_reason = f"Received {tenant.warning_count} warnings"
                tenant.save()
                messages.warning(request, f'{tenant.username} has been blocked due to 3+ warnings.')
            else:
                messages.success(request, f'Warning issued to {tenant.username}.')
            
            return redirect('tenant_warnings:tenant_warnings', tenant_id=tenant.id)
    else:
        form = WarningForm()
    
    context = {
        'form': form,
        'tenant': tenant,
        'warning_count': tenant.warning_count
    }
    return render(request, 'tenant_warnings/issue_warning.html', context)

@login_required
def tenant_warnings(request, tenant_id):
    if not request.user.is_landlord:
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    
    tenant = get_object_or_404(User, id=tenant_id, role='tenant')
    tenant_warnings = tenant.warnings_received.all()
    
    context = {
        'tenant': tenant,
        'warnings': tenant_warnings,
        'warning_count': tenant_warnings.count()
    }
    return render(request, 'tenant_warnings/tenant_warnings.html', context)

@login_required
def submit_appeal(request):
    if not request.user.is_blocked:
        messages.info(request, 'Your account is not blocked.')
        return redirect('accounts:dashboard')
    
    # Check if user already has a pending appeal
    existing_appeal = Appeal.objects.filter(tenant=request.user, status='pending').first()
    if existing_appeal:
        messages.info(request, 'You already have a pending appeal.')
        return render(request, 'tenant_warnings/appeal_status.html', {'appeal': existing_appeal})
    
    if request.method == 'POST':
        form = AppealForm(request.POST)
        if form.is_valid():
            appeal = form.save(commit=False)
            appeal.tenant = request.user
            appeal.save()
            messages.success(request, 'Your appeal has been submitted and is under review.')
            return render(request, 'tenant_warnings/appeal_status.html', {'appeal': appeal})
    else:
        form = AppealForm()
    
    context = {
        'form': form,
        'warnings': request.user.warnings_received.all()
    }
    return render(request, 'tenant_warnings/submit_appeal.html', context)

@login_required
def manage_appeals(request):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can manage appeals.')
        return redirect('accounts:dashboard')
    
    appeals = Appeal.objects.all()
    return render(request, 'tenant_warnings/manage_appeals.html', {'appeals': appeals})

@login_required
def review_appeal(request, appeal_id):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can review appeals.')
        return redirect('accounts:dashboard')
    
    appeal = get_object_or_404(Appeal, id=appeal_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        review_notes = request.POST.get('review_notes', '')
        
        appeal.reviewed_by = request.user
        appeal.reviewed_at = timezone.now()
        appeal.review_notes = review_notes
        
        if action == 'approve':
            appeal.status = 'approved'
            # Unblock the tenant
            appeal.tenant.is_blocked = False
            appeal.tenant.blocked_at = None
            appeal.tenant.blocked_reason = ''
            appeal.tenant.save()
            messages.success(request, f'{appeal.tenant.username} has been unblocked.')
        elif action == 'reject':
            appeal.status = 'rejected'
            messages.info(request, f'Appeal from {appeal.tenant.username} has been rejected.')
        
        appeal.save()
        return redirect('tenant_warnings:manage_appeals')
    
    context = {
        'appeal': appeal,
        'warnings': appeal.tenant.warnings_received.all()
    }
    return render(request, 'tenant_warnings/review_appeal.html', context)

@login_required
def blocked_tenants(request):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can manage tenants.')
        return redirect('accounts:dashboard')
    
    # Get all tenants with their warning counts
    all_tenants = User.objects.filter(role='tenant').order_by('username')
    blocked_count = all_tenants.filter(is_blocked=True).count()
    active_count = all_tenants.filter(is_blocked=False).count()
    
    context = {
        'all_tenants': all_tenants,
        'blocked_count': blocked_count,
        'active_count': active_count,
        'total_tenants': all_tenants.count()
    }
    return render(request, 'tenant_warnings/blocked_tenants.html', context)

@login_required
def manual_block_tenant(request, tenant_id):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can block tenants.')
        return redirect('accounts:dashboard')
    
    tenant = get_object_or_404(User, id=tenant_id, role='tenant')
    
    if request.method == 'POST':
        reason = request.POST.get('reason', 'Manually blocked by landlord')
        tenant.is_blocked = True
        tenant.blocked_at = timezone.now()
        tenant.blocked_reason = reason
        tenant.save()
        
        messages.success(request, f'{tenant.username} has been blocked.')
        return redirect('tenant_warnings:blocked_tenants')
    
    return render(request, 'tenant_warnings/manual_block.html', {'tenant': tenant})

@login_required
def unblock_tenant(request, tenant_id):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can unblock tenants.')
        return redirect('accounts:dashboard')
    
    tenant = get_object_or_404(User, id=tenant_id, role='tenant', is_blocked=True)
    
    if request.method == 'POST':
        tenant.is_blocked = False
        tenant.blocked_at = None
        tenant.blocked_reason = ''
        tenant.save()
        
        messages.success(request, f'{tenant.username} has been unblocked.')
        return redirect('tenant_warnings:blocked_tenants')
    
    return render(request, 'tenant_warnings/unblock_confirm.html', {'tenant': tenant})

@login_required
def my_warnings(request):
    if not request.user.is_tenant:
        messages.error(request, 'Only tenants can view this page.')
        return redirect('accounts:dashboard')
    
    warnings = request.user.warnings_received.all()
    
    context = {
        'warnings': warnings,
        'warning_count': warnings.count(),
        'is_blocked': request.user.is_blocked,
        'blocked_reason': request.user.blocked_reason
    }
    return render(request, 'tenant_warnings/my_warnings.html', context)
