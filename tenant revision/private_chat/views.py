from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from .models import Conversation, PrivateMessage
from accounts.models import User

@login_required
def inbox(request):
    search_query = request.GET.get('search', '')
    
    # Get existing conversations
    conversations = request.user.conversations.all()
    
    # Get unread message count for each conversation
    for conv in conversations:
        conv.unread_count = conv.messages.filter(is_read=False).exclude(sender=request.user).count()
        conv.last_message = conv.messages.last()
        conv.other_participant = conv.get_other_participant(request.user)
    
    # Always show all users (landlords and tenants) by default
    all_users = User.objects.exclude(id=request.user.id).order_by('role', 'username')
    
    # Apply search filter if provided
    if search_query:
        all_users = all_users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(room_number__icontains=search_query)
        )
    
    # Separate by role and add conversation info
    landlords = []
    tenants = []
    
    for user in all_users:
        # Check if conversation exists
        conversation = Conversation.objects.filter(
            participants=request.user
        ).filter(
            participants=user
        ).first()
        
        # Add conversation info to user object
        user.existing_conversation = conversation
        
        # Separate by role
        if user.role == 'landlord':
            landlords.append(user)
        else:
            tenants.append(user)
    
    context = {
        'conversations': conversations,
        'landlords': landlords,
        'tenants': tenants,
        'search_query': search_query,
    }
    
    return render(request, 'private_chat/inbox.html', context)

@login_required
def start_conversation(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    
    # Check if conversation already exists
    conversation = Conversation.objects.filter(
        participants=request.user
    ).filter(
        participants=other_user
    ).first()
    
    if not conversation:
        conversation = Conversation.objects.create()
        conversation.participants.add(request.user, other_user)
    
    return redirect('private_chat:conversation_detail', conversation_id=conversation.id)

@login_required
def conversation_detail(request, conversation_id):
    conversation = get_object_or_404(Conversation, id=conversation_id, participants=request.user)
    messages_list = conversation.messages.all()
    other_participant = conversation.get_other_participant(request.user)
    
    # Mark messages as read
    conversation.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)
    
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            PrivateMessage.objects.create(
                conversation=conversation,
                sender=request.user,
                content=content
            )
            conversation.save()  # Update timestamp
            return redirect('private_chat:conversation_detail', conversation_id=conversation.id)
    
    context = {
        'conversation': conversation,
        'messages': messages_list,
        'other_participant': other_participant
    }
    return render(request, 'private_chat/conversation_detail.html', context)

@login_required
def get_unread_count(request):
    unread_count = PrivateMessage.objects.filter(
        conversation__participants=request.user,
        is_read=False
    ).exclude(sender=request.user).count()
    
    return JsonResponse({'unread_count': unread_count})

@login_required
def user_directory(request):
    """Show all users that can be messaged with search functionality"""
    search_query = request.GET.get('search', '')
    
    # Get all users except current user
    users = User.objects.exclude(id=request.user.id).order_by('role', 'username')
    
    # Apply search filter
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(room_number__icontains=search_query)
        )
    
    # Separate by role for better organization
    landlords = users.filter(role='landlord')
    tenants = users.filter(role='tenant')
    
    # Check existing conversations
    existing_conversations = {}
    for user in users:
        conversation = Conversation.objects.filter(
            participants=request.user
        ).filter(
            participants=user
        ).first()
        if conversation:
            existing_conversations[user.id] = conversation
    
    context = {
        'landlords': landlords,
        'tenants': tenants,
        'search_query': search_query,
        'existing_conversations': existing_conversations,
        'total_users': users.count(),
    }
    
    return render(request, 'private_chat/user_directory.html', context)
