from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Message
from django.db.models import Q
from django.utils import timezone
from datetime import datetime, MINYEAR


@login_required
def chat_room(request, room_name):
    search_query = request.GET.get('search', '') 

    # Get all other users except the current user
    users = User.objects.exclude(id=request.user.id) 

    # Get all messages between current user and the selected room/user
    chats = Message.objects.filter(
        (Q(sender=request.user) & Q(receiver__username=room_name)) |
        (Q(receiver=request.user) & Q(sender__username=room_name))
    )

    # Apply search filter if provided
    if search_query:
        chats = chats.filter(content__icontains=search_query)  

    # Order chats by timestamp ascending
    chats = chats.order_by('timestamp') 

    # Get last message for each user to display in the user list
    user_last_messages = []
    for user in users:
        last_message = Message.objects.filter(
            (Q(sender=request.user) & Q(receiver=user)) |
            (Q(receiver=request.user) & Q(sender=user))
        ).order_by('-timestamp').first()

        user_last_messages.append({
            'user': user,
            'last_message': last_message
        })

    # Sort users by last message timestamp descending (most recent first)
    user_last_messages.sort(
        key=lambda x: x['last_message'].timestamp if x['last_message'] 
            else timezone.make_aware(datetime(MINYEAR, 1, 1)),
        reverse=True
    )

    return render(request, 'chat.html', {
        'room_name': room_name,
        'chats': chats,
        'users': users,
        'user_last_messages': user_last_messages,
        'search_query': search_query 
    })
