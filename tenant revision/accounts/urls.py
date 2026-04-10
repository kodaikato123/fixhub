from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('create-landlord/', views.create_landlord, name='create_landlord'),
    path('setup/', views.setup_landlord, name='setup_landlord'),
    path('landlords/', views.landlord_list, name='landlord_list'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/<int:user_id>/', views.view_profile, name='view_profile'),
    path('password-change/', auth_views.PasswordChangeView.as_view(
        template_name='accounts/password_change.html',
        success_url='/profile/'
    ), name='password_change'),
    path('blocked/', views.blocked_tenant, name='blocked_tenant'),
    path('check-in/', views.check_in, name='check_in'),
    path('check-out/', views.check_out, name='check_out'),
    path('tenants/', views.view_tenants, name='view_tenants'),
]
