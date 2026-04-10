from django.urls import path
from . import views

app_name = 'faqs'

urlpatterns = [
    path('', views.faq_list, name='faq_list'),
    path('hotlines/', views.hotlines, name='hotlines'),
    path('hotlines/manage/', views.manage_hotlines, name='manage_hotlines'),
    path('hotlines/add-defaults/', views.add_default_hotlines, name='add_default_hotlines'),
    path('manage/', views.manage_faqs, name='manage_faqs'),
]
