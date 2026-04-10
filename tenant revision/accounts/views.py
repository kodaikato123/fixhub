from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, update_session_auth_hash, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.contrib.auth.forms import PasswordChangeForm
from django.utils import timezone
from datetime import timedelta
from django.db import models  # Add models import
from django.http import JsonResponse  # Import JsonResponse

from .forms import UserRegistrationForm, ProfileUpdateForm
from .models import User
from reports.models import Report  # Move this import to the top
from django.contrib.auth.forms import UserCreationForm

def register(request):
    # Only allow tenant registration via public page
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'tenant'
            user.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('accounts:dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def create_landlord(request):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can create landlord accounts.')
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        # Remove unwanted fields if present
        for f in ('role', 'room_number'):
            if f in form.fields:
                del form.fields[f]
        if form.is_valid():
            # Create user but don't save yet
            user = form.save(commit=False)
            user.role = 'landlord'  # Force role
            # Remove room_number if present
            if hasattr(user, 'room_number'):
                user.room_number = None
            # Set contact number if present
            phone = form.cleaned_data.get('phone_number') if 'phone_number' in form.cleaned_data else None
            if phone and hasattr(user, 'phone_number'):
                user.phone_number = phone
            # Set password using set_password for proper hashing
            user.set_password(form.cleaned_data['password1'])
            user.save()
            messages.success(request, f'Landlord account for {user.username} created successfully!')
            return redirect('accounts:dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()
        for f in ('role', 'room_number'):
            if f in form.fields:
                del form.fields[f]

    return render(request, 'accounts/create_landlord.html', {'form': form})

@login_required
def dashboard(request):
    context = {}
    
    # Get emergency count for notification badge
    try:
        from emergency.models import EmergencyReport
        emergency_count = EmergencyReport.objects.filter(status='active').count()
        context['emergency_count'] = emergency_count
    except ImportError:
        context['emergency_count'] = 0
    
    # Check contract expiration for tenants
    if request.user.is_tenant:
        contract_status = request.user.contract_status
        days_until_expiry = request.user.days_until_contract_expires
        
        if contract_status == 'expiring_soon':
            context['contract_warning'] = {
                'type': 'warning',
                'message': f'Your contract expires in {days_until_expiry} days on {request.user.contract_end_date}. Please contact management to renew.',
                'days_left': days_until_expiry
            }
        elif contract_status == 'expired':
            context['contract_warning'] = {
                'type': 'danger',
                'message': f'Your contract expired on {request.user.contract_end_date}. Please contact management immediately.',
                'days_left': days_until_expiry
            }
    
    # Get chat notifications
    try:
        from chat.models import ChatRoom, Message
        
        # Get unread messages for this user
        unread_messages = Message.objects.filter(
            room__members=request.user,
            is_read=False
        ).exclude(user=request.user).select_related('user', 'room')[:5]
        
        chat_notifications = []
        for message in unread_messages:
            chat_notifications.append({
                'sender': message.user.username,
                'content': message.content[:50] + '...' if len(message.content) > 50 else message.content,
                'room_name': message.room.name,
                'timestamp': message.timestamp,
                'room_url': f'/chat/room/{message.room.name}/'
            })
        
        context['chat_notifications'] = chat_notifications
        context['unread_chat_count'] = len(chat_notifications)
        
    except ImportError:
        context['chat_notifications'] = []
        context['unread_chat_count'] = 0
    
    if request.user.is_tenant:
        # Tenant dashboard logic
        user_reports = request.user.tenant_reports.all()[:5]  # Latest 5 reports
        total_tenants = User.objects.filter(role='tenant').count()
        
        context.update({
            'user_reports': user_reports,
            'total_tenants': total_tenants,
        })
        return render(request, 'accounts/tenant_dashboard.html', context)
    
    elif request.user.is_landlord:
        # Landlord dashboard data
        total_landlords = User.objects.filter(role='landlord').count()
        recent_reports = Report.objects.all().order_by('-date_posted')[:10]
        
        # Add counter offer notifications
        counter_offers_count = Report.objects.filter(counter_offer__isnull=False).count()
        
        # Contract expiration warnings
        from django.utils import timezone
        today = timezone.now().date()
        expiring_soon = User.objects.filter(
            role='tenant',
            contract_end_date__isnull=False,
            contract_end_date__lte=today + timezone.timedelta(days=30),
            contract_end_date__gte=today
        ).order_by('contract_end_date')
        
        expired_contracts = User.objects.filter(
            role='tenant',
            contract_end_date__isnull=False,
            contract_end_date__lt=today
        ).order_by('contract_end_date')
        
        stats = {
            'pending_reports': Report.objects.filter(status='pending').count(),
            'ongoing_reports': Report.objects.filter(status='ongoing').count(),
            'completed_reports': Report.objects.filter(status='done').count(),
            'counter_offers_count': counter_offers_count,
        }
        
        context.update({
            'total_landlords': total_landlords,
            'recent_reports': recent_reports,
            'stats': stats,
            'expiring_soon': expiring_soon,
            'expired_contracts': expired_contracts,
        })
        return render(request, 'accounts/landlord_dashboard.html', context)
    
    # ...existing code for other dashboard logic (if any)...

@login_required
def profile(request):
    block_redirect = block_check(request)
    if block_redirect:
        return block_redirect

    if request.method == 'POST':
        # Check if it's a password change request
        if 'old_password' in request.POST:
            password_form = PasswordChangeForm(request.user, request.POST)
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)  # Important to keep user logged in
                messages.success(request, 'Your password was successfully updated!')
                return redirect('accounts:profile')
            else:
                for field, errors in password_form.errors.items():
                    for error in errors:
                        messages.error(request, f"{field.replace('_', ' ').title()}: {error}")
        else:
            # Profile update request
            form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
            if form.is_valid():
                form.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
    
    context = {'form': form}
    
    # Add user-specific statistics
    if request.user.is_landlord:
        context.update({
            'landlord_total_reports': Report.objects.filter(landlord=request.user).count(),
            'pending_count': Report.objects.filter(status='pending').count(),
            'ongoing_count': Report.objects.filter(status='ongoing').count(),
            'completed_count': Report.objects.filter(status='done').count(),
        })
    else:  # Tenant
        tenant_reports = Report.objects.filter(tenant=request.user)
        context.update({
            'tenant_total_reports': tenant_reports.count(),
            'tenant_pending_count': tenant_reports.filter(status='pending').count(),
            'tenant_ongoing_count': tenant_reports.filter(status='ongoing').count(),
            'tenant_completed_count': tenant_reports.filter(status='done').count(),
        })
    
    return render(request, 'accounts/profile.html', context)

