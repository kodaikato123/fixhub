from django.urls import path
from . import views

app_name = 'private_chat'

urlpatterns = [
    path('inbox/', views.inbox, name='inbox'),
    path('start/<int:user_id>/', views.start_conversation, name='start_conversation'),
    path('conversation/<int:conversation_id>/', views.conversation_detail, name='conversation_detail'),
    path('api/unread-count/', views.get_unread_count, name='unread_count'),
    path('users/', views.user_directory, name='user_directory'),
]
