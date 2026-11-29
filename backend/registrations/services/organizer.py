"""Command dispatcher: enforce permissions, lock records, then invoke use cases."""
from dataclasses import dataclass
from typing import Callable

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404

from ..domain import RuleViolation
from ..models import Team
from ..serializers import MemberSerializer
from . import payments, roster


@dataclass(frozen=True)
class OrganizerPermissions:
    can_team: bool
    can_pay: bool
    can_add: bool
    can_form: bool

    @property
    def can_assign(self):
        return self.can_team and self.can_pay


@dataclass(frozen=True)
class CommandResult:
    team_id: int
    message: str


def positive_id(value):
    if not str(value).isascii() or not str(value).isdigit() or not 0 < int(value) <= 2**63 - 1:
        raise RuleViolation("Choose a valid registration.")
    return int(value)


def source_ids_for(action, data):
    if action == "assign_individual":
        return [positive_id(data.get("individual"))]
    if action == "form_team":
        return [positive_id(value) for value in data.getlist("individuals")]
    return []


def _pay(team, sources, data, actor):
    action = data.get("action")
    if action == "pay_team":
        payments.confirm_payment(team, actor)
    elif action == "pay_member":
        payments.confirm_payment(team, actor, positive_id(data.get("member")))
    else:
        payments.revoke_payment(team, positive_id(data.get("member")))
    return CommandResult(team.pk, "Payment status updated.")


def _assign(team, sources, data, actor):
    target = roster.assign_individual(team, sources[0], consent=data.get("consent") == "on")
    return CommandResult(target.pk, "تم استكمال الفريق مع الاحتفاظ ببيانات الدفع.")


def _form(team, sources, data, actor):
    target = roster.form_team([team, *sources], data.get("new_team_name", ""), consent=data.get("consent") == "on")
    return CommandResult(target.pk, "تم استكمال الفريق مع الاحتفاظ ببيانات الدفع.")


def _add(team, sources, data, actor):
    serializer = MemberSerializer(data={key: data.get(key, "") for key in ("full_name", "student_id", "major", "whatsapp")})
    serializer.is_valid(raise_exception=True)
    roster.add_member(team, serializer.validated_data, consent=data.get("consent") == "on")
    return CommandResult(team.pk, "Fourth member added. Their fee is not yet confirmed.")


def _status(team, sources, data, actor):
    status = {"approve": Team.Status.APPROVED, "reject": Team.Status.REJECTED, "pending": Team.Status.PENDING}[data.get("action")]
    roster.change_status(team, status)
    return CommandResult(team.pk, "Registration status updated.")


@dataclass(frozen=True)
class Command:
    permission: str
    handler: Callable


COMMANDS = {
    "pay_member": Command("can_pay", _pay),
    "unpay_member": Command("can_pay", _pay),
    "pay_team": Command("can_pay", _pay),
    "assign_individual": Command("can_assign", _assign),
    "form_team": Command("can_form", _form),
    "add_member": Command("can_add", _add),
    "approve": Command("can_team", _status),
    "reject": Command("can_team", _status),
    "pending": Command("can_team", _status),
}


@transaction.atomic
def execute_command(data, permissions, actor):
    action = data.get("action")
    command = COMMANDS.get(action)
    if command is None:
        raise RuleViolation("Unknown action.")
    if not getattr(permissions, command.permission):
        raise PermissionDenied
    team_id = positive_id(data.get("team"))
    source_ids = source_ids_for(action, data)
    if action == "form_team" and len(source_ids) != 3:
        raise RuleViolation("Select three additional individuals.")
    ids = [team_id, *source_ids]
    if len(set(ids)) != len(ids):
        raise RuleViolation("Choose distinct individual registrations.")
    # Every mutation locks all involved teams in the same order, preventing
    # reciprocal assignment deadlocks and duplicate moves on PostgreSQL.
    locked = {team.pk: team for team in Team.objects.select_for_update().filter(pk__in=ids).order_by("pk")}
    if team_id not in locked:
        from django.http import Http404
        raise Http404("Registration not found.")
    if len(locked) != len(ids):
        raise RuleViolation("One of these individuals is no longer available.")
    team = locked[team_id]
    if team.name_key.startswith(Team.ASSIGNED_PREFIX):
        raise RuleViolation("This individual registration has already been assigned.")
    return command.handler(team, [locked[pk] for pk in source_ids], data, actor)
