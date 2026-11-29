"""Framework-independent registration policies and normalization."""
import re
import unicodedata

SOLO_PREFIX = "__mc_solo__:"
ASSIGNED_PREFIX = "__mc_assigned__:"
TEAM_SIZES = (1, 3, 4)
TARGET_SIZE = 4


class RuleViolation(ValueError):
    def __init__(self, message, field=None):
        super().__init__(message)
        self.field = field


def clean_text(value):
    value = " ".join(unicodedata.normalize("NFKC", value).split())
    if not value or any(unicodedata.category(c).startswith("C") for c in value):
        raise RuleViolation("Enter valid text.")
    return value


def normalize_phone(value):
    value = re.sub(r"[\s().-]", "", value)
    if value.startswith("00"):
        value = "+" + value[2:]
    if re.fullmatch(r"05[69][0-9]{7}", value):
        value = "+970" + value[1:]
    if not re.fullmatch(r"\+[1-9][0-9]{7,14}", value):
        raise RuleViolation("Use an international WhatsApp number, e.g. +9705XXXXXXXX.")
    return value


def validate_team_name(value, *, allow_blank=False):
    if allow_blank and not value.strip():
        return ""
    value = clean_text(value)
    if value.casefold().startswith((SOLO_PREFIX, ASSIGNED_PREFIX)):
        raise RuleViolation("Choose another team name.")
    if len(value) > 80 or len(value.casefold()) > 255:
        raise RuleViolation("Team name is too long.")
    return value


def validate_registration(data):
    size = data["team_size"]
    if size not in TEAM_SIZES:
        raise RuleViolation("Register individually or as a team of three or four.", "team_size")
    if size != 1 and not data["team_name"]:
        raise RuleViolation("Team name is required.", "team_name")
    if len(data["members"]) != size - 1:
        raise RuleViolation("Member count must match team_size, including the leader.", "members")
    ids = [data["leader"]["student_id"]] + [member["student_id"] for member in data["members"]]
    if len(ids) != len(set(ids)):
        raise RuleViolation("A student cannot appear twice in a team.", "members")
    for field in ("consent", "information_accurate"):
        if not data[field]:
            raise RuleViolation("Confirmation is required.", field)


def require_complete_roster(count):
    if count != TARGET_SIZE:
        raise RuleViolation("A team needs four members before approval.")
