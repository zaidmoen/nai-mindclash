"""Translate application results to the stable public receipt contract."""
from django.conf import settings


def registration_receipt(team, data):
    size = data["team_size"]
    return {
        "registration_code": team.registration_code,
        "team_name": data["leader"]["full_name"] if team.is_individual else team.name,
        "team_size": size,
        "status": team.status,
        "missing_members": settings.TARGET_TEAM_SIZE - size,
        "roster_status": "awaiting_assignment" if team.is_individual else ("complete" if size == 4 else "needs_member"),
        "message": "Your registration has been received.",
    }
