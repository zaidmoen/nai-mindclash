import re
import uuid
import unicodedata

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from .models import Member, Team


def clean_text(value):
    value = " ".join(unicodedata.normalize("NFKC", value).split())
    if not value or any(unicodedata.category(c).startswith("C") for c in value):
        raise serializers.ValidationError("Enter valid text.")
    return value


def normalize_phone(value):
    value = re.sub(r"[\s().-]", "", value)
    if value.startswith("00"):
        value = "+" + value[2:]
    if re.fullmatch(r"05[69][0-9]{7}", value):
        value = "+970" + value[1:]
    if not re.fullmatch(r"\+[1-9][0-9]{7,14}", value):
        raise serializers.ValidationError("Use an international WhatsApp number, e.g. +9705XXXXXXXX.")
    return value


class MemberSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=120)
    student_id = serializers.RegexField(r"^[0-9]{6,12}$", max_length=12)
    major = serializers.CharField(max_length=120)
    whatsapp = serializers.CharField(max_length=40)

    def validate_full_name(self, value):
        value = clean_text(value)
        if len(value) > 120:
            raise serializers.ValidationError("Name is too long.")
        return value

    def validate_major(self, value):
        value = clean_text(value)
        if len(value) > 120:
            raise serializers.ValidationError("Major is too long.")
        return value

    def validate_whatsapp(self, value):
        return normalize_phone(value)


class LeaderSerializer(MemberSerializer):
    email = serializers.EmailField()
    academic_year = serializers.IntegerField(min_value=1, max_value=10)


class RegistrationSerializer(serializers.Serializer):
    team_name = serializers.CharField(max_length=80, allow_blank=True, required=False, default='')
    team_size = serializers.IntegerField(min_value=1, max_value=4)
    leader = LeaderSerializer()
    members = MemberSerializer(many=True, max_length=3)
    consent = serializers.BooleanField()
    information_accurate = serializers.BooleanField()

    def validate_team_name(self, value):
        if not value.strip():
            return ""
        value = clean_text(value)
        if value.casefold().startswith((Team.SOLO_PREFIX, Team.ASSIGNED_PREFIX)):
            raise serializers.ValidationError("Choose another team name.")
        if len(value) > 80 or len(value.casefold()) > 255:
            raise serializers.ValidationError("Team name is too long.")
        return value

    def validate(self, attrs):
        size = attrs["team_size"]
        if size not in (1, 3, 4):
            raise serializers.ValidationError({"team_size": "Register individually or as a team of three or four."})
        if size != 1 and not attrs["team_name"]:
            raise serializers.ValidationError({"team_name": "Team name is required."})
        if len(attrs["members"]) != size - 1:
            raise serializers.ValidationError({"members": "Member count must match team_size, including the leader."})
        ids = [attrs["leader"]["student_id"]] + [m["student_id"] for m in attrs["members"]]
        if len(ids) != len(set(ids)):
            raise serializers.ValidationError({"members": "A student cannot appear twice in a team."})
        for field in ("consent", "information_accurate"):
            if not attrs[field]:
                raise serializers.ValidationError({field: "Confirmation is required."})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        leader = dict(validated_data["leader"])
        email = leader.pop("email")
        solo = validated_data["team_size"] == 1
        name = ("Individual: " + leader["full_name"])[:80] if solo else validated_data["team_name"]
        key = Team.SOLO_PREFIX + uuid.uuid4().hex if solo else name.casefold()
        team = Team.objects.create(name=name, name_key=key, leader_email=email, consent_at=timezone.now())
        Member.objects.create(team=team, is_leader=True, **leader)
        Member.objects.bulk_create([Member(team=team, **m) for m in validated_data["members"]])
        return team
