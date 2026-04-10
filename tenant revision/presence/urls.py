from django.urls import path
from . import views

app_name = 'presence'

urlpatterns = [
    path('check-in-out/', views.check_in_out, name='check_in_out'),
    path('status/', views.presence_status, name='status'),
]
