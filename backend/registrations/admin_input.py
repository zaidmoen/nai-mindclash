"""Translate Django form submissions into application-level command input."""
from .serializers import MemberSerializer
from .services.organizer import OrganizerInput, authorized_command


def organizer_input(post, permissions):
    action = post.get("action", "")
    authorized_command(action, permissions)
    member_data = None
    if action == "add_member":
        serializer = MemberSerializer(data={key: post.get(key, "") for key in ("full_name", "student_id", "major", "whatsapp")})
        serializer.is_valid(raise_exception=True)
        member_data = serializer.validated_data
    return OrganizerInput(
        action=action,
        team=post.get("team", ""),
        member=post.get("member", ""),
        individual=post.get("individual", ""),
        individuals=tuple(post.getlist("individuals")),
        consent=post.get("consent") == "on",
        name=post.get("new_team_name", ""),
        member_data=member_data,
    )
