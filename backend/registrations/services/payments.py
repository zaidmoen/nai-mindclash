"""Payment operations; caller holds the team row lock in a transaction."""
from django.utils import timezone
from ..domain import RuleViolation


def confirm_payment(team, actor, member_id=None):
    members = team.members.all() if member_id is None else team.members.filter(pk=member_id)
    if member_id is not None and not members.exists():
        raise RuleViolation("Unknown member.")
    return members.filter(paid_at__isnull=True).update(paid_at=timezone.now(), paid_by=actor)


def revoke_payment(team, member_id):
    members = team.members.filter(pk=member_id)
    if not members.exists():
        raise RuleViolation("Unknown member.")
    return members.update(paid_at=None, paid_by="")