@login_required
def view_profile(request, user_id):
    profile_user = get_object_or_404(User, id=user_id)
    
    # Allow users to view their own profile
    if request.user.id == profile_user.id:
        return redirect('accounts:profile')
    
    # Check permissions for viewing other profiles
    if request.user.is_tenant and profile_user.is_landlord:
        # Tenants can view landlord profiles (for contact purposes)
        pass  # Allow viewing
    elif request.user.is_landlord and profile_user.is_tenant:
        # Landlords can view tenant profiles (for management purposes)
        pass  # Allow viewing
    elif request.user.is_landlord and profile_user.is_landlord:
        # Landlords can view other landlords (for coordination)
        pass  # Allow viewing
    elif request.user.is_tenant and profile_user.is_tenant:
        # Tenants can view other tenants (for communication)
        pass  # Allow viewing
    else:
        messages.error(request, "You don't have permission to view this profile.")
        return redirect('accounts:dashboard')
    
    # Get shared reports for context
    shared_reports = None
    if request.user.is_tenant and profile_user.is_landlord:
        try:
            from reports.models import Report
            shared_reports = Report.objects.filter(tenant=request.user, landlord=profile_user)
        except:
            shared_reports = None
    elif request.user.is_landlord and profile_user.is_tenant:
        try:
            from reports.models import Report
            shared_reports = Report.objects.filter(tenant=profile_user, landlord=request.user)
        except:
            shared_reports = None
    
    context = {
        'profile_user': profile_user,
        'shared_reports': shared_reports,
        'is_own_profile': False,
    }
    
    return render(request, 'accounts/view_profile.html', context)

