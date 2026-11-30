"""Validate self-reported organizer identity independently of authentication."""
import unicodedata

from .domain import RuleViolation


def validate_operator_name(value):
    if not isinstance(value, str) or len(value) > 150:
        raise RuleViolation("يرجى إدخال اسم المنظم بشكل صحيح.")
    if any(unicodedata.category(char).startswith("C") for char in value):
        raise RuleViolation("يرجى إزالة الرموز غير الصالحة من اسم المنظم.")
    name = " ".join(unicodedata.normalize("NFKC", value).split())
    if not 2 <= len(name) <= 150 or sum(char.isalpha() for char in name) < 2:
        raise RuleViolation("يرجى إدخال اسم المنظم (حرفان على الأقل).")
    if any(not (char.isalpha() or unicodedata.category(char).startswith("M") or char in " -'’." ) for char in name):
        raise RuleViolation("اسم المنظم يجب أن يحتوي على حروف ومسافات فقط أو علامات الاسم المعتادة.")
    return name
