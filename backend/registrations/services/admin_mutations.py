"""Audit native Django admin mutations, including bulk and destructive actions."""
from django.db import transaction

from ..domain import RuleViolation
from ..models import AuditEvent, Team
from ..operator_identity import validate_operator_name
from . import roster
from .audit import append_event, snapshot_teams


@transaction.atomic
def change_team_statuses(team_ids, status, *, actor, operator_name, actor_id="", skip_incomplete=False):
    operator_name = validate_operator_name(operator_name)
    action = {
        Team.Status.APPROVED: AuditEvent.Action.APPROVE,
        Team.Status.REJECTED: AuditEvent.Action.REJECT,
        Team.Status.PENDING: AuditEvent.Action.PENDING,
    }[status]
    teams = list(Team.objects.select_for_update().filter(pk__in=team_ids)
                 .exclude(name_key__startswith=Team.ASSIGNED_PREFIX).order_by("pk"))
    processed = 0
    for team in teams:
        before = snapshot_teams([team.pk])
        try:
            roster.change_status(team, status)
        except RuleViolation:
            if skip_incomplete:
                continue
            raise
        append_event(action=action, actor=actor, operator_name=operator_name, actor_id=actor_id, channel="django_admin",
                     team_id=team.pk, before=before, after=snapshot_teams([team.pk]))
        processed += 1
    return processed


@transaction.atomic
def delete_registrations(team_ids, *, actor, operator_name, actor_id=""):
    operator_name = validate_operator_name(operator_name)
    # Existing Django confirmation and delete permission checks are enforced by the adapter.
    teams = list(Team.objects.select_for_update().filter(pk__in=team_ids)
                 .exclude(name_key__startswith=Team.ASSIGNED_PREFIX).order_by("pk"))
    for team in teams:
        before = snapshot_teams([team.pk])
        team_id = team.pk
        team.delete()
        append_event(action=AuditEvent.Action.DELETE_TEAM, actor=actor, operator_name=operator_name, actor_id=actor_id,
                     channel="django_admin", team_id=team_id, before=before, after={})
