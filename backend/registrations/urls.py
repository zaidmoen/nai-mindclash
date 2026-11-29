from django.urls import path
from .views import HealthView, RegistrationConfigView, RegisterTeamView

urlpatterns = [
    path("health/", HealthView.as_view(), name="health"),
    path("registration/config/", RegistrationConfigView.as_view(), name="registration-config"),
    path("registrations/", RegisterTeamView.as_view(), name="register-team"),
]
