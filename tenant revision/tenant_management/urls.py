from django.urls import path
from . import views

app_name = 'tenants'

urlpatterns = [
    path('records/', views.tenant_records, name='records'),
    path('violations/', views.violations, name='violations'),
    path('blocklist/', views.blocklist, name='blocklist'),
]
