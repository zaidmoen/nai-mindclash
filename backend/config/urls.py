from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "NAI MINDCLASH | Organizers"
admin.site.site_title = "MINDCLASH Admin"
admin.site.index_title = "Registration management"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include("registrations.urls")),
]
