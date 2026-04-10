from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def check_in_out(request):
    if request.method == 'POST':
        # Handle check in/out logic
        messages.success(request, 'Check in/out recorded successfully!')
        return redirect('accounts:dashboard')
    return render(request, 'presence/check_in_out.html')

@login_required
def presence_status(request):
    # Handle presence status view
    return render(request, 'presence/status.html')
