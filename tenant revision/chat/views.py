from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import ChatRoom, Message
from reports.models import Report
from django.utils import timezone

@login_required
def room_list(request):
    # Get or create general room
    general_room, created = ChatRoom.objects.get_or_create(
        name='general',
        defaults={
            'description': 'General chat for all tenants and landlords',
            'created_by': request.user
        }
    )
    
    # Add user to general room if not already a member
    if request.user not in general_room.members.all():
        general_room.members.add(request.user)
    
    # Get all rooms user is a member of
    user_rooms = request.user.chat_rooms.all()
    
    return render(request, 'chat/room_list.html', {
        'rooms': user_rooms,
        'general_room': general_room
    })

@login_required
def chat_room(request, room_name):
    room = get_object_or_404(ChatRoom, name=room_name)
    
    # Check if user is a member of this room
    if request.user not in room.members.all():
        room.members.add(request.user)
    
    # Mark messages as read for this user in this room
    Message.objects.filter(
        room=room,
        is_read=False
    ).exclude(user=request.user).update(is_read=True)
    
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(
                room=room,
                user=request.user,
                content=content
            )
            return JsonResponse({'success': True})
    
    # Get recent messages
    messages_list = room.messages.select_related('user').order_by('-timestamp')[:50]
    messages_list = list(reversed(messages_list))
    
    return render(request, 'chat/room.html', {
        'room': room,
        'messages': messages_list
    })

@login_required
def general_chat(request):
    return redirect('chat:room', room_name='general')

@login_required
def create_room(request):
    if not request.user.is_landlord:
        messages.error(request, 'Only landlords can create chat rooms.')
        return redirect('chat:room_list')
    
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        
        if name:
            if ChatRoom.objects.filter(name=name).exists():
                messages.error(request, f'Chat room "{name}" already exists.')
            else:
                room = ChatRoom.objects.create(
                    name=name,
                    description=description,
                    created_by=request.user
                )
                room.members.add(request.user)
                messages.success(request, f'Chat room "{name}" created successfully!')
                return redirect('chat:room', room_name=name)
        else:
            messages.error(request, 'Room name is required.')
    
    return render(request, 'chat/create_room.html')

@login_required
@require_POST
def send_message(request, room_name):
    room = get_object_or_404(ChatRoom, name=room_name)
    content = request.POST.get('content', '').strip()
    
    if content:
        message = Message.objects.create(
            room=room,
            user=request.user,
            content=content
        )
        return JsonResponse({
            'success': True,
            'message': {
                'id': message.id,
                'content': message.content,
                'user': message.user.username,
                'timestamp': message.timestamp.strftime('%b %d, %H:%M')
            }
        })
    
    return JsonResponse({'success': False, 'error': 'Message cannot be empty'})

@login_required
def report_chat(request, report_id):
    try:
        report = Report.objects.get(id=report_id)
        
        # Check if user is involved in this report (tenant or landlord)
        if request.user != report.tenant and request.user != report.landlord:
            messages.error(request, 'You are not authorized to access this chat.')
            return redirect('reports:report_list')
        
        # Create or get report-specific chat room
        room_name = f'report-{report_id}'
        room, created = ChatRoom.objects.get_or_create(
            name=room_name,
            defaults={
                'description': f'Discussion about Report #{report_id} - {report.problem_description[:50]}',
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
        
    except Report.DoesNotExist:
        messages.error(request, 'Report not found.')
        return redirect('reports:report_list')

@login_required
def group_chat(request):
    # Show all messages in the group chat (everyone sees all)
    messages_qs = Message.objects.filter(room__name='group_chat').order_by('timestamp')
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            from .models import ChatRoom
            room, _ = ChatRoom.objects.get_or_create(name='group_chat')
            Message.objects.create(room=room, user=request.user, content=content, timestamp=timezone.now())
            return redirect('chat:group_chat')
    return render(request, 'chat/group_chat.html', {'messages': messages_qs})
