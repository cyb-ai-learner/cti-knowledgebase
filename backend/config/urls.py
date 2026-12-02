from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include("intel.api_urls")),
    path("", include("intel.urls")),
]