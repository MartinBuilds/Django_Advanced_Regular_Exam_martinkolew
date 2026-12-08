from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

from hearth.views import HomeView, PageNotFoundView, ServerErrorView

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('page-not-found/', PageNotFoundView.as_view(), name='page_not_found'),
    path('server-error/', ServerErrorView.as_view(), name='server_error'),
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    path('', include('accounts.urls')),
    path('', include('workshop.urls')),
    path('', include('pieces.urls')),
    path('', include('firings.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    urlpatterns += [
        re_path(
            r'^media/(?P<path>.*)$',
            serve,
            {'document_root': settings.MEDIA_ROOT},
        ),
    ]

handler404 = 'hearth.views.page_not_found'
handler500 = 'hearth.views.server_error'