from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('create/', views.create_report, name='create_report'),
    path('create-combined/', views.create_combined, name='create_combined'),
    path('list/', views.report_list, name='report_list'),
    path('update/<int:report_id>/', views.update_report, name='update_report'),
    path('delete-image/<int:report_id>/', views.delete_report_image, name='delete_image'),
    path('counter-offer/<int:report_id>/', views.counter_offer, name='counter_offer'),
    path('accept-price/<int:report_id>/', views.accept_price, name='accept_price'),
    path('<int:pk>/chat/', views.report_chat, name='report_chat'),
    path('<int:pk>/print/', views.print_report, name='print_report'),
    path('<int:pk>/receipt/', views.print_receipt, name='print_receipt'),
    path('<int:pk>/archive/', views.archive_report, name='archive_report'),
    path('<int:pk>/unarchive/', views.unarchive_report, name='unarchive_report'),
    path('<int:pk>/negotiate/', views.negotiate_terms, name='negotiate_terms'),
    path('archived/', views.archived_reports, name='archived_reports'),
    path('bulk-archive/', views.bulk_archive_reports, name='bulk_archive_reports'),
]
