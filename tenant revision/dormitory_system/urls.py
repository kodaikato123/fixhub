from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('reports/', include('reports.urls')),
    path('chat/', include('chat.urls')),
    path('maintenance/', include('maintenance.urls')),
    path('announcements/', include('announcements.urls')),
    path('emergency/', include('emergency.urls')),
    path('warnings/', include('tenant_warnings.urls')),  # Updated path
    path('dorm-rules/', include('dorm_rules.urls')),
    path('private-chat/', include('private_chat.urls')),
    path('faqs/', include('faqs.urls')),
    path('analytics/', include('analytics.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
