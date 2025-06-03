from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns


urlpatterns = [
    path('i18n',include('django.conf.urls.i18n'))
]

urlpatterns += i18n_patterns(
    path('admin/', admin.site.urls),
    path('', include('cinema_app.urls')),
    path('auth/', include('cinema_app.auth_urls')),
)

if settings.DEBUG:
    
    urlpatterns += static(settings.MEDIA_URL, document_root = settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root = settings.STATIC_ROOT)





# Customize admin site
admin.site.site_header = "Cinema World Administration"
admin.site.site_title = "Cinema World Admin"
admin.site.index_title = "Welcome to Cinema World Administration"
