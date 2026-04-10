from django.urls import path
from . import views

app_name = 'maintenance'

urlpatterns = [
    path('request/', views.create_request, name='create_request'),
    path('my-requests/', views.my_requests, name='my_requests'),
    path('my-requests/preview/', views.preview_my_requests, name='preview_my_requests'),
    path('my-requests/<int:pk>/preview/', views.preview_request, name='preview_request'),
    path('my-requests/<int:pk>/edit/', views.edit_request, name='edit_request'),
    path('manage-requests/', views.manage_requests, name='manage_requests'),
    path('manage-requests/preview/', views.preview_requests, name='preview_requests'),
    path('approve/<int:request_id>/', views.approve_request, name='approve_request'),
    path('decline/<int:request_id>/', views.decline_request, name='decline_request'),
    path('garage-request/', views.garage_request, name='request_garage'),
    path('replace-item/', views.replace_item, name='replace_item'),
    path('complaint/', views.file_complaint, name='complaint'),
    path('emergency/', views.emergency_report, name='emergency'),
    path('receipt/<int:pk>/print/', views.print_receipt, name='print_receipt'),
]
