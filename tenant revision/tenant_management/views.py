from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def tenant_records(request):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can access tenant records.')
        return redirect('accounts:dashboard')
    return render(request, 'tenant_management/records.html')

@login_required
def violations(request):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can manage violations.')
        return redirect('accounts:dashboard')
    return render(request, 'tenant_management/violations.html')

@login_required
def blocklist(request):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can manage blocklist.')
        return redirect('accounts:dashboard')
    return render(request, 'tenant_management/blocklist.html')
