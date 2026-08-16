from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import HttpResponseRedirect
from django.urls import include, path

def root_redirect(request):
    if request.user.is_authenticated:
        return HttpResponseRedirect('/dashboard/')
    return HttpResponseRedirect('/login/')

urlpatterns = [
    path("", root_redirect),
    path("admin/", admin.site.urls),
    path("", include("apps.authentication.urls")),
    path("dashboard/", include("apps.core.urls")),
    path("inventory/", include("apps.inventory.urls")),
    path("sales/", include("apps.sales.urls")),
    path("credits/", include("apps.credits.urls")),
    path("accounting/", include("apps.accounting.urls")),
    path("analytics/", include("apps.analytics.urls")),
    path("services/", include("services.reporting.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
