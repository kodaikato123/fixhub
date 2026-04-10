from django.urls import path
from . import views

app_name = 'rules'

urlpatterns = [
    path('', views.view_rules, name='view'),
]
