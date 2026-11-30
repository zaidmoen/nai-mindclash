"""Persist minimal audit snapshots in the same transaction as business changes."""
from ..models import AuditEvent, Team
from ..operator_identity import validate_operator_name


def snapshot_teams(team_ids):
    """Capture only internal identifiers, status, roster and fee state."""
    records = {}
    teams = Team.objects.filter(pk__in=team_ids).order_by("pk").prefetch_related("members")
    for team in teams:
        records[str(team.pk)] = {
            "status": team.status,
            "kind": "individual" if team.is_individual else (
                "assigned" if team.name_key.startswith(Team.ASSIGNED_PREFIX) else "team"
            ),
            "members": [
                {
                    "id": member.pk,
                    "leader": member.is_leader,
                    "paid_at": member.paid_at.isoformat() if member.paid_at else None,
                    "paid_by": member.paid_by,
                }
                for member in sorted(team.members.all(), key=lambda member: member.pk)
            ],
        }
    return records


def append_event(*, action, actor, operator_name, actor_id="", channel="operations", team_id=None,
                 member_id=None, before=None, after=None, changed=None):
    before = {} if before is None else before
    after = {} if after is None else after
    return AuditEvent.objects.create(
        action=action, actor=actor, actor_id=str(actor_id or ""),
        operator_name=validate_operator_name(operator_name),
        channel=channel, team_id=team_id, member_id=member_id,
        before=before, after=after, changed=(before != after if changed is None else changed),
    )


def record_export(queryset, *, actor, operator_name, actor_id="", channel="django_admin"):
    # Do not retain search text, downloaded rows or their personal data.
    return append_event(action=AuditEvent.Action.EXPORT_CSV, actor=actor,
                        actor_id=actor_id, operator_name=operator_name, channel=channel,
                        after={"registration_count": queryset.count()}, changed=False)
