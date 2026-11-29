from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

admin.site.site_header = "NAI MINDCLASH | Organizers"
admin.site.site_title = "MINDCLASH Admin"
admin.site.index_title = "Registration management"

urlpatterns = [
    path("manage/", RedirectView.as_view(pattern_name="admin:mindclash_operations", permanent=False, query_string=True)),
    path("organizers/", RedirectView.as_view(pattern_name="admin:mindclash_operations", permanent=False)),
    path("admin/", admin.site.urls),
    path("api/v1/", include("registrations.urls")),
]
