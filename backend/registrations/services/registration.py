"""Persist a validated registration atomically using Django's ORM."""
import uuid

from django.db import transaction
from django.utils import timezone

from ..models import Member, Team


@transaction.atomic
def register_participants(validated_data):
    leader = dict(validated_data["leader"])
    email = leader.pop("email")
    solo = validated_data["team_size"] == 1
    name = ("Individual: " + leader["full_name"])[:80] if solo else validated_data["team_name"]
    key = Team.SOLO_PREFIX + uuid.uuid4().hex if solo else name.casefold()
    team = Team.objects.create(name=name, name_key=key, leader_email=email, consent_at=timezone.now())
    Member.objects.create(team=team, is_leader=True, **leader)
    Member.objects.bulk_create([Member(team=team, **m) for m in validated_data["members"]])
    return team

