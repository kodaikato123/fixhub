from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from .models import Announcement
from .forms import AnnouncementForm

@login_required
def create_announcement(request):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can create announcements.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.author = request.user
            announcement.save()
            messages.success(request, 'Announcement created successfully!')
            return redirect('announcements:list')
    else:
        form = AnnouncementForm()
    
    return render(request, 'announcements/create.html', {'form': form})

@login_required
def announcement_list(request):
    if request.user.is_landlord:
        # Landlords see all announcements
        announcements = Announcement.objects.all()
    else:
        # Everyone else sees only active announcements
        announcements = Announcement.objects.filter(is_active=True)
    
    return render(request, 'announcements/list.html', {'announcements': announcements})

@login_required
def toggle_announcement(request, pk):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can manage announcements.')
        return redirect('announcements:list')
    
    announcement = get_object_or_404(Announcement, pk=pk)
    announcement.is_active = not announcement.is_active
    announcement.save()
    
    status = "activated" if announcement.is_active else "deactivated"
    messages.success(request, f'Announcement {status} successfully!')
    return redirect('announcements:list')

@login_required
def delete_announcement(request, pk):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can delete announcements.')
        return redirect('announcements:list')
    
    announcement = get_object_or_404(Announcement, pk=pk, author=request.user)
    
    if request.method == 'POST':
        announcement.delete()
        messages.success(request, 'Announcement deleted successfully!')
        return redirect('announcements:list')
    
    return render(request, 'announcements/delete_confirm.html', {'announcement': announcement})
