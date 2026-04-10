from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.room_list, name='room_list'),
    path('room/<str:room_name>/', views.chat_room, name='room'),
    path('create/', views.create_room, name='create_room'),
    path('general/', views.general_chat, name='general'),
    path('send/<str:room_name>/', views.send_message, name='send_message'),
    path('report/<int:report_id>/', views.report_chat, name='report_chat'),
    path('group/', views.group_chat, name='group_chat'),
]
