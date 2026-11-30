"""Roster mutations and assignment invariants; caller owns the transaction."""
from django.utils import timezone

from ..domain import RuleViolation, require_complete_roster, validate_team_name
from ..models import Member, Team


def require_consent(consent):
    if not consent:
        raise RuleViolation("Confirm the student's consent first.")


def require_available_individual(team):
    if not team.is_individual or team.status != Team.Status.PENDING or team.members.count() != 1:
        raise RuleViolation("One of these individuals is no longer available.")


def require_incomplete_team(team):
    if team.is_individual or team.status != Team.Status.PENDING or team.members.count() != 3:
        raise RuleViolation("Choose a pending team of exactly three members.")


def move_individual(source, target, *, leader=False):
    member = source.members.get()
    member.team = target
    member.is_leader = leader
    member.save(update_fields=["team", "is_leader"])
    # Preserve the original registration reference, contact and consent.
    source.name_key = f"{Team.ASSIGNED_PREFIX}{target.pk}:{source.registration_id.hex}"
    source.save(update_fields=["name_key"])


def assign_individual(team, source, *, consent):
    require_consent(consent)
    require_incomplete_team(team)
    require_available_individual(source)
    move_individual(source, team)
    return team


def form_team(individuals, name, *, consent):
    require_consent(consent)
    if len(individuals) != 4 or len({item.pk for item in individuals}) != 4:
        raise RuleViolation("Select four different individuals.")
    name = validate_team_name(name)
    for individual in individuals:
        require_available_individual(individual)
    team = Team.objects.create(name=name, name_key=name.casefold(),
                               leader_email=individuals[0].leader_email, consent_at=timezone.now())
    for index, source in enumerate(individuals):
        move_individual(source, team, leader=index == 0)
    return team


def add_member(team, data, *, consent):
    require_consent(consent)
    if team.status == Team.Status.REJECTED or team.members.count() != 3:
        raise RuleViolation("Only a non-rejected three-person team can receive a fourth member.")
    return Member.objects.create(team=team, **data)


def change_status(team, status):
    if status == Team.Status.APPROVED:
        require_complete_roster(team.members.count())
    team.status = status
    team.save(update_fields=["status"])
