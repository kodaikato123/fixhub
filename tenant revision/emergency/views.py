from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import EmergencyReport
from .forms import EmergencyReportForm

@login_required
def create_emergency(request):
    if request.method == 'POST':
        form = EmergencyReportForm(request.POST)
        if form.is_valid():
            emergency = form.save(commit=False)
            emergency.reporter = request.user
            emergency.room_number = request.user.room_number
            emergency.save()
            
            # Send urgent notification
            messages.success(request, 'Emergency report submitted! All users have been notified.')
            return redirect('emergency:list')
    else:
        form = EmergencyReportForm()
    
    return render(request, 'emergency/create.html', {'form': form})

@login_required
def emergency_list(request):
    if request.user.is_landlord:
        # Landlords see all emergency reports
        emergencies = EmergencyReport.objects.all()
    else:
        # Tenants see all active emergencies (for safety awareness)
        emergencies = EmergencyReport.objects.filter(status='active')
    
    context = {
        'emergencies': emergencies,
        'active_count': EmergencyReport.objects.filter(status='active').count()
    }
    return render(request, 'emergency/list.html', context)

@login_required
def resolve_emergency(request, pk):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can resolve emergencies.')
        return redirect('emergency:list')
    
    emergency = get_object_or_404(EmergencyReport, pk=pk)
    
    if request.method == 'POST':
        status = request.POST.get('status', 'resolved')
        emergency.status = status
        emergency.resolved_at = timezone.now()
        emergency.resolved_by = request.user
        emergency.save()
        
        status_text = emergency.get_status_display()
        messages.success(request, f'Emergency marked as {status_text}.')
        return redirect('emergency:list')
    
    return render(request, 'emergency/resolve.html', {'emergency': emergency})

@login_required
def delete_emergency(request, pk):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can delete emergency reports.')
        return redirect('emergency:list')
    
    emergency = get_object_or_404(EmergencyReport, pk=pk)
    
    if request.method == 'POST':
        emergency_type = emergency.get_emergency_type_display()
        room = emergency.room_number
        emergency.delete()
        messages.success(request, f'{emergency_type} emergency from Room {room} has been deleted.')
        return redirect('emergency:list')
    
    return render(request, 'emergency/delete_confirm.html', {'emergency': emergency})