@login_required
def landlord_list(request):
    if not request.user.is_tenant:
        messages.error(request, 'Only tenants can view this page.')
        return redirect('accounts:dashboard')
    
    landlords = User.objects.filter(role='landlord').order_by('username')
    
    context = {
        'landlords': landlords
    }
    
    return render(request, 'accounts/landlord_list.html', context)

def login_view(request):
    # Auto-create landlord if none exists
    if not User.objects.filter(role='landlord').exists():
        User.objects.create_user(
            username='admin',
            email='admin@fixhub.com',
            password='admin123', 
            role='landlord'
        )
        messages.info(request, 'Initial landlord account created: admin/admin123')
    
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    from announcements.models import Announcement
    from emergency.models import EmergencyReport
    
    announcements = Announcement.objects.filter(is_active=True).order_by('-created_at')[:3]
    
    # Get active emergencies for display on login - use reported_at instead of created_at
    active_emergencies = EmergencyReport.objects.filter(status='active').order_by('-reported_at')[:3]
    
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            if hasattr(user, 'is_tenant') and user.is_tenant and user.is_blocked:
                login(request, user)
                return redirect('accounts:blocked_tenant')
            login(request, user)
            return redirect('accounts:dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    context = {
        'announcements': announcements,
        'active_emergencies': active_emergencies,
        'emergency_count': active_emergencies.count()
    }
    
    return render(request, 'accounts/login.html', context)

@login_required
def blocked_tenant(request):
    # Only tenants who are blocked should see this page
    if not (hasattr(request.user, 'is_blocked') and request.user.is_blocked and getattr(request.user, 'role', None) == 'tenant'):
        return redirect('accounts:dashboard')
    return render(request, 'accounts/blocked_tenant.html')

def logout_view(request):
    logout(request)
    return redirect('accounts:login')

@login_required
def check_in(request):
    block_redirect = block_check(request)
    if block_redirect:
        return block_redirect
    user = request.user
    if not user.is_checked_in:
        user.is_checked_in = True
        user.checked_in_at = timezone.now()
        user.save()
        messages.success(request, "You have checked in successfully!")
    return redirect('accounts:profile')

@login_required
def check_out(request):
    block_redirect = block_check(request)
    if block_redirect:
        return block_redirect
    user = request.user
    if user.is_checked_in:
        user.is_checked_in = False
        user.checked_out_at = timezone.now()
        user.save()
        messages.success(request, "You have checked out successfully!")
    return redirect('accounts:profile')

def block_check(request):
    if request.user.is_authenticated and getattr(request.user, 'is_tenant', False) and request.user.is_blocked:
        return redirect('accounts:blocked_tenant')
    return None

@login_required
def view_tenants(request):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can view tenants.')
        return redirect('accounts:dashboard')
    # Get all tenants
    tenants = User.objects.filter(role='tenant').order_by('room_number', 'username')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        tenants = tenants.filter(
            models.Q(username__icontains=search_query) |
            models.Q(first_name__icontains=search_query) |
            models.Q(last_name__icontains=search_query) |
            models.Q(room_number__icontains=search_query)
        )
    # Filter by status
    status_filter = request.GET.get('status', 'all')
    if status_filter == 'occupied':
        tenants = tenants.filter(is_checked_in=True)
    elif status_filter == 'vacant':
        tenants = tenants.filter(is_checked_in=False)
    context = {
        'tenants': tenants,
        'search_query': search_query,
        'status_filter': status_filter,
        'total_tenants': tenants.count(),
        'occupied_count': tenants.filter(is_checked_in=True).count(),
        'vacant_count': tenants.filter(is_checked_in=False).count(),
    } 
    return render(request, 'accounts/tenant_list.html', context)

def setup_landlord(request):
    """One-time setup - REMOVE after creating landlord"""
    if User.objects.filter(role='landlord').exists():
        return JsonResponse({'message': 'Landlord already exists'})
    
    user = User.objects.create_user(
        username='admin',
        email='admin@fixhub.com', 
        password='admin123',
        role='landlord'
    )
    return JsonResponse({'success': f'Created landlord: {user.username}'})
