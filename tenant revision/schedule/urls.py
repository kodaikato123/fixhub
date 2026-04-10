from django.urls import path
from . import views

app_name = 'schedule'

urlpatterns = [
    path('monthly/', views.monthly_view, name='monthly_view'),
    path('cleaning/', views.cleaning_schedule, name='cleaning'),
]
