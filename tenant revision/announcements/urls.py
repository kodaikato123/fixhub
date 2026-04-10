from django.urls import path
from . import views

app_name = 'announcements'

urlpatterns = [
    path('', views.announcement_list, name='list'),
    path('create/', views.create_announcement, name='create'),
    path('<int:pk>/toggle/', views.toggle_announcement, name='toggle'),
    path('<int:pk>/delete/', views.delete_announcement, name='delete'),
]
