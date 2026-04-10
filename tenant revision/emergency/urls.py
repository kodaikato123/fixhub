from django.urls import path
from . import views

app_name = 'emergency'

urlpatterns = [
    path('', views.emergency_list, name='list'),
    path('report/', views.create_emergency, name='create'),
    path('<int:pk>/resolve/', views.resolve_emergency, name='resolve'),
    path('<int:pk>/delete/', views.delete_emergency, name='delete'),
]
