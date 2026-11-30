"""Command dispatcher: enforce permissions, lock records, then invoke use cases."""
from dataclasses import dataclass
from typing import Callable, Mapping

from django.core.exceptions import PermissionDenied
from django.db import transaction

from ..domain import RuleViolation
from ..models import Team
from ..operator_identity import validate_operator_name
from . import payments, roster
from .audit import append_event, snapshot_teams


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
class OrganizerInput:
    action: str
    team: str
    member: str = ""
    individual: str = ""
    individuals: tuple[str, ...] = ()
    consent: bool = False
    name: str = ""
    member_data: Mapping[str, object] | None = None


@dataclass(frozen=True)
class CommandResult:
    team_id: int
    message: str


def positive_id(value):
    if not str(value).isascii() or not str(value).isdigit() or not 0 < int(value) <= 2**63 - 1:
        raise RuleViolation("Choose a valid registration.")
    return int(value)


def source_ids_for(action, data: OrganizerInput):
    if action == "assign_individual":
        return [positive_id(data.individual)]
    if action == "form_team":
        return [positive_id(value) for value in data.individuals]
    return []


def _pay(team, sources, data, actor):
    action = data.action
    if action == "pay_team":
        payments.confirm_payment(team, actor)
    elif action == "pay_member":
        payments.confirm_payment(team, actor, positive_id(data.member))
    else:
        payments.revoke_payment(team, positive_id(data.member))
    return CommandResult(team.pk, "Payment status updated.")


def _assign(team, sources, data, actor):
    target = roster.assign_individual(team, sources[0], consent=data.consent)
    return CommandResult(target.pk, "تم استكمال الفريق مع الاحتفاظ ببيانات الدفع.")


def _form(team, sources, data, actor):
    target = roster.form_team([team, *sources], data.name, consent=data.consent)
    return CommandResult(target.pk, "تم استكمال الفريق مع الاحتفاظ ببيانات الدفع.")


def _add(team, sources, data, actor):
    if data.member_data is None:
        raise RuleViolation("Validated member data is required.")
    roster.add_member(team, data.member_data, consent=data.consent)
    return CommandResult(team.pk, "Fourth member added. Their fee is not yet confirmed.")


def _status(team, sources, data, actor):
    status = {"approve": Team.Status.APPROVED, "reject": Team.Status.REJECTED, "pending": Team.Status.PENDING}[data.action]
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


def authorized_command(action, permissions):
    command = COMMANDS.get(action)
    if command is None:
        raise RuleViolation("Unknown action.")
    if not getattr(permissions, command.permission):
        raise PermissionDenied
    return command


@transaction.atomic
def execute_command(data: OrganizerInput, permissions: OrganizerPermissions, actor: str, *, operator_name: str, actor_id="", channel="operations"):
    action = data.action
    command = authorized_command(action, permissions)
    operator_name = validate_operator_name(operator_name)
    team_id = positive_id(data.team)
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
    before = snapshot_teams(ids)
    result = command.handler(team, [locked[pk] for pk in source_ids], data, operator_name)
    after = snapshot_teams([*ids, result.team_id])
    member_id = positive_id(data.member) if action in ("pay_member", "unpay_member") else None
    if action == "add_member":
        prior_ids = {member["id"] for member in before[str(team_id)]["members"]}
        added = [member["id"] for member in after[str(team_id)]["members"] if member["id"] not in prior_ids]
        member_id = added[0] if len(added) == 1 else None
    if action == "assign_individual":
        member_id = before[str(source_ids[0])]["members"][0]["id"]
    append_event(action=action, actor=actor, operator_name=operator_name, actor_id=actor_id, channel=channel,
                 team_id=result.team_id, member_id=member_id, before=before, after=after)
    return result
