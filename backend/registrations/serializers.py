"""REST input validation; writes are delegated to application services."""
from rest_framework import serializers

from . import domain
from .services.registration import register_participants


def validated_rule(rule, *args, **kwargs):
    try:
        return rule(*args, **kwargs)
    except domain.RuleViolation as error:
        detail = {error.field: str(error)} if error.field else str(error)
        raise serializers.ValidationError(detail) from error


def clean_text(value):
    return validated_rule(domain.clean_text, value)


def normalize_phone(value):
    return validated_rule(domain.normalize_phone, value)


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
        return validated_rule(domain.validate_team_name, value, allow_blank=True)

    def validate(self, attrs):
        validated_rule(domain.validate_registration, attrs)
        return attrs

    def create(self, validated_data):
        return register_participants(validated_data)
