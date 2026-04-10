from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def monthly_view(request):
    # Handle monthly schedule view
    return render(request, 'schedule/monthly.html')

@login_required
def cleaning_schedule(request):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can manage cleaning schedules.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        # Handle cleaning schedule creation
        messages.success(request, 'Cleaning schedule updated successfully!')
        return redirect('accounts:dashboard')
    return render(request, 'schedule/cleaning.html')
