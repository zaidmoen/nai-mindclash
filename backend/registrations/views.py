from django.conf import settings
from django.db import IntegrityError
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .serializers import RegistrationSerializer


class PublicAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        response["Cache-Control"] = "no-store"
        return response


class HealthView(PublicAPIView):
    def get(self, request):
        return Response({"status": "ok"})


class RegistrationConfigView(PublicAPIView):
    def get(self, request):
        return Response({
            "event": "NAI MINDCLASH",
            "registration_open": settings.REGISTRATION_OPEN,
            "min_team_size": settings.MIN_TEAM_SIZE,
            "max_team_size": settings.MAX_TEAM_SIZE,
            "target_team_size": settings.TARGET_TEAM_SIZE,
            "individual_registration": True,
        })


class RegisterTeamView(PublicAPIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "registration"

    def post(self, request):
        if not settings.REGISTRATION_OPEN:
            return Response({"detail": "Registration is closed."}, status=status.HTTP_403_FORBIDDEN)
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            team = serializer.save()
        except IntegrityError:
            # Do not reveal whether a specific student has registered.
            return Response(
                {"detail": "Registration conflicts with an existing team or student. Contact the organizers."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response({
            "registration_code": team.registration_code,
            "team_name": serializer.validated_data["leader"]["full_name"] if team.is_individual else team.name,
            "team_size": serializer.validated_data["team_size"],
            "status": team.status,
            "missing_members": settings.TARGET_TEAM_SIZE - serializer.validated_data["team_size"],
            "roster_status": "awaiting_assignment" if team.is_individual else ("complete" if serializer.validated_data["team_size"] == 4 else "needs_member"),
            "message": "Your registration has been received.",
        }, status=status.HTTP_201_CREATED)
