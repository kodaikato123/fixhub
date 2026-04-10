from django.urls import path
from . import views

app_name = 'tenant_warnings'

urlpatterns = [
    path('issue/<int:tenant_id>/', views.issue_warning, name='issue_warning'),
    path('tenant/<int:tenant_id>/', views.tenant_warnings, name='tenant_warnings'),
    path('appeals/', views.manage_appeals, name='manage_appeals'),
    path('appeals/<int:appeal_id>/review/', views.review_appeal, name='review_appeal'),
    path('submit-appeal/', views.submit_appeal, name='submit_appeal'),
    path('blocked-tenants/', views.blocked_tenants, name='blocked_tenants'),
    path('unblock/<int:tenant_id>/', views.unblock_tenant, name='unblock_tenant'),
    path('manual-block/<int:tenant_id>/', views.manual_block_tenant, name='manual_block_tenant'),
    path('my-warnings/', views.my_warnings, name='my_warnings'),  # Add this line
]
