from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('', views.system_analytics, name='system_analytics'),
]
